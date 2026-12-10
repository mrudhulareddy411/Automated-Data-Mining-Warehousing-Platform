import os
import pandas as pd
from werkzeug.utils import secure_filename
from config import Config

def allowed_file(filename):
    """Checks if the uploaded file has a supported extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

def save_uploaded_file(file_storage):
    """
    Validates and saves the uploaded file to the upload folder.
    Returns: (filepath, original_filename, error)
    """
    if not file_storage or file_storage.filename == '':
        return None, None, "No file selected."
    
    filename = secure_filename(file_storage.filename)
    if not allowed_file(filename):
        return None, None, f"File format not supported. Allowed formats: {', '.join(Config.ALLOWED_EXTENSIONS)}"
    
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    destination = os.path.join(Config.UPLOAD_FOLDER, filename)
    file_storage.save(destination)
    
    # Check file size validation
    size_bytes = os.path.getsize(destination)
    if size_bytes == 0:
        os.remove(destination)
        return None, None, "Uploaded file is empty (0 bytes)."
    
    return destination, filename, None

def load_dataset(filepath):
    """
    Loads dataset from CSV or Excel into a pandas DataFrame.
    """
    ext = filepath.rsplit('.', 1)[1].lower()
    if ext == 'csv':
        try:
            return pd.read_csv(filepath)
        except UnicodeDecodeError:
            return pd.read_csv(filepath, encoding='latin1')
    elif ext in ['xlsx', 'xls']:
        return pd.read_excel(filepath)
    else:
        raise ValueError(f"Unsupported file type: {ext}")
