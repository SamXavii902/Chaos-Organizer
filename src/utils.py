import os
import shutil
import time
from pathlib import Path

def safe_move(src_path, dst_folder):
    """
    Moves a file to the destination folder.
    If a file with the same name exists, handles conflict by appending a timestamp.
    """
    try:
        if not os.path.exists(dst_folder):
            os.makedirs(dst_folder)

        filename = os.path.basename(src_path)
        dst_path = os.path.join(dst_folder, filename)

        if os.path.exists(dst_path):
            name, ext = os.path.splitext(filename)
            timestamp = int(time.time())
            new_filename = f"{name}_{timestamp}{ext}"
            dst_path = os.path.join(dst_folder, new_filename)
        
        shutil.move(src_path, dst_path)
        return dst_path
    
    except Exception as e:
        print(f"Error moving file {src_path}: {e}")
        return None
