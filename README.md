# Pörssitutka 10

Mobiiliystävällinen maksuton pörssisivu, jossa on 10 osaketta, niiden päivittäinen kurssimuutos ja 3 uusinta uutista osaketta kohti. Lisäksi S&P 500, Nasdaq Composite, OMX Helsinki 25 ja Bitcoin.

## Käyttöönotto GitHubissa
1. Luo **julkinen** GitHub-repositorio (esim. `porssitutka`). Lataa tämän ZIPin **sisältö** repositorion juureen (ei ylimääräiseen kansioon).
2. Avaa **Settings → Pages**. Valitse **Deploy from a branch**, haara **main**, kansio **/(root)** ja **Save**.
3. Avaa **Actions → Paivita porssitutka → Run workflow**. Ensimmäinen ajo täyttää `data.json`-tiedoston. Jos työnkulku ei saa kirjoittaa, avaa **Settings → Actions → General → Workflow permissions → Read and write permissions**.
4. Odota Pages-julkaisua. Sivun osoite on tavallisesti `https://KAYTTAJA.github.io/porssitutka/`.
5. Vaihda seurattavat osakkeet tiedostossa `config.json` (symbolit Yahoo Financen muodossa). Pidä listalla 10 osaketta ja suorita työnkulku uudelleen.

## Miten päivitys toimii
GitHub Actions ajaa `update.py`-skriptin arkisin viisi kertaa päivässä UTC-aikaan. Kurssit haetaan Yahoo Finance -palvelusta `yfinance`-kirjastolla ja uutisotsikot Google News RSS -syötteestä. Otsikot ja RSS-lyhennelmät käännetään suomeksi Google Translate -palvelun epävirallisella rajapinnalla. RSS ei aina tarjoa varsinaista artikkelitekstiä, joten tiivistelmä voi olla vain otsikon suomenkielinen versio. Kolme viimeisintä saatavilla olevaa hakutulosta näytetään, eikä tuloksia keksitä. Uutisen otsikosta pääsee lähdeartikkeliin.

**Huomio:** Kurssit ovat viimeisimmän saatavilla olevan päiväpäätöksen tietoja, eivät reaaliaikaisia pörssikursseja. Ulkoiset maksuttomat palvelut voivat rajoittaa käyttöä tai muuttaa rajapintojaan. Päivitysvirheessä edelliset tiedot säilyvät, jos niitä on. GitHub voi viivästyttää ajastettuja ajoja. Sivun avaaminen suoraan `file://`-osoitteesta ei yleensä lataa JSONia: julkaise GitHub Pagesissa tai käytä paikallista HTTP-palvelinta (`python -m http.server`).

Ei sijoitussuositus.

**Anthropic:** Nasdaq-tunnus ANT.
