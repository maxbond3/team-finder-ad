import random
import uuid
from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont

from team_finder.constants import AVATAR_FONT_SIZE, AVATAR_SIZE

BG_COLORS = [
    "#5C7CFA",
    "#3BC9DB",
    "#38D9A9",
    "#69DB7C",
    "#A9E34B",
    "#FFD43B",
    "#FFA94D",
    "#FF8787",
    "#F783AC",
    "#DA77F2",
    "#9775FA",
    "#748FFC",
]


def generate_default_avatar(name: str) -> ContentFile:
    size = AVATAR_SIZE
    bg_color = random.choice(BG_COLORS)
    image = Image.new("RGB", size, color=bg_color)
    draw = ImageDraw.Draw(image)

    letter = name.strip()[0].upper() if name and name.strip() else "U"
    font_path = (
        Path(settings.BASE_DIR) / "static" / "fonts" / "Neue_Haas_Grotesk_Display_Pro_75_Bold.otf"
    )

    try:
        font = ImageFont.truetype(str(font_path), AVATAR_FONT_SIZE)
    except OSError:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), letter, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    position = ((size[0] - text_width) / 2 - bbox[0], (size[1] - text_height) / 2 - bbox[1])

    draw.text(position, letter, fill="#FFFFFF", font=font)

    buffer = BytesIO()
    image.save(buffer, format="PNG")
    filename = f"avatar_{uuid.uuid4()}.png"
    return ContentFile(buffer.getvalue(), name=filename)
