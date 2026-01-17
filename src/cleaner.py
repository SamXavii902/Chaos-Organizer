import os
import shutil
import time
import logging
from datetime import datetime, timedelta

def smart_purge(watch_dir, retention_days=7):
    """
    Scans the 'Installers' folder within the watch directory.
    Moves files older than retention_days to 'Pre-Trash'.
    """
    logging.info("Running Smart Purge...")
    
    installers_dir = os.path.join(watch_dir, "Installers")
    pre_trash_dir = os.path.join(watch_dir, "Pre-Trash")
    
    if not os.path.exists(installers_dir):
        logging.info("No Installers directory found. Skipping purge.")
        return

    if not os.path.exists(pre_trash_dir):
        os.makedirs(pre_trash_dir)

    now = time.time()
    cutoff_time = now - (retention_days * 86400)
    
    count = 0
    try:
        for filename in os.listdir(installers_dir):
            file_path = os.path.join(installers_dir, filename)
            
            if not os.path.isfile(file_path):
                continue
                
            # Check modification time (st_mtime) for better testability/portability
            file_stat = os.stat(file_path)
            # Use mtime to allow "touch" or utime to prompt purge
            file_time = file_stat.st_mtime
            
            if file_time < cutoff_time:
                logging.info(f"Purging old installer: {filename} (Age: {(now - file_time)/86400:.1f} days)")
                
                # Move to Pre-Trash
                dst_path = os.path.join(pre_trash_dir, filename)
                
                # Handle overwrite/naming? Assuming simple move for trash
                if os.path.exists(dst_path):
                     name, ext = os.path.splitext(filename)
                     dst_path = os.path.join(pre_trash_dir, f"{name}_{int(now)}{ext}")
                
                shutil.move(file_path, dst_path)
                count += 1
                
        if count > 0:
            logging.info(f"Smart Purge complete. Moved {count} files to Pre-Trash.")
        else:
            logging.info("Smart Purge complete. No files to purge.")
            
    except Exception as e:
        logging.error(f"Error during Smart Purge: {e}", exc_info=True)
