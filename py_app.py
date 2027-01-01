import sys

from engine import load_img, get_img_info

if len(sys.argv) < 2:
    print("Usage: python py_app.py image.jpg")
    sys.exit(1)

img_path = sys.argv[1]

try:
    img = load_img(img_path)
    info = get_img_info(img)
    print("IMAGE LOADED SUCCESSFULLY")

    print(f"Width: {info['width']} px")
    print(f"Width: {info['height']} px")
    print(f"Width: {info['aspect_ratio']}")

except Exception as error:
    print("Error:", error)