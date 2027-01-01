from PIL import Image
from pathlib import Path

SUPPORTED_FORMATS = {
    "JPEG",
    "PNG",
    "WEBP"
}

def load_img(source):
    try:
        image = image.open(source)

        if image.format not in SUPPORTED_FORMATS:
            raise ValueError("UNSUPPORTED IMAGE FORMAT")

        image = image.convert("RGB")

        return image
    except Exception as error:
        raise ValueError(
            f"COULD NOT LOAD IMAGE: {error}"
        )

def get_img_info(img):
    return{
        "width": img.width,
        "height": img.height,
        "aspect_ratio": round(
            img.width / img.height, 2
        )
    }