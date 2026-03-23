import os
import zipfile
import requests


def download_zip_file(url, destination):
    """Download a ZIP file from the given URL to the destination path."""
    try:
        print(f"Downloading from {url}...")
        response = requests.get(url)
        response.raise_for_status()
        with open(destination, "wb") as f:
            f.write(response.content)
        print(f"Downloaded {url} to {destination}")
    except Exception as e:
        print(f"Error downloading {url}: {e}")


def extract_zip_file(zip_path, extract_to):
    """Extract the ZIP file at zip_path into the extract_to directory."""
    try:
        os.makedirs(extract_to, exist_ok=True)
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(extract_to)
        print(f"Extracted {zip_path} into {extract_to}")
    except Exception as e:
        print(f"Error extracting {zip_path}: {e}")


def main():
    # Replace the URLs below with the actual GitHub repository ZIP URLs
    zip_files = {
        "tiger-master.zip": "https://github.com/owner/tiger/archive/refs/heads/master.zip",
        "TagSprite-master.zip": "https://github.com/owner/TagSprite/archive/refs/heads/master.zip",
        "Spritesheet-Maker-main.zip": "https://github.com/owner/Spritesheet-Maker/archive/refs/heads/main.zip",
        "SpriteFactory-develop.zip": "https://github.com/owner/SpriteFactory/archive/refs/heads/develop.zip",
        "spright-main.zip": "https://github.com/owner/spright/archive/refs/heads/main.zip",
        "extra-repo1.zip": "https://github.com/owner/extra-repo1/archive/refs/heads/main.zip",
        "extra-repo2.zip": "https://github.com/owner/extra-repo2/archive/refs/heads/main.zip",
        "extra-repo3.zip": "https://github.com/owner/extra-repo3/archive/refs/heads/main.zip"
    }

    output_dir = os.getcwd()  # Use current working directory; adjust if needed
    
    for fname, url in zip_files.items():
        zip_path = os.path.join(output_dir, fname)
        download_zip_file(url, zip_path)

        # Extract into a directory named after the zip file (without extension)
        extract_dir = os.path.join(output_dir, os.path.splitext(fname)[0])
        extract_zip_file(zip_path, extract_dir)


if __name__ == "__main__":
    main()
