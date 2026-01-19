import pystray
from PIL import Image, ImageDraw

def create_icon(stop_callback, scan_callback=None):
    # Create a modern 2x2 grid icon representing organization
    width = 64
    height = 64
    image = Image.new('RGB', (width, height), "white")
    dc = ImageDraw.Draw(image)
    
    # Modern palette
    colors = [
        "#FF6B6B", # Red/Coral
        "#4ECDC4", # Teal
        "#45B7D1", # Blue
        "#FFE66D"  # Yellow
    ]
    
    # Draw 2x2 grid
    dc.rectangle((0, 0, width//2, height//2), fill=colors[0])
    dc.rectangle((width//2, 0, width, height//2), fill=colors[1])
    dc.rectangle((0, height//2, width//2, height), fill=colors[2])
    dc.rectangle((width//2, height//2, width, height), fill=colors[3])
    
    def on_quit(icon, item):
        icon.stop()
        stop_callback()
        
    def on_scan(icon, item):
        if scan_callback:
            scan_callback()

    menu = (
        pystray.MenuItem('Organize Now', on_scan),
        pystray.MenuItem('Quit', on_quit)
    )
    icon = pystray.Icon("Chaos Organizer", image, "Chaos Organizer", menu)
    
    return icon
