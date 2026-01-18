import sys
import time
import os
import json
import logging
from watchdog.observers import Observer
from src.handler import ChaosHandler
from pathlib import Path

def main():
    # Setup paths
    base_dir = Path(__file__).parent.parent
    log_dir = base_dir / "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    logging.basicConfig(
        filename=log_dir / "startup.log",
        level=logging.INFO,
        format='%(asctime)s - %(message)s'
    )
    
    logging.info("Starting Chaos Organizer...")
    
    try:
        config_path = base_dir / "config" / "mappings.json"
        
        # Load config to get watch directory
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        watch_dir = config.get("watch_directory", "./Downloads_Test")
        
        # Ensure watch directory exists
        if not os.path.exists(watch_dir):
            os.makedirs(watch_dir)
            logging.info(f"Created watch directory: {watch_dir}")

        event_handler = ChaosHandler(str(config_path))
        observer = Observer()
        observer.schedule(event_handler, watch_dir, recursive=False)
        observer.start()
        
        logging.info(f"Chaos Organizer watching {watch_dir}")
        
        # Setup Smart Purge Scheduler
        from apscheduler.schedulers.background import BackgroundScheduler
        from src.cleaner import smart_purge
        
        scheduler = BackgroundScheduler()
        # Run every hour
        scheduler.add_job(smart_purge, 'interval', hours=1, args=[watch_dir])
        scheduler.start()
        logging.info("Smart Purge scheduler started.")
        
        logging.info("Smart Purge scheduler started.")
        
        # Run once on startup for verification
        smart_purge(watch_dir)
        
        # Phase 5: System Tray
        from src.gui import create_icon
        import threading
        
        def stop_app():
            logging.info("Stopping app requested from Tray.")
            observer.stop()
            scheduler.shutdown()
            logging.info("App stopped.")

        def scan_files():
            logging.info("Manual Scan triggered from Tray.")
            # Run in separate thread to not block UI
            def run_scan():
                try:
                    for filename in os.listdir(watch_dir):
                        file_path = os.path.join(watch_dir, filename)
                        if os.path.isfile(file_path):
                            event_handler.process_file(file_path)
                    logging.info("Manual Scan complete.")
                except Exception as e:
                    logging.error(f"Error during manual scan: {e}")
            
            threading.Thread(target=run_scan).start()

        icon = create_icon(stop_app, scan_files)
        logging.info("Starting System Tray Icon...")
        icon.run() # Blocks here

        observer.join()
    except Exception as e:
        logging.error(f"Fatal error: {e}", exc_info=True)

if __name__ == "__main__":
    main()
