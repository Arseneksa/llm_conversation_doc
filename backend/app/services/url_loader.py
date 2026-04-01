import requests
from bs4 import BeautifulSoup

from app.utils.text_cleaner import normalize_whitespace


def load_url_text(url: str) -> str:
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    text = soup.get_text("\n")
    return normalize_whitespace(text)
