import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse

def scrape_url(url: str) -> tuple[str, dict]:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }
    response = requests.get(url, headers=headers, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    
    title = soup.title.string.strip() if soup.title and soup.title.string else ""
    meta_desc_tag = soup.find("meta", attrs={"name": "description"})
    description = meta_desc_tag["content"].strip() if meta_desc_tag and meta_desc_tag.get("content") else ""
    parsed_url = urlparse(url)
    domain = parsed_url.netloc.replace("www.", "")
    
    metadata = {
        "url": url,
        "domain": domain,
        "title": title,
        "description": description
    }

    for tag in soup(["script", "style", "nav", "footer", "header", "noscript", "svg"]):
        tag.decompose()

    text = soup.get_text(separator=" ", strip=True)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return " ".join(lines), metadata


def chunk_text(text: str, metadata: dict = None, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    words = text.split()
    chunks = []
    start = 0
    
    meta_prefix = ""
    if metadata:
        meta_prefix = (
            f"Source URL: {metadata.get('url', '')}\n"
            f"Domain/Company: {metadata.get('domain', '')}\n"
            f"Page Title: {metadata.get('title', '')}\n"
            f"Description: {metadata.get('description', '')}\n"
            f"---\n"
        )

    while start < len(words):
        end = start + chunk_size
        chunk_content = " ".join(words[start:end])
        chunk = meta_prefix + chunk_content
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks
