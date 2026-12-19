
from pathlib import Path
from pypdf import PdfReader
from bs4 import BeautifulSoup


def load_txt(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()


def load_markdown(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()


def load_pdf(file_path):
    reader = PdfReader(file_path)

    pages = []

    for page in reader.pages:
        text = page.extract_text()

        if text:
            pages.append(text)

    return "\n".join(pages)


def load_html(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        html_content = file.read()

    soup = BeautifulSoup(html_content, "html.parser")

    for element in soup(["script", "style"]):
        element.decompose()

    return soup.get_text(separator=" ", strip=True)


def load_document(file_path):
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = path.suffix.lower()

    if extension == ".txt":
        content = load_txt(path)

    elif extension == ".md":
        content = load_markdown(path)

    elif extension == ".pdf":
        content = load_pdf(path)

    elif extension == ".html":
        content = load_html(path)

    else:
        raise ValueError("Unsupported document format")

    return {
        "filename": path.name,
        "file_type": extension,
        "content": content,
        "source": str(path)
    }
