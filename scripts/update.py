import datetime as dt
import html
import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'site' / 'news.json'
STOCKS = {
    'NVDA': ('Nvidia', '"Nvidia" osake'),
    'MSFT': ('Microsoft', '"Microsoft" osake'),
    'AAPL': ('Apple', '"Apple" osake'),
    'AMZN': ('Amazon', '"Amazon" osake'),
    'GOOGL': ('Alphabet', '"Alphabet" Google osake'),
    'IREN': ('IREN', '"IREN" osake datakeskus'),
}

def clean(text):
    text = re.sub(r'<[^>]+>', ' ', html.unescape(text or ''))
    return re.sub(r'\s+', ' ', text).strip()

def summarize(title, description):
    # No machine translation or invented analysis. Finnish metadata only.
    desc = clean(description)
    title = clean(title)
    # Google News descriptions frequently contain link lists rather than article text.
    if len(desc) > 65 and not ('http' in desc or 'Lue lisää' in desc or desc.count(' - ') > 3):
        sentences = re.split(r'(?<=[.!?])\s+', desc)
        excerpt = ' '.join(sentences[:2])[:320].strip()
        if excerpt and excerpt.casefold() not in title.casefold():
            return excerpt, 'Syötteen kuvausteksti (ei tekoälytiivistelmä)'
    return title, 'Otsikkopohjainen nosto (ei artikkelitiivistelmä)'

def fetch(query):
    params = urllib.parse.urlencode({'q': query, 'hl': 'fi', 'gl': 'FI', 'ceid': 'FI:fi'})
    req = urllib.request.Request('https://news.google.com/rss/search?' + params,
                                 headers={'User-Agent': 'Mozilla/5.0 PorssitutkaPersonalReader/1.0'})
    with urllib.request.urlopen(req, timeout=18) as response:
        raw = response.read(1_500_000)
    root = ET.fromstring(raw)
    items = []
    for item in root.findall('./channel/item'):
        title = clean(item.findtext('title'))
        url = item.findtext('link') or ''
        if not title or not url.startswith('https://'):
            continue
        summary, kind = summarize(title, item.findtext('description'))
        items.append({'title': title, 'summary': summary, 'summaryType': kind,
                      'date': item.findtext('pubDate') or '',
                      'source': clean(item.findtext('source')) or 'Google News', 'url': url})
        if len(items) >= 3:
            break
    return items

def main():
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
    old = {}
    if OUT.exists():
        try:
            old = json.loads(OUT.read_text(encoding='utf-8')).get('stocks', {})
        except (ValueError, OSError):
            pass
    stocks = {}
    for ticker, (name, query) in STOCKS.items():
        try:
            articles = fetch(query)
            if not articles:
                raise ValueError('Ei tuloksia')
            stocks[ticker] = {'name': name, 'items': articles, 'updated': now, 'stale': False}
            print(ticker, len(articles))
        except Exception as exc:
            print(ticker, 'virhe:', exc)
            if ticker in old:
                stocks[ticker] = {**old[ticker], 'stale': True}
            else:
                stocks[ticker] = {'name': name, 'items': [], 'updated': None, 'stale': True}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({'generated': now, 'stocks': stocks}, ensure_ascii=False, indent=2), encoding='utf-8')

if __name__ == '__main__':
    main()
