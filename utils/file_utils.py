import os
import uuid
from werkzeug.utils import secure_filename


def allowed_file(filename, allowed_extensions):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions


def save_upload(file_storage, upload_folder, allowed_extensions, subfolder=""):
    if not file_storage or file_storage.filename == "":
        raise ValueError("No file provided")
    if not allowed_file(file_storage.filename, allowed_extensions):
        raise ValueError(f"File type not allowed. Allowed: {', '.join(allowed_extensions)}")

    ext = file_storage.filename.rsplit(".", 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"

    target_dir = os.path.join(upload_folder, subfolder) if subfolder else upload_folder
    os.makedirs(target_dir, exist_ok=True)

    filepath = os.path.join(target_dir, unique_name)
    file_storage.save(filepath)
    return filepath
