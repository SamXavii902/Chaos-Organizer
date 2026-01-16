import os
import json
import time
from watchdog.events import FileSystemEventHandler
from src.utils import safe_move
try:
    import magic
except ImportError:
    magic = None
try:
    import PyPDF2
except ImportError:
    PyPDF2 = None
try:
    import docx
except ImportError:
    docx = None

import logging

class ChaosHandler(FileSystemEventHandler):
    def __init__(self, config_path):
        self.load_config(config_path)
        
    def load_config(self, config_path):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
            self.mappings = self.config.get("mappings", {})
            self.watch_dir = self.config.get("watch_directory", ".")

    def on_created(self, event):
        if event.is_directory:
            return
        logging.info(f"Event: Created {event.src_path}")
        self.process_file(event.src_path)

    def on_moved(self, event):
        if event.is_directory:
            return
        logging.info(f"Event: Moved {event.dest_path}")
        self.process_file(event.dest_path)
        
    def on_modified(self, event):
        if event.is_directory:
            return
        # logging.info(f"Event: Modified {event.src_path}")
        # Only process if size > 0? 
        # For now, let's just log it to see if it fires.
        # Use a check to avoid duplicates/infinite loops if we are moving content? 
        # But we move TO a subdirectory.
        self.process_file(event.src_path)

    def process_file(self, file_path):
        try:
            logging.info(f"Starting process for {file_path}")
            # Wait briefly to ensure file write is complete
            time.sleep(0.5) 
            
            if not os.path.exists(file_path):
                logging.warning(f"File not found: {file_path}")
                return

            filename = os.path.basename(file_path)
            # Skip temporary files
            if filename.startswith('.') or filename.startswith('~'):
                 logging.info(f"Skipping temp file: {filename}")
                 return

            logging.info(f"Processing {filename}")
        except Exception as e:
            logging.error(f"Error in process_file setup: {e}", exc_info=True)
            return

        # 1. Extension-based sorting
        _, ext = os.path.splitext(filename)
        ext = ext.lower()
        
        target_folder = self.mappings.get(ext)
        
        # Tier 1: Magic Bytes fallback
        if not target_folder and magic:
            try:
                mime = magic.Magic(mime=True)
                file_type = mime.from_file(file_path)
                logging.info(f"Magic detected: {file_type} for {filename}")
                if file_type.startswith('image'):
                    target_folder = "Images"
                elif file_type.startswith('video'):
                    target_folder = "Videos"
                elif file_type.startswith('audio'):
                    target_folder = "Audio"
                elif file_type == 'application/pdf':
                    target_folder = "Documents"
            except Exception as e:
                logging.error(f"Magic check failed for {filename}: {e}")

        # Tier 3: Content-Based Sorting
        if target_folder == "Documents":
            new_target = self.analyze_content(file_path, ext)
            if new_target:
                target_folder = new_target
                logging.info(f"Content analysis redirected {filename} to {target_folder}")

        if target_folder:
            destination_dir = os.path.join(os.path.dirname(file_path), target_folder)
            
            # Prevent recursive moving (if already in target folder)
            if os.path.abspath(os.path.dirname(file_path)) == os.path.abspath(destination_dir):
                logging.info(f"Skipping {filename}: Already in {target_folder}")
                return

            # Use `safe_move`
            new_path = safe_move(file_path, destination_dir)
            if new_path:
                logging.info(f"Moved {filename} to {target_folder} ({new_path})")
            else:
                 logging.error(f"Failed to move {filename}")
        else:
            logging.info(f"No mapping for {filename}")

    def analyze_content(self, file_path, ext):
        """
        Scans file content for keywords like 'Invoice', 'Receipt'.
        Returns a subfolder path (e.g., 'Finance/Invoices') or None.
        """
        keywords = {
            "Finance/Invoices": ["invoice", "bill to"],
            "Finance/Receipts": ["receipt", "payment confirmation"],
            "Resumes": ["resume", "curriculum vitae", "education", "experience"]
        }
        
        content = ""
        try:
            if ext in ['.pdf'] and PyPDF2:
                with open(file_path, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)
                    if len(reader.pages) > 0:
                        content = reader.pages[0].extract_text().lower()
            elif ext in ['.docx'] and docx:
                doc = docx.Document(file_path)
                for para in doc.paragraphs[:10]: # Check first 10 paragraphs
                    content += para.text.lower() + "\n"
                with open(file_path, 'rb') as f: # Read binary to be safe
                    raw = f.read(2048)
                    
                    content = ""
                    # Heuristic: UTF-16LE usually has nulls for English text
                    if b'\x00' in raw:
                        try:
                            content = raw.decode('utf-16')
                        except:
                            pass
                    
                    if not content:
                        try:
                             content = raw.decode('utf-8')
                        except:
                             content = raw.decode('cp1252', errors='ignore')
                    
                    content = content.lower().replace('\x00', '')
                    
            if content:
                for folder, terms in keywords.items():
                    for term in terms:
                        if term in content:
                            return folder
                            
        except Exception as e:
            logging.error(f"Error analyzing content for {file_path}: {e}")
            
        return None
