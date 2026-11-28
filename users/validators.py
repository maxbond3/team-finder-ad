import re
from urllib.parse import urlparse

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator


def normalize_phone(phone: str) -> str:
    cleaned = phone.strip()
    if not re.fullmatch(r"(8|\+7)\d{10}", cleaned):
        raise ValidationError("Введите номер телефона в формате 8XXXXXXXXXX или +7XXXXXXXXXX.")
    if cleaned.startswith("8"):
        return "+7" + cleaned[1:]
    return cleaned


def validate_github_url(url: str) -> str:
    if not url:
        return ""
    validator = URLValidator()
    try:
        validator(url)
    except ValidationError:
        raise ValidationError("Введите корректную ссылку.")

    parsed = urlparse(url)
    if parsed.hostname not in ("github.com", "://github.com"):
        raise ValidationError("Ссылка должна вести на github.com.")
    return url
