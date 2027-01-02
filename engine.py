from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
from pathlib import Path
import random
import cv2
import numpy as np

BASE_DIR = Path(__file__).parent
FONT_DIR = BASE_DIR / "fonts"

SUPPORTED_FORMATS = {
    "JPG",
    "JPEG",
    "PNG",
    "WEBP"
}

WORDS = {
    "english": [
        "dream", "create", "beauty", "light",
        "vision", "future", "art", "life",
        "inspire", "freedom", "hope", "love"
    ],

    "hindi": [
        "सपना", "प्रेम", "जीवन", "सुंदर",
        "प्रकाश", "कला", "आशा", "शांति",
        "खुशी", "विश्वास"
    ],

    "arabic": [
        "حب", "حياة", "نور", "جمال",
        "أمل", "سلام", "فن", "حلم"
    ],

    "japanese": [
        "夢", "愛", "光", "美",
        "希望", "未来", "芸術", "心"
    ]
}

FONT_FILES = {
    "english": "NotoSans-Regular.ttf",
    "hindi": "NotoSansDevanagari-Regular.ttf",
    "arabic": "NotoSansArabic-Regular.ttf",
    "japanese": "NotoSansJP-Regular.ttf"
}

def load_img(source):
    try:
        image = Image.open(source)

        if image.format not in SUPPORTED_FORMATS:
            raise ValueError("UNSUPPORTED IMAGE FORMAT")

        image = ImageOps.exif_transpose(image)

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

def crop_vertical(img, width, height):
    target_ratio = width / height
    original_ratio = img.width / img.height

    if original_ratio > target_ratio:
        new_width = int(img.height * target_ratio)
        left = (img.width - new_width) // 2
        img = img.crop((
            left, 0,
            left + new_width,
            img.height
        ))
    else:
        new_height = int(img.width / target_ratio)
        top = (img.height - new_height) // 2
        img = img.crop((
            0, top,
            img.width,
            top + new_height
        ))

    return img.resize(
        (width, height),
        Image.Resampling.LANCZOS
    )

def get_fonts():
    fonts = {}
    for language, filename in FONT_FILES.items():
        path = FONT_DIR / filename
        if path.exists():
            fonts[language] = str(path)

    return fonts

def generate_text_portrait(
    source,
    width=1080,
    height=1440,
    cell_width=60,
    cell_height=22,
    seed=42,
    brightness_boost=1.6,
    detail_strength=1.0
):

    random.seed(seed)

    image = load_img(source)
    image = crop_vertical(image, width, height)

    # Improve image visibility
    image = ImageEnhance.Brightness(image).enhance(brightness_boost)
    image = ImageEnhance.Color(image).enhance(1.25)
    image = ImageEnhance.Contrast(image).enhance(1.15)

    # Gamma correction
    image_array = np.array(image).astype(np.float32) / 255.0
    image_array = np.power(image_array, 0.65)
    image_array = np.clip(image_array * 255, 0, 255).astype(np.uint8)

    image = Image.fromarray(image_array)
    pixels = image.load()

    # Detect image edges
    gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, 45, 130)
    edges = cv2.GaussianBlur(edges, (3, 3), 0)

    # Create output
    output = Image.new("RGB", (width, height), (5, 5, 10))
    draw = ImageDraw.Draw(output)

    available_fonts = get_fonts()

    languages = [
        language for language in WORDS
        if language in available_fonts
    ]

    if not languages:
        raise ValueError("No multilingual fonts found.")

    # Fill the entire image with text
    for y in range(0, height, cell_height):

        for x in range(0, width, cell_width):

            sample_x = min(x + cell_width // 2, width - 1)
            sample_y = min(y + cell_height // 2, height - 1)

            #r, g, b = pixels[sample_x, sample_y]

            cell = image.crop((
                x, y,
                min(x + cell_width, width),
                min(y + cell_height, height)
            ))

            r, g, b = np.array(cell).mean(axis=(0,1)).astype(int)

            brightness = (
                0.299 * r +
                0.587 * g +
                0.114 * b
            )

            # edge_strength = edges[sample_y, sample_x] / 255.0

            edge_cell = edges[
                y:min(y+cell_height, height),
                x:min(x+cell_width, width)
            ]

            edge_strength = float(edge_cell.mean()) / 255.0

            # Text size
            font_size = 10 + int(brightness / 255 * 5)

            font_size -= int(edge_strength * detail_strength * 2)

            font_size = max(9, min(13, font_size))

            # Select multilingual text
            language = random.choice(languages)
            word = random.choice(WORDS[language])

            font = ImageFont.truetype(
                available_fonts[language],
                font_size
            )

            # Fit word inside its cell
            while (
                draw.textbbox((0, 0), word, font=font)[2]
                > cell_width - 4
                and font_size > 9
            ):
                font_size -= 1

                font = ImageFont.truetype(
                    available_fonts[language],
                    font_size
                )

            # Preserve some original image colour
            color = (
                min(255, int(35 + r * 0.85)),
                min(255, int(35 + g * 0.85)),
                min(255, int(35 + b * 0.85))
            )

            # Highlight important edges
            detail_boost = edge_strength * 15

            color = tuple(
                min(255, int(c + detail_boost))
                for c in color
            )

            # Draw the word
            draw.text(
                (x + 2, y + 1),
                word,
                font=font,
                fill=color
            )

    return output