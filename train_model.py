"""
Trains a real crop-disease classifier on the PlantVillage dataset (or any
dataset with the same folder layout) and saves it as
ml_models/disease_model.h5 + ml_models/labels.json, which
services/ai_disease_detector.py picks up automatically - no other code
changes needed.

------------------------------------------------------------------------
STEP 1 - GET THE DATASET (pick one)
------------------------------------------------------------------------
Option A (recommended, plain git clone, ~1GB):
    git clone https://github.com/spMohanty/PlantVillage-Dataset.git
    # use the "raw/color" subfolder as your data root, e.g.:
    #   PlantVillage-Dataset/raw/color/Tomato___Late_blight/*.jpg
    #   PlantVillage-Dataset/raw/color/Tomato___healthy/*.jpg  ...

Option B (Kaggle mirror, same data, sometimes faster):
    pip install kaggle --break-system-packages
    kaggle datasets download -d emmarex/plantdisease
    unzip plantdisease.zip -d plantvillage

Option C (Hugging Face, no git needed):
    pip install datasets --break-system-packages
    python -c "
from datasets import load_dataset
ds = load_dataset('mohanty/PlantVillage', 'color')
ds['train'].save_to_disk('plantvillage_hf')
"
    (then use scripts/hf_to_folders.py-style export if you want plain
    folders - or adapt this trainer to read from the HF dataset object
    directly, since it also works with tf.data / ImageDataGenerator only
    on folder structures as written below)

Either way, you need a directory structured as:
    <data_dir>/<ClassName1>/img001.jpg
    <data_dir>/<ClassName1>/img002.jpg
    <data_dir>/<ClassName2>/img001.jpg
    ...
This is exactly what PlantVillage-Dataset/raw/color already looks like.

------------------------------------------------------------------------
STEP 2 - INSTALL TRAINING DEPENDENCIES (heavier than the app's requirements)
------------------------------------------------------------------------
    pip install tensorflow --break-system-packages
    # GPU strongly recommended - full PlantVillage (38 classes, 54k images)
    # takes ~15-30 min/epoch on CPU vs ~1-2 min/epoch on a modern GPU.

------------------------------------------------------------------------
STEP 3 - TRAIN
------------------------------------------------------------------------
    python train_model.py --data_dir /path/to/PlantVillage-Dataset/raw/color --epochs 10

    # Quick smoke-test run on a small subset first:
    python train_model.py --data_dir /path/to/data --epochs 2 --max_per_class 100

------------------------------------------------------------------------
STEP 4 - USE IT
------------------------------------------------------------------------
The script writes:
    ml_models/disease_model.h5
    ml_models/labels.json
`services/ai_disease_detector.py` checks for these on every request and
automatically switches from the OpenCV heuristic to this trained model -
restart the Flask app after training to pick it up.
------------------------------------------------------------------------
"""
import argparse
import json
import os
import random


def build_and_train(data_dir, epochs, batch_size, img_size, max_per_class, output_dir, val_split):
    import tensorflow as tf
    from tensorflow.keras import layers, models

    os.makedirs(output_dir, exist_ok=True)

    if max_per_class:
        # Build a trimmed copy so quick smoke-test runs don't need to
        # touch the full 54k-image dataset.
        trimmed_dir = os.path.join(output_dir, "_trimmed_dataset")
        if os.path.exists(trimmed_dir):
            import shutil
            shutil.rmtree(trimmed_dir)
        os.makedirs(trimmed_dir)
        for cls in sorted(os.listdir(data_dir)):
            src_cls_dir = os.path.join(data_dir, cls)
            if not os.path.isdir(src_cls_dir):
                continue
            dst_cls_dir = os.path.join(trimmed_dir, cls)
            os.makedirs(dst_cls_dir, exist_ok=True)
            files = os.listdir(src_cls_dir)
            random.shuffle(files)
            for fn in files[:max_per_class]:
                os.symlink(os.path.abspath(os.path.join(src_cls_dir, fn)), os.path.join(dst_cls_dir, fn))
        data_dir = trimmed_dir

    train_ds = tf.keras.utils.image_dataset_from_directory(
        data_dir, validation_split=val_split, subset="training", seed=42,
        image_size=(img_size, img_size), batch_size=batch_size,
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        data_dir, validation_split=val_split, subset="validation", seed=42,
        image_size=(img_size, img_size), batch_size=batch_size,
    )

    class_names = train_ds.class_names
    print(f"Found {len(class_names)} classes: {class_names}")

    AUTOTUNE = tf.data.AUTOTUNE
    train_ds = train_ds.cache().shuffle(1000).prefetch(buffer_size=AUTOTUNE)
    val_ds = val_ds.cache().prefetch(buffer_size=AUTOTUNE)

    # Transfer learning on MobileNetV2 - fast to train, small enough to
    # run inference on CPU in the Flask app (no GPU needed at serving time).
    base_model = tf.keras.applications.MobileNetV2(
        input_shape=(img_size, img_size, 3), include_top=False, weights="imagenet",
    )
    base_model.trainable = False

    data_augmentation = tf.keras.Sequential([
        layers.RandomFlip("horizontal"),
        layers.RandomRotation(0.1),
        layers.RandomZoom(0.1),
    ])

    inputs = tf.keras.Input(shape=(img_size, img_size, 3))
    x = data_augmentation(inputs)
    x = tf.keras.applications.mobilenet_v2.preprocess_input(x)
    x = base_model(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(len(class_names), activation="softmax")(x)
    model = models.Model(inputs, outputs)

    model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    model.summary()

    model.fit(train_ds, validation_data=val_ds, epochs=epochs)

    # Optional: unfreeze the top layers of the base model for a short
    # fine-tuning pass once the classifier head has converged.
    base_model.trainable = True
    for layer in base_model.layers[:-20]:
        layer.trainable = False
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-5),
                   loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    model.fit(train_ds, validation_data=val_ds, epochs=max(2, epochs // 3))

    model_path = os.path.join(output_dir, "disease_model.h5")
    labels_path = os.path.join(output_dir, "labels.json")
    model.save(model_path)
    with open(labels_path, "w") as f:
        json.dump(class_names, f, indent=2)

    print(f"\nSaved model to {model_path}")
    print(f"Saved labels to {labels_path}")
    print("Restart the Flask app - ai_disease_detector.py will now use this trained model.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train the AgriTwin disease classifier")
    parser.add_argument("--data_dir", required=True, help="Path to folder-per-class dataset")
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch_size", type=int, default=32)
    parser.add_argument("--img_size", type=int, default=224)
    parser.add_argument("--val_split", type=float, default=0.2)
    parser.add_argument("--max_per_class", type=int, default=0,
                         help="Cap images per class for a quick smoke test (0 = use all)")
    parser.add_argument("--output_dir", default=os.path.join(os.path.dirname(__file__), "ml_models"))
    args = parser.parse_args()

    build_and_train(
        data_dir=args.data_dir, epochs=args.epochs, batch_size=args.batch_size,
        img_size=args.img_size, max_per_class=args.max_per_class or None,
        output_dir=args.output_dir, val_split=args.val_split,
    )
