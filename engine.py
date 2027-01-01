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
    height=1920,
    cell_width=90,
    cell_height=25,
    seed=42,
    brightness_boost=1.5
):

    random.seed(seed)

    image = load_img(source)

    image = crop_vertical(image, width, height)

    image = ImageEnhance.Brightness(image).enhance(brightness_boost)
    image = ImageEnhance.Color(image).enhance(1.15)

    pixels = image.load()

    image_array = np.array(image)

    gray = cv2.cvtColor(
        image_array, cv2.COLOR_RGB2GRAY
    )

    edges = cv2.Canny(
        gray,
        threshold1=45,
        threshold2=130
    )

    edges = cv2.GaussianBlur(
        edges,
        (3, 3),
        0
    )

    output = Image.new(
        "RGB",
        (width, height),
        (8, 8, 12)
    )

    draw = ImageDraw.Draw(output)

    available_fonts = get_fonts()

    languages = [
        language for language in WORDS
        if language in available_fonts
    ]

    if not languages:
        raise ValueError(
            "No multilingual fonts found. "
            "Please add font files to the fonts folder."
        )

    columns = width // cell_width
    rows = height // cell_height

    for row in range(rows):

        for col in range(columns):

            x = col * cell_width
            y = row * cell_height

            sample_x = min(
                x + cell_width // 2,
                width - 1
            )

            sample_y = min(
                y + cell_height // 2,
                height - 1
            )

            r, g, b = pixels[sample_x, sample_y]

            brightness = (
                0.299 * r +
                0.587 * g +
                0.114 * b
            )

            # if brightness < 60:
            #     font_size = 9
            # elif brightness < 130:
            #     font_size = 11
            # elif brightness < 200:
            #     font_size = 13
            # else:
            #     font_size = 15

            edge_strength = edges[sample_y, sample_x] / 255.0

            if brightness < 60:
                font_size = 9
            elif brightness < 130:
                font_size = 11
            elif brightness < 200:
                font_size = 13
            else:
                font_size = 15

            detail_strength = 1.0

            font_size = int(
                font_size - (edge_strength * 4 * detail_strength)
            )

            font_size = max(7, min(15, font_size))

            language = random.choice(languages)

            word = random.choice(WORDS[language])

            font = ImageFont.truetype(
                available_fonts[language],
                font_size
            )

            while (
                draw.textbbox((0, 0), word, font=font)[2]
                > cell_width - 4
                and font_size > 7
            ):

                font_size -= 1

                font = ImageFont.truetype(
                    available_fonts[language],
                    font_size
                )

            # color = (r, g, b)

            # if brightness < 65:

            #     color = tuple(
            #         min(255, int(c * 0.65 + 100))
            #         for c in color
            #     )

            def brighten_channel(value):
                normalized = value / 255.0
                corrected = 255 * (normalized ** 0.75)
                return min(255, int(corrected))

            color = tuple(
                brighten_channel(c)
                for c in (r,g,b)
            )

            color = tuple(
                min(255, int(c*1.10 + 15))
                for c in color
            )

            detail_boost = edge_strength * 35

            color = tuple(
                min(255, int(c * detail_boost))
                for c in color
            )

            draw.text(
                (x + 2, y + 2),
                word,
                font=font,
                fill=color
            )

    return output