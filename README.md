# Pörssitutka USA (ilmainen)

Mobiiliystävällinen staattinen sivusto: NVDA, MSFT, AAPL, AMZN, GOOGL ja IREN. Python hakee Google News -RSS-otsikot ja mahdolliset lyhyet kuvaukset, näyttää ne suoraan sivulla suomenkielisen hakunäkymän avulla. **Ei tekoälytiivistystä eikä automaattista englanti–suomi-käännöstä.** Jos kuvausta ei ole, nosto perustuu vain otsikkoon. Lähde ja päiväys säilyvät.

## Julkaisu GitHub Pagesiin
1. Luo GitHubiin **julkinen** repositorio nimeltä `porssitutka` (GitHub Free -tili riittää).
2. Pura ZIP ja siirrä **sen sisällä olevat** `site`-, `scripts`- ja `.github`-kansiot repositorion juureen. Huomaa piilotettu `.github`-kansio. Helpoin tapa tietokoneella on GitHub Desktop tai git; verkkokäyttöliittymässä luo tiedostot samoilla poluilla.
3. Varmista, että oletushaara on `main`. Valitse **Settings → Pages → Build and deployment → Source: GitHub Actions**.
4. Avaa **Actions → Paivita porssiuutiset ja julkaise → Run workflow** (tai odota push-käynnistystä). Tarkista, että molemmat vaiheet onnistuvat.
5. Sivustosi osoite on yleensä `https://KÄYTTÄJÄTUNNUS.github.io/porssitutka/`. Avaa puhelimella ja lisää aloitusnäyttöön selaimen valikosta.

Uutiset haetaan noin 30 minuutin välein (17 ja 47 minuuttia tasatunnin jälkeen UTC). Ajastukset voivat viivästyä tai jäädä väliin. GitHub voi poistaa käyttämättömän julkisen repositorion ajastuksen käytöstä 60 päivän toimettomuuden jälkeen. Tarkista Actions silloin tällöin.

## Rajoitukset
- Google News RSS on epävirallinen/ei-taattu rajapinta; palvelun saatavuus ja käyttöehdot voivat muuttua. Käytä vain henkilökohtaiseen, ei-kaupalliseen uutisseurantaan ja tarkista lähteen ehdot ennen julkista jakamista.
- Uutiset eivät aina ole suomeksi, vaikka hakukieli on suomi. Otsikkopohjainen nosto ei ole koko artikkelin tiivistelmä.
- Kurssitiedot ovat linkkeinä TradingView-palveluun, eivät reaaliaikaisina numeroina sivulla.
- Jos RSS-haku epäonnistuu, aiemmat uutiset säilyvät **vain saman työnkulkuajon sisällä**, jos news.json oli mukana lähdekoodissa. Muuten sivu näyttää saatavuusilmoituksen.
- Julkiseen repositorioon ei saa lisätä salasanoja tai API-avaimia.

## Paikallinen testaus
`python scripts/update.py` (vaatii internetin), sitten `python -m http.server 8000 -d site` ja avaa `http://localhost:8000`. Pelkkä HTML-tiedoston avaaminen ei välttämättä lataa JSONia selaimen paikallisten tiedostojen rajoitusten vuoksi.
