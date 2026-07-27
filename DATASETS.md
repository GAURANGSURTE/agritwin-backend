# Datasets for training the AgriTwin disease classifier

`services/ai_disease_detector.py` runs a heuristic by default so the app
works with zero setup. To replace it with a real trained model, use one of
these datasets + `train_model.py`.

## Recommended: PlantVillage (54,306 images, 14 crops, 38 disease classes)

The standard dataset for this exact problem — leaf photos labelled by crop
and disease, collected under controlled conditions. Free, open, no signup.

**Get it via git (fastest, works from any machine with git):**
```bash
git clone https://github.com/spMohanty/PlantVillage-Dataset.git
# training-ready folders are at:
#   PlantVillage-Dataset/raw/color/<ClassName>/*.jpg
```
This is the original repository maintained by the dataset's co-creator
(spMohanty, one of the authors of the 2016 paper below).

**Get it via Kaggle mirror (same images, alternate host):**
```bash
pip install kaggle --break-system-packages
kaggle datasets download -d emmarex/plantdisease
unzip plantdisease.zip -d plantvillage
```

**Get it via Hugging Face (no git, Python-only):**
```python
pip install datasets --break-system-packages
python -c "
from datasets import load_dataset
ds = load_dataset('mohanty/PlantVillage', 'color')
"
```

**Classes covered** (crop___condition format), 38 total, including all 8
categories AgriTwin's recommendation engine already knows how to advise on
(healthy, early blight, late blight, powdery mildew, leaf spot, bacterial
blight, rust, plus several more specific ones like Apple_scab,
Cedar_apple_rust, Tomato_Yellow_Leaf_Curl_Virus, etc. — `train_model.py`
auto-detects whatever classes exist in the folder, so it works with the
full 38-class set out of the box).

**License:** CC BY-SA. **Citation:** Mohanty, S.P., Hughes, D.P., Salathé,
M. (2016). *Using Deep Learning for Image-Based Plant Disease Detection*,
Frontiers in Plant Science. https://arxiv.org/abs/1511.08060

## Alternative / supplementary datasets

- **New Plant Diseases Dataset (Kaggle, augmented PlantVillage)** —
  `kaggle datasets download -d vipoooool/new-plant-diseases-dataset` — same
  38 classes but pre-augmented and pre-split into train/valid folders,
  useful if you don't want to write your own augmentation pipeline.
- **Rice Leaf Diseases Dataset (Kaggle)** —
  `kaggle datasets download -d vbookshelf/rice-leaf-diseases` — if your
  target crop is rice specifically, which PlantVillage doesn't cover well.
- **Cassava Leaf Disease Classification (Kaggle, from a Google/Makerere
  research competition)** — `kaggle datasets download -c cassava-leaf-disease-classification`
  — good if smallholder cassava farming is in scope for your region.

## Training

Once you have a `<data_dir>/<ClassName>/*.jpg` folder structure from any of
the above:

```bash
pip install tensorflow --break-system-packages

# quick smoke test on a small subset first (~2 min on CPU)
python train_model.py --data_dir /path/to/PlantVillage-Dataset/raw/color --epochs 2 --max_per_class 50

# full training run (GPU strongly recommended; on CPU, budget several hours)
python train_model.py --data_dir /path/to/PlantVillage-Dataset/raw/color --epochs 10
```

This produces `ml_models/disease_model.h5` and `ml_models/labels.json`.
Restart the Flask app — `ai_disease_detector.py` detects the model file
automatically and switches from the heuristic to real inference, with zero
other code changes.

`train_model.py` uses transfer learning on MobileNetV2 (ImageNet weights,
frozen base + fine-tuning pass), which typically reaches 90%+ validation
accuracy on the full PlantVillage set within 10-15 epochs and is small
enough to run inference on CPU in production — no GPU needed once trained.
