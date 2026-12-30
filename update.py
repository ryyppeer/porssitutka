import json, re, time, html, logging
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import quote
import requests, feedparser, yfinance as yf, trafilatura
from deep_translator import GoogleTranslator
from googlenewsdecoder import gnewsdecoder

ROOT=Path(__file__).parent
logging.basicConfig(level=logging.INFO,format='%(levelname)s %(message)s')
config=json.loads((ROOT/'config.json').read_text(encoding='utf-8'))
old=json.loads((ROOT/'data.json').read_text(encoding='utf-8')) if (ROOT/'data.json').exists() else {}
translator=GoogleTranslator(source='auto',target='fi')

def fi(text):
    text=re.sub(r'\s+',' ',html.unescape(text or '')).strip()
    if not text:return ''
    try:return translator.translate(text[:4800]) or text
    except Exception as e:
        logging.warning('Kaannos epaonnistui: %s',e)
        return text

def quote_data(symbol):
    try:
        hist=yf.Ticker(symbol).history(period='7d',interval='1d',auto_adjust=False).dropna(subset=['Close'])
        if hist.empty:raise ValueError('Ei kursseja')
        current=float(hist['Close'].iloc[-1]);prev=float(hist['Close'].iloc[-2]) if len(hist)>1 else None
        delta=round(current-prev,4) if prev else None
        currency='EUR' if symbol.endswith('.HE') else ('pistetta' if symbol.startswith('^') else 'USD')
        if symbol.endswith('.OL'):currency='NOK'
        return {'price':round(current,2),'change':delta,'change_percent':round(100*delta/prev,2) if prev else None,'currency':currency}
    except Exception as e:
        logging.warning('Kurssi %s: %s',symbol,e)
        return None

def article_excerpt(link):
    try:
        decoded=gnewsdecoder(link,interval=0)
        url=decoded.get('decoded_url') if isinstance(decoded,dict) and decoded.get('status') else link
        if not url.startswith(('https://','http://')):return None
        downloaded=trafilatura.fetch_url(url)
        text=trafilatura.extract(downloaded,include_comments=False,include_tables=False) if downloaded else None
        if not text:return None
        text=re.sub(r'\s+',' ',text).strip()
        # Poimitaan alkuosan informatiiviset virkkeet. Ei luoda keksittya sisaltoa.
        sentences=re.split(r'(?<=[.!?])\s+',text[:5000])
        useful=[x for x in sentences[:12] if 45<=len(x)<=360]
        if len(useful)<2:return None
        return fi(' '.join(useful[:2]))
    except Exception as e:
        logging.info('Artikkelin luku epaonnistui: %s',e)
        return None

def news_for(item):
    name=item['name'];symbol=item['symbol'].split('.')[0]
    query=f'"{name}" {symbol} stock when:7d'
    url='https://news.google.com/rss/search?q='+quote(query)+'&hl=en-US&gl=US&ceid=US:en'
    response=requests.get(url,timeout=20,headers={'User-Agent':'Mozilla/5.0'})
    response.raise_for_status()
    feed=feedparser.parse(response.content)
    output=[];seen=set()
    for entry in feed.entries:
        raw=entry.get('title','').strip()
        if not raw:continue
        title,sep,source=raw.rpartition(' - ')
        if not sep:title,source=raw,'Google News'
        if title.lower() in seen:continue
        seen.add(title.lower())
        excerpt=article_excerpt(entry.get('link',''))
        # Jos alkuperainen artikkeli ei aukea, RSS:n mahdollinen kuvaus kelpaa vain jos se on muutakin kuin linkkilista.
        if not excerpt:
            desc=re.sub(r'<[^>]+>',' ',entry.get('summary',''))
            desc=re.sub(r'\s+',' ',html.unescape(desc)).strip()
            if len(desc)>140 and title.lower() not in desc.lower() and 'http' not in desc:
                excerpt=fi(desc[:420])
        if not excerpt:excerpt='Artikkelin sisaltoa ei saatu luettua. Avaa alkuperainen uutinen otsikosta.'
        dt=entry.get('published_parsed')
        output.append({'title':fi(title),'summary':excerpt,'url':entry.get('link',''), 'published':time.strftime('%d.%m.%Y %H:%M UTC',dt) if dt else '', 'source':source})
        if len(output)==3:break
    return output

def old_item(group,symbol):
    return next((x for x in old.get(group,[]) if x.get('symbol')==symbol),{})

def build(group):
    output=[]
    for item in config[group]:
        symbol=item['symbol'];prior=old_item(group,symbol)
        result={**item,**(quote_data(symbol) or {k:prior.get(k) for k in ('price','change','change_percent','currency')})}
        if group=='stocks':
            try:result['news']=news_for(item)
            except Exception as e:
                logging.warning('Uutiset %s: %s',symbol,e)
                result['news']=prior.get('news',[])
        output.append(result)
        time.sleep(0.5)
    return output

if __name__=='__main__':
    data={'updated_at':datetime.now(timezone.utc).isoformat(),'indices':build('indices'),'stocks':build('stocks')}
    (ROOT/'data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Paivitetty',len(data['stocks']),'osaketta')
