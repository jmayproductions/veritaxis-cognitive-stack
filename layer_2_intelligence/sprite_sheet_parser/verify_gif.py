from PIL import Image

def verify_gif(file_path):
    try:
        with Image.open(file_path) as img:
            if img.format == "GIF":
                print(f"{file_path} is a valid GIF file.")
            else:
                print(f"{file_path} is not a GIF file. Detected format: {img.format}")
    except Exception as e:
        print(f"Error verifying {file_path}: {e}")

if __name__ == "__main__":
    verify_gif("test.gif")
