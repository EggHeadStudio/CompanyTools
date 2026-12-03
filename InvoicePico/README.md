# InvoicePico — Company Tools by EggHeadStudio

**Version:** 0.9.0 — premium validation build (December 2026)  
**Language:** English UI; Finnish setup instructions.  
**Deployment:** GitHub Pages; no npm installation, third-party JavaScript or backend required.  
**Data:** local IndexedDB, plus password-encrypted portable `.ipbackup` files.  
**License:** all rights reserved; see LICENSE.

## 1. Käynnistä Windows-koneellasi

Pura ZIP ensin haluamaasi paikkaan, esimerkiksi:

```text
Desktop/
  EggHeadStudio_CompanyTools/
    START_INVOICEPICO_WINDOWS.bat
    .github/workflows/deploy.yml
    InvoicePico/
      index.html
      styles.css
      src/
      assets/
      ...
```

**Helpoin tapa:** kaksoisklikkaa `START_INVOICEPICO_WINDOWS.bat`-tiedostoa.

Se käynnistää paikallisen web-palvelimen ja avaa:

`http://localhost:8000/InvoicePico/`

Jos Windows kysyy Python-asennuksesta, asenna Python (Python 3.10+). Vaihtoehtoisesti avaa VS Code -terminaali kansiossa `EggHeadStudio_CompanyTools` ja suorita:

```powershell
py -m http.server 8000
```

Tai:

```powershell
python -m http.server 8000
```

Avaa sitten osoite `http://localhost:8000/InvoicePico/`. **Älä avaa `index.html`-tiedostoa suoraan `file://`-osoitteesta:** ES-moduulit ja tietokannan turvallisuusvaatimukset edellyttävät localhostia tai HTTPS:ää.

Internet-yhteyttä ei tarvita paikallisen sovelluksen toimintaan eikä PDF:n vientiin. Asenna PWA selaimen valikosta, kun sovellus on julkaistu HTTPS-palvelimella.

## 2. Kolme valmista testikäyttäjäprofiilia

Avaa landing-pagelta **Open demos** ja valitse:

| Demo | Suunniteltu hinta | Käytössä |
|---|---:|---|
| **Simple test workspace** | €2.99/kk | laskut, kuitit, PDF, asiakkaat ja tuoterekisteri |
| **Advanced test workspace** | €4.99/kk | edellisen lisäksi tarjoukset, hyvityslaskut, alennukset |
| **Entrepreneur test workspace** | €9.99/kk | edellisten lisäksi manuaaliset palkkalaskelmapohjat |

Profiilit luodaan omiksi paikallisiksi tietokantatietueikseen, joissa on testiasiakkaita, tuoterivejä ja esimerkkiasiakirjoja. Profiilit voi palauttaa vain poistamalla kyseisen demotyötilan — älä poista selaimen kaikkia tietoja, jos tallennettuja laskuja ei ole varmuuskopioitu.

**Tärkeää:** nämä ovat testiprofiileja, eivät oikeita sähköpostilla ja salasanalla suojattuja käyttäjätilejä. Niiden käyttö ei avaa oikeaa tilausta eikä veloita maksuja.

Voit tehdä myös **blank local workspace** -työtilan. Myöhemmin tuotannossa käyttäjän identiteetti pitää vahvistaa palvelinpuolella ennen kuin maksulliset oikeudet otetaan käyttöön.

## 3. Nykyiset toimivat ominaisuudet

- Premium landing page, englanninkielinen sovellus, mobiiliin mukautuva navigaatio.
- Spaattinen zoom-siirtymä näkymien välillä, `prefers-reduced-motion`-tuki.
- Dashboard, paikalliset KPI:t ja maksettujen laskujen kuukausikuvaaja.
- Lasku, tarjous, kuitti, hyvityslasku ja manuaalinen palkkalaskelmapohja.
- Asiakaskortit, valittavat vastaanottajat, säädettävät laskurivit.
- Rivikohtaiset alennukset, asiakirjakohtaiset %- tai euromääräiset alennukset, veroprosentit riveittäin, kulut, viitteet ja maksuehdot.
- Asiakirjojen tilat, kopiointi, poisto, haku, automaattinen numerointi.
- A4-PDF selaimessa ilman ulkoista palvelua; automaattinen sivutus ja kansainväliset merkit (rasteroitu teksti).
- Omat yritystiedot, IBAN, BIC ja ladattava yrityslogo (logo pienennetään paikallisesti).
- IndexedDB-autotallennus, tumma/vaalea tila.
- Salattu `.ipbackup`-vienti ja tiedostosta palautus toiseen selaimeen/laitteeseen.
- Chromiumissa tiedoston tallennus järjestelmän `Save file` -valitsimella; muissa selaimissa tavallinen lataus.
- Kameran kuvatuonti ja selaimen natiivin `TextDetector`-OCR:n käyttö, kun selain tarjoaa ominaisuuden; muulloin tekstin liittäminen OS:n Live Text / Lens -ominaisuudesta.
- PWA-manifesti, oman alkuperän offline-sovelluskuoren Service Worker.
- Ei analytiikkapikseleitä, mainosverkkoyhteyksiä tai käyttäjän asiakirjasisältöä käsittelevää backendia.

## 4. Käytännön testaus

1. Valitse **Advanced** demo.
2. Luo uusi lasku, valitse asiakas ja kirjoita vähintään yksi laskurivi.
3. Testaa `discount`, `tax`, `currency` ja `shipping`.
4. Sulje välilehti ja avaa uudelleen. Sama työtila ja lasku pitäisi löytyä.
5. Paina **Download PDF** ja avaa ladattu tiedosto PDF-katselimessa.
6. Testaa **Clients**, **Items & services** ja **Scan & import**.
7. Avaa **Backups**, vie salattu tiedosto, ja palauta se eri työtilaksi.
8. Testaa iPhonella Safarissa ja työpöydällä Edge/Chrome/Firefox.
9. Testaa tumma teema sekä PWA:n offline-toiminta julkaistulta HTTPS-domainilta.

## 5. GitHub Pages -julkaisu

Luo GitHubiin uusi repo **`EggHeadStudio_CompanyTools`**, jonka juureen nämä ZIP-kansion tiedostot tulevat sellaisenaan. Älä siirrä `.github/workflows/deploy.yml`-tiedostoa InvoicePico-kansion sisään, sillä GitHub Actions lukee workflowt REPO-juuresta.

VS Code -terminaalissa hakemistossa `EggHeadStudio_CompanyTools`:

```bash
git init
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/EggHeadStudio_CompanyTools.git
git add .
git commit -m "InvoicePico premium validation build"
git push -u origin main
```

Jos projektilla on jo git-repo ja `origin`, **älä tee** `git init` tai `git remote add origin` uudestaan; riittää tavalliset `git add .`, `git commit -m "..."`, `git push origin main`.

GitHubin repoasetuksissa `Settings → Pages → Build and deployment → Source = GitHub Actions`. Workflow julkaisee `InvoicePico`-kansion ja juureen yhden uudelleenohjaussivun. Odotettu URL, kun repo on nimellä `EggHeadStudio_CompanyTools`:

`https://YOUR_USERNAME.github.io/EggHeadStudio_CompanyTools/InvoicePico/`

Workflow ei koskaan julkaise `integrations/`, `.ipbackup`-tiedostoja, testausskriptejä eikä paikallisia tunnisteita. Se ei sisällä mitään oikeita maksupalvelun avaimia.

## 6. Integraatiot *seuraavassa* vaiheessa

`integrations/cloudflare-worker/` sisältää palvelinpuolisen Stripe Checkout / Portal / webhook / D1 -adapterin ja Firebase ID-tokenin varmennuksen esimerkkitoteutuksen. Se ei käynnisty GitHub Pagesissa, eikä sitä pidä ottaa tuotantoon ilman alla olevassa dokumentissa kuvattua testausta ja oikeaa Firebase-kirjautumista.

- `docs/INTEGRATION_PLAN.md` – käyttöönotto, hintatunnukset, Cloudflare/Firebase/Stripe.
- `docs/RELEASE_GATES.md` – mitä pitää korjata ennen oikeaa kansainvälistä laskutuskäyttöä.
- `docs/TEST_REPORT.md` – tehdyt tarkistukset ja niiden rajaukset.
- `docs/ARCHITECTURE.md` – tietomalli ja turvarajat.

## 7. Mitä tämä versio EI vielä lupaa

- Ei oikeaa rekisteröitymistä, kirjautumisen tietoturvaa tai maksullisten ominaisuuksien serveripuolen varmennusta.
- Ei aktiivisia Stripe-maksuja, Firebase-tiliä, Cloudflare Worker -asennusta tai käyttöönotettua D1-tietokantaa.
- Ei maakohtaisesti auditoitua lasku-/vero-/palkkalain noudattamista; ei Peppol-, Factur-X-, UBL- eikä verkkolaskujen lähetystä.
- Ei automaattista pankkimaksujen seurantaa tai oikeaa palkkaverolaskentaa.
- Ei automaattista iCloud/OneDrive/Google Drive -synkronointia tai ristiriitojen ratkaisua; vain **salattu manuaalinen siirto**.
- OCR:n automaattinen tunnistus riippuu selaimen natiivista tuesta eikä ole yleisesti toimiva iOS:llä.
- PDF on rasteroitu eikä siinä ole valittavaa tekstiä tai koneluettavaa verkkolaskudataa.
- Selaimen tietokantaan tallennettu työtila ei ole lakisääteinen arkistointipalvelu. Käyttäjä vastaa varmuuskopioistaan.

**Tuotteen nykytila:** laaja käytännössä toimiva testiversio; ei vielä valmis rahastettavaksi tai väitettäväksi globaalisti lainmukaiseksi.
