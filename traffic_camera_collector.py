import requests
import os
import time
import signal
import sys
from datetime import datetime
from urllib.parse import urlparse

def sanitize_url(url):
    """
    Sanitize the URL to create a filesystem-safe folder name.
    Uses the netloc (domain) and path, replacing slashes with underscores.
    """
    parsed = urlparse(url)
    # Remove protocol and query/fragment for folder name
    safe_name = parsed.netloc + parsed.path.replace('/', '_').replace('?', '_').replace('&', '_')
    # Limit length to avoid long paths
    return safe_name[:100] if len(safe_name) > 100 else safe_name

def signal_handler(sig, frame):
    print('\nStopping image collection...')
    sys.exit(0)

def collect_images(urls, interval=600):
    """
    Collect images from a list of URLs every 'interval' seconds.
    Saves images in folders corresponding to each URL with timestamped filenames.
    """
    signal.signal(signal.SIGINT, signal_handler)
    print("Starting image collection. Press Ctrl+C to stop.")
    
    while True:
        for url in urls:
            try:
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    # Assume images are JPEG; adjust if needed
                    content_type = response.headers.get('content-type', '')
                    if 'image' in content_type:
                        folder = sanitize_url(url)
                        os.makedirs(folder, exist_ok=True)
                        
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        # Determine extension based on content-type
                        if 'jpeg' in content_type or 'jpg' in content_type:
                            ext = 'jpg'
                        elif 'png' in content_type:
                            ext = 'png'
                        elif 'gif' in content_type:
                            ext = 'gif'
                        else:
                            ext = 'img'  # fallback
                        
                        filename = f"{timestamp}.{ext}"
                        filepath = os.path.join(folder, filename)
                        
                        with open(filepath, 'wb') as f:
                            f.write(response.content)
                        print(f"Saved image from {url} to {filepath}")
                    else:
                        print(f"URL {url} does not return an image (content-type: {content_type})")
                else:
                    print(f"Failed to fetch {url}: HTTP {response.status_code}")
            except Exception as e:
                print(f"Error fetching {url}: {e}")
        
        print(f"Waiting {interval} seconds before next collection...")
        time.sleep(interval)

if __name__ == "__main__":
    # Example list of URLs - replace with actual traffic camera URLs
    urls = [
        "https://dot511.nebraska.gov/images/vid-002480.065-00.jpg?1758987720000",
        "https://dot511.nebraska.gov/images/vid-002480001.78.jpg?1758987780000",
        "https://dot511.nebraska.gov/images/vid-002480002-00.jpg?1758987780000",
        "https://dot511.nebraska.gov/images/vid-002480003-00.jpg?1758987780000",
        "https://dot511.nebraska.gov/images/vid-00248000401.jpg?1758987840000",
        "https://dot511.nebraska.gov/images/vid-002080443-00.jpg?1758987900000",
        "https://dot511.nebraska.gov/images/VID-00208044505-00.jpg?1758987900000",
        "https://dot511.nebraska.gov/images/VID-00208044564-00.jpg?1758987900000",
        "https://dot511.nebraska.gov/images/vid-00208044604-00.jpg?1758987900000",
        "https://dot511.nebraska.gov/images/vid-002080446A-00.jpg?1758987960000",
        "https://dot511.nebraska.gov/images/vid-00208044732-00.jpg?1758987960000",
        "https://dot511.nebraska.gov/images/vid-00208044848-00.jpg?1758987960000",
        "https://dot511.nebraska.gov/images/vid-002080449-00.jpg?1758987960000",
        "https://dot511.nebraska.gov/images/vid-002080450-00.jpg?1758987960000"

        # Add more URLs here
    ]
    
    # Start collecting images
    collect_images(urls)