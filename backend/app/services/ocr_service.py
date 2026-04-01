import pytesseract
from pdf2image import convert_from_path
from PIL import Image, ImageFilter, ImageOps

from app.utils.text_cleaner import clean_ocr_text


def preprocess_image_for_ocr(image: Image.Image) -> Image.Image:
    image = image.convert("L")
    image = ImageOps.autocontrast(image)
    image = image.filter(ImageFilter.MedianFilter())
    return image


def ocr_image(file_path: str, lang: str = "fra+eng") -> tuple[list[str], int]:
    image = Image.open(file_path)
    image = preprocess_image_for_ocr(image)
    text = pytesseract.image_to_string(image, lang=lang)
    page_texts = [clean_ocr_text(text)]
    return page_texts, 1


def ocr_pdf(file_path: str, lang: str = "fra+eng") -> tuple[list[str], int]:
    pages = convert_from_path(file_path, dpi=300)
    page_texts: list[str] = []
    for page in pages:
        img = preprocess_image_for_ocr(page)
        text = pytesseract.image_to_string(img, lang=lang)
        page_texts.append(clean_ocr_text(text))
    return page_texts, len(pages)
