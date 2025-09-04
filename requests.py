import os
import hashlib
from urllib.parse import urlparse
from urllib.request import urlopen, Request
import ssl
from urllib.error import URLError, HTTPError

def sanitize_filename(filename):
    """Ensure filename is safe for saving to disk."""
    return "".join(c for c in filename if c.isalnum() or c in (' ', '.', '_', '-')).strip()

def get_file_hash(filepath):
    """Generate a hash of the file to detect duplicates."""
    hasher = hashlib.md5()
    try:
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        return hasher.hexdigest()
    except FileNotFoundError:
        return None

def fetch_image(url, save_dir="Fetched_Images"):
    """Fetch and save an image from a given URL."""
    try:
        # Create directory if it doesn't exist
        os.makedirs(save_dir, exist_ok=True)

        # Create SSL context to handle HTTPS (with relaxed security)
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

        # Set headers to mimic a browser
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Accept": "image/*"
        }
        
        # Make request
        req = Request(url, headers=headers)
        response = urlopen(req, timeout=10, context=ctx)

        # Check Content-Type before saving
        content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/"):
            print(f"✗ Skipped (not an image): {url}")
            response.close()
            return

        # Extract filename from URL
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        if not filename or '.' not in filename:
            # Generate a filename based on URL hash if none found
            url_hash = hashlib.md5(url.encode()).hexdigest()[:8]
            filename = f"image_{url_hash}.jpg"

        filename = sanitize_filename(filename)
        filepath = os.path.join(save_dir, filename)

        # Read response content
        content = response.read()
        response.close()
        
        # Calculate hash of new content
        new_hash = hashlib.md5(content).hexdigest()
        
        # Check for existing file and compare hashes
        existing_hash = get_file_hash(filepath)
        if existing_hash and existing_hash == new_hash:
            print(f"⚠ Duplicate skipped: {filename}")
            return

        # Save file
        with open(filepath, "wb") as f:
            f.write(content)

        print(f"✓ Successfully fetched: {filename}")
        print(f"✓ Image saved to {filepath}")

    except ValueError as e:
        if "unknown url type" in str(e).lower():
            print("✗ Invalid URL (missing http/https).")
        else:
            print(f"✗ URL error: {e}")
    except HTTPError as e:
        print(f"✗ HTTP error: {e.code} {e.reason}")
    except URLError as e:
        if "timed out" in str(e.reason).lower():
            print("✗ Connection timed out.")
        else:
            print(f"✗ Network error: {e.reason}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")

def main():
    print("=" * 50)
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web")
    print("=" * 50)
    print()

    # Get multiple URLs from user
    urls_input = input("Enter one or more image URLs (separated by commas): ").strip()
    
    if not urls_input:
        print("No URLs provided. Exiting.")
        return
        
    urls = [url.strip() for url in urls_input.split(",") if url.strip()]
    
    print(f"\nProcessing {len(urls)} URL(s)...\n")
    
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] Downloading: {url}")
        fetch_image(url)
        print()

    print("=" * 50)
    print("Download process completed!")
    print("Connection strengthened. Community enriched.")
    print("=" * 50)

if __name__ == "__main__":
    main()
