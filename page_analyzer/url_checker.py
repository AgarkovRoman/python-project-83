import requests
from bs4 import BeautifulSoup

MAX_LENGTH = 200


def truncate(text):
    if text is None:
        return None
    if len(text) > MAX_LENGTH:
        return f'{text[:MAX_LENGTH]}...'
    return text


def check_url(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')

    h1 = soup.h1.get_text(strip=True) if soup.h1 else None
    title = soup.title.get_text(strip=True) if soup.title else None

    meta_description = soup.find('meta', attrs={'name': 'description'})
    description = (
        meta_description.get('content', '').strip() if meta_description else None
    )

    return {
        'status_code': response.status_code,
        'h1': truncate(h1),
        'title': truncate(title),
        'description': truncate(description),
    }
