import os
import zipfile


def extract_all_zips(directory='.'): 
    # Iterate over files in the given directory
    for file in os.listdir(directory):
        if file.lower().endswith('.zip'):
            zip_path = os.path.join(directory, file)
            # Use the ZIP file's base name (without extension) as extraction folder
            extract_dir = os.path.join(directory, os.path.splitext(file)[0])
            os.makedirs(extract_dir, exist_ok=True)
            try:
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(extract_dir)
                print(f"Extracted {file} into {extract_dir}")
            except Exception as e:
                print(f"Failed to extract {file}: {e}")


if __name__ == '__main__':
    # Change the working directory to the workspace root if necessary
    cwd = os.getcwd()
    print(f"Extracting ZIP files in directory: {cwd}")
    extract_all_zips(cwd)
    print("Extraction complete.")
