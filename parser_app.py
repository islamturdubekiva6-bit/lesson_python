import requests
from bs4 import BeautifulSoup as BS

URL = 'https://www.pixpa.com/ru/blog/best-wix-alternatives'
HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

def get_html(url, params=None):
    return requests.get(url, headers=HEADERS, params=params, timeout=30)

def get_data(html):
    bs = BS(html, features='html.parser')
    items = bs.find_all(['h1', 'h2', 'h3'])
    result = []

    for item in items:
        title = item.get_text(strip=True)
        if title:
            result.append({'title': title})
    return result

def parsing_site():
    response = get_html(URL)
    if response.status_code == 200:
        response.encoding = 'utf-8'
        return get_data(response.text)
    else:
        raise Exception(f'Ошибка парсинга! Код: {response.status_code}')

if __name__ == '__main__':
    for row in parsing_site():
        print(row)