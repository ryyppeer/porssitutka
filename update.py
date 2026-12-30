import json, re, time, html, logging
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import quote
import requests, feedparser, yfinance as yf
from deep_translator import GoogleTranslator

ROOT=Path(__file__).parent
logging.basicConfig(level=logging.INFO,format='%(levelname)s %(message)s')
config=json.loads((ROOT/'config.json').read_text(encoding='utf-8'))
old=json.loads((ROOT/'data.json').read_text(encoding='utf-8')) if (ROOT/'data.json').exists() else {}
translator=GoogleTranslator(source='auto',target='fi')

def fi(text):
    text=re.sub(r'<[^>]+>',' ',html.unescape(text or ''))
    text=re.sub(r'\s+',' ',text).strip()
    if not text:return ''
    try:return translator.translate(text[:450]) or text
    except Exception as e:
        logging.warning('Käännös epäonnistui: %s',e)
        return text

def quote_data(symbol):
    try:
        hist=yf.Ticker(symbol).history(period='7d',interval='1d',auto_adjust=False)
        hist=hist.dropna(subset=['Close'])
        if hist.empty:raise ValueError('ei kursseja')
        current=float(hist['Close'].iloc[-1]); previous=float(hist['Close'].iloc[-2]) if len(hist)>1 else None
        delta=round(current-previous,4) if previous else None
        pct=round(100*delta/previous,2) if previous else None
        currency='EUR' if symbol.endswith('.HE') else ('USD' if symbol!='^OMXH25' else 'pistettä')
        if symbol.startswith('^'):currency='pistettä'
        if symbol=='BTC-USD':currency='USD'
        return {'price':round(current,2),'change':delta,'change_percent':pct,'currency':currency}
    except Exception as e:
        logging.warning('Kurssi %s: %s',symbol,e)
        return None

def news_for(item):
    # Yrityksen nimi ja ticker yhdessä vähentävät virheellisiä osumia.
    name=item['name'];symbol=item['symbol'].split('.')[0]
    query=f'"{name}" {symbol} stock when:7d'
    url='https://news.google.com/rss/search?q='+quote(query)+'&hl=en-US&gl=US&ceid=US:en'
    response=requests.get(url,timeout=20,headers={'User-Agent':'Mozilla/5.0'})
    response.raise_for_status()
    feed=feedparser.parse(response.content)
    out=[];seen=set()
    for entry in feed.entries:
        raw=entry.get('title','').strip()
        if not raw:continue
        # Google News -otsikon viimeinen osa on yleensä julkaisija.
        title,sep,source=raw.rpartition(' - ')
        if not sep:title,source=raw,entry.get('source',{}).get('title','Google News')
        key=title.lower()
        if key in seen:continue
        seen.add(key)
        description=re.sub(r'<[^>]+>',' ',entry.get('summary',''))
        description=re.sub(r'\s+',' ',html.unescape(description)).strip()
        # RSS-kuvaus on usein vain otsikon toisto; älä keksi uutisen sisältöä.
        summary=fi(description[:260]) if description and title.lower() not in description.lower() else fi(title)
        dt=entry.get('published_parsed')
        published=time.strftime('%d.%m.%Y %H:%M UTC',dt) if dt else ''
        out.append({'title':fi(title),'summary':summary,'url':entry.get('link',''),'published':published,'source':source})
        if len(out)==3:break
    return out

def old_item(group,symbol):
    return next((x for x in old.get(group,[]) if x.get('symbol')==symbol),{})

def build(group):
    output=[]
    for item in config[group]:
        symbol=item['symbol']; prior=old_item(group,symbol)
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
    print('Päivitetty:',len(data['stocks']),'osaketta')