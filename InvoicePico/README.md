# InvoicePico — Company Tools by EggHeadStudio

**Validation build / shell:** 0.9.37 (December 2026); private npm development metadata remains 0.9.0.
**Languages:** 23 interface languages; Finnish setup instructions below.
**Deployment:** static GitHub Pages artifact; no runtime npm installation or active backend. Locally vendored PDF libraries and fonts are included.
**Data:** local IndexedDB, plus password-encrypted portable `.ipbackup` files.
**License:** all rights reserved; see LICENSE.

Current acceptance and external release gates: [C-phase final acceptance](docs/RELEASE_CLOSURE_C_FINAL_ACCEPTANCE.md), [C.4 report](docs/RELEASE_CLOSURE_C_4_REPORT.md) and [D-phase handoff](docs/D_PHASE_READINESS_HANDOFF.md). Local engineering acceptance does not authorize commercial launch.

## 1. Käynnistä Windows-koneellasi

Pura ZIP ensin haluamaasi paikkaan, esimerkiksi:

```text
Desktop/
  EggHeadStudio_CompanyTools/
    START_INVOICEPICO_WINDOWS.bat
    .github/workflows/deploy.yml
    CompanyToolsCore/
      src/v1/
    scripts/build-static.mjs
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

**Palvele repositorion juurta myös VS Code Live Serverillä.** Pelkän `InvoicePico/`-kansion palveleminen ei riitä, koska sovellus tuo moduuleja viereisestä `CompanyToolsCore/`-kansiosta. `npm run dev` toimii InvoicePico-kansiosta ja palvelee sen yläkansiota.

Ensimmäisen latauksen jälkeen offline-välimuisti tukee asiakirjoja, taloustapahtumia, PDF-vientiä ja salattuja varmuuskopioita. Valinnaisia OCR-moottorin binaareja ei esiladata: täydellistä offline-OCR:ää ei luvata. PWA-asennus tehdään selaimen valikosta; fyysisten laitteiden asennuskäyttäytyminen vaatii erillisen hyväksynnän.

## 2. Kolme valmista testikäyttäjäprofiilia

Avaa landing-pagelta **Open demos** ja valitse:

| Demo | Suunniteltu hinta | Käytössä |
|---|---:|---|
| **Simple test workspace** | €2.99/kk | laskut, tarjoukset, hyvityslaskut, kuitit, PDF, asiakkaat ja tuoterekisteri |
| **Advanced test workspace** | €4.99/kk | edellisen lisäksi tarjoukset, hyvityslaskut, alennukset |
| **Entrepreneur test workspace** | €9.99/kk | edellisten lisäksi manuaaliset palkkalaskelmapohjat |

Profiilit luodaan omiksi paikallisiksi tietokantatietueikseen, joissa on testiasiakkaita, tuoterivejä ja esimerkkiasiakirjoja. Profiilit voi palauttaa vain poistamalla kyseisen demotyötilan — älä poista selaimen kaikkia tietoja, jos tallennettuja laskuja ei ole varmuuskopioitu.

**Tärkeää:** nämä ovat testiprofiileja, eivät oikeita sähköpostilla ja salasanalla suojattuja käyttäjätilejä. Niiden käyttö ei avaa oikeaa tilausta eikä veloita maksuja.

Voit tehdä myös **blank local workspace** -työtilan. Myöhemmin tuotannossa käyttäjän identiteetti pitää vahvistaa palvelinpuolella ennen kuin maksulliset oikeudet otetaan käyttöön.

## 3. Nykyiset toimivat ominaisuudet

- Premium landing page, 23 käyttöliittymäkieltä ja mobiiliin mukautuva navigaatio.
- Spaattinen zoom-siirtymä näkymien välillä, `prefers-reduced-motion`-tuki.
- Dashboard, paikalliset KPI:t ja maksettujen laskujen kuukausikuvaaja.
- Lasku, tarjous, kuitti, hyvityslasku ja manuaalinen palkkalaskelmapohja.
- Asiakaskortit, valittavat vastaanottajat, säädettävät laskurivit.
- Rivikohtaiset alennukset, asiakirjakohtaiset %- tai euromääräiset alennukset, veroprosentit riveittäin, kulut, viitteet ja maksuehdot.
- Asiakirjojen tilat, kopiointi, poisto, haku, automaattinen numerointi.
- A4-PDF selaimessa ilman ulkoista palvelua; automaattinen sivutus sekä valittava ja haettava Unicode-teksti paikallisilla fonteilla.
- Omat yritystiedot, IBAN, BIC ja ladattava yrityslogo (logo pienennetään paikallisesti).
- IndexedDB-autotallennus, tumma/vaalea tila.
- Salattu `.ipbackup`-vienti ja tiedostosta palautus toiseen selaimeen/laitteeseen.
- Chromiumissa tiedoston tallennus järjestelmän `Save file` -valitsimella; muissa selaimissa tavallinen lataus.
- Kameran kuvatuonti ja paikallinen, saman verkko-osoitteen Tesseract-OCR sekä tulosten tarkistus ennen käyttöä. Moottorin binaarit eivät kuulu offline-esilataukseen; tekstiä voi myös liittää käsin.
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

## 5. GitHub Pages publication (user managed)

The existing repository is `EggHeadStudio/CompanyTools`. Do not reinitialize it or replace its remote. The user reviews changes and controls commits, pushes and publication.

From the repository root, an optional local artifact check is:

```powershell
node scripts/build-static.mjs publish
```

The destination must be new or empty; the assembler does not delete an existing artifact. The workflow at `.github/workflows/deploy.yml` calls this same assembler. Pages uses GitHub Actions and serves `/CompanyTools/InvoicePico/` beside `/CompanyTools/CompanyToolsCore/src/v1/`.

The existing development URL is `https://eggheadstudio.github.io/CompanyTools/InvoicePico/`. Local artifact acceptance does not mean that live site was tested. The tested artifact excludes documentation, tests, the developer harness, backup fixtures and integration scaffolds. Production hosting/authentication/payments remain separate D-phase work.

D.1 adds an explicit inactive commercial state and a demo-only publication preflight:

```powershell
node scripts/check-commercial-readiness.mjs --demo --artifact publish
# Expected: demo safety PASS (exit 0), commercial release still BLOCKED
node scripts/check-commercial-readiness.mjs --commercial
# Expected: BLOCKED (exit 2), pending owner/external decisions listed
```

The assembler and GitHub Pages workflow enforce the demo check. It scans artifact boundaries/credential patterns and compares published bytes with source; it is not legal approval, a complete secret/history audit or server authorization. See [owner decisions](docs/D_OWNER_DECISIONS_REQUIRED.md), [commercial register](docs/D_COMMERCIAL_DECISION_REGISTER.md) and [D.2 handoff](docs/D_2_STAGING_IMPLEMENTATION_HANDOFF.md). No production activation is implemented.

Executed D.1 engineering results and limitations: [D.1 completion report](docs/RELEASE_CLOSURE_D_1_REPORT.md).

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
- OCR käyttää paikallista Tesseract-moottoria; tunnistustarkkuus ja kamera-/worker-toiminta on vielä hyväksyttävä oikeilla iOS-/Android-laitteilla. Täydellistä offline-OCR:ää ei luvata.
- PDF-teksti on valittavaa ja haettavaa, mutta PDF/A-, PDF/UA- tai rakenteisen verkkolaskun vaatimustenmukaisuutta ei väitetä.
- Selaimen tietokantaan tallennettu työtila ei ole lakisääteinen arkistointipalvelu. Käyttäjä vastaa varmuuskopioistaan.

**Tuotteen nykytila:** laaja käytännössä toimiva testiversio; ei vielä valmis rahastettavaksi tai väitettäväksi globaalisti lainmukaiseksi.
