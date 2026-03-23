import os


def scan_unzipped_archives(directory='.'): 
    """Scan the given directory for ZIP files and report which ones are unextracted."""
    files = os.listdir(directory)
    zip_files = [f for f in files if f.lower().endswith('.zip')]
    print(f"Found {len(zip_files)} ZIP files in {directory}:")
    for zip_file in zip_files:
        # Assume extracted folder is named same as zip file without the extension
        extracted_folder = os.path.splitext(zip_file)[0]
        if extracted_folder in files:
            status = "Extracted"
        else:
            status = "Not extracted"
        print(f"{zip_file}: {status}")


if __name__ == '__main__':
    scan_unzipped_archives('.')
