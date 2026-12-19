# D.1.3.2 — Estonian and Swedish working terminology

18 December 2026. **AI-assisted contextual engineering review. Independent native-speaker, accounting, legal, tax and bank approval remains pending.** This extends the [reviewed EN/FI glossary](INVOICEPICO_TERMINOLOGY_GLOSSARY.md); it does not replace those decisions. The complete [2,350-entry review](evidence/d1_3_2/translation-review.json) records per-value context, reasons and independent specialist limitations.

`R` below means an implemented linguistic engineering choice. `S` additionally requires qualified review of its business/legal/banking application. Neither label is professional certification. Ordinary terminology also remains subject to native-speaker acceptance.

| English concept | Reviewed Finnish reference | Estonian | Swedish (Sweden) | Actual context / ambiguity | Status / reviewer |
|---|---|---|---|---|---|
| Invoice | Lasku | Arve | Faktura | Document, not payment | R |
| Quote | Tarjous | Pakkumine | Offert | Never a quotation of speech | R |
| Credit note | Hyvityslasku | Kreeditarve | Kreditfaktura | Correcting document; creates no bank refund | R/S accountant |
| Receipt | Kuitti | Kviitung | Kvitto | Current manual record, not payment processing | R/S accountant |
| Payroll statement | Palkkalaskelma | Palgaleht | Lönebesked | Existing manual template, not statutory payroll calculation | R/S payroll specialist |
| Original invoice number | Alkuperäisen laskun numero | Algse arve number | Ursprungsfakturans nummer | Stable key `Original invoice reference`; document number, not bank reference | R/S accountant |
| Customer | Asiakas | Klient | Kund | Preserve stored `client` identifiers | R |
| Seller | Myyjä | Müüja | Säljare | Invoice party; PDF uses contextual FROM/BILL TO labels | R/S accountant |
| Employer | Työnantaja | Tööandja | Arbetsgivare | Payroll party; uppercase PDF labels retained | R/S payroll specialist |
| Employee | Työntekijä | Töötaja | Anställd | Payroll recipient | R/S payroll specialist |
| Pay period | Palkkakausi | Palgaperiood | Löneperiod | Saved date range, not a payment due date | R/S payroll specialist |
| Customer reference / PO | Asiakasviite / ostotilaus | Kliendi viide / ostutellimus | Kundreferens / inköpsorder | Buyer reference, separate from bank reference | R |
| Catalog item | Nimike | Toode või teenus | Artikel | Includes services, not only physical goods | R |
| Quantity | Määrä | Kogus | Antal | Swedish `Rabatt` is discount, never `skiva` | R |
| Unit price | Yksikköhinta | Ühikuhind | Enhetspris / à-pris | Concise PDF price heading uses à-pris | R |
| Draft | Luonnos | Mustand | Utkast | Editable lifecycle state | R |
| Sent | Lähetetty | Saadetud | Skickad | Existing owner-selected manual caption; no delivery guarantee | R/S accountant |
| Cancelled | Peruutettu | Tühistatud | Makulerad | Document lifecycle; dismissing a dialog is Swedish Avbryt | R |
| Paid | Maksettu | Makstud | Betald | Calculated from required financial transactions; never a manual choice | R/S accountant |
| Overdue | Myöhässä | Üle tähtaja | Förfallen | Calculated; no manual assignment | R/S accountant |
| Outstanding balance | Avoin saldo | Tasumata jääk | Utestående belopp | Remaining receivable, not invoice face value | R/S accountant |
| Reverse recorded payment | Kumoa maksukirjaus | Tühista maksekirje | Återför betalningspost | Reverses local ledger entry, not a bank transfer | R/S accountant |
| Applied credit | Kohdistettu hyvitys | Arve katteks arvestatud kreedit | Avräknat kreditbelopp | Credit allocation is not cash income | R/S accountant |
| Recorded payments overview | Kirjattujen maksujen yhteenveto | Registreeritud maksete ülevaade | Översikt över registrerade betalningar | Legacy `Revenue overview` key; chart shows recorded receipts by payment date | R/S accountant |
| Payment reminder | Maksumuistutus | Maksemeeldetuletus | Betalningspåminnelse | Current fee-free principal reminder; no automatic sending or collection service | R/S lawyer/accountant |
| Recurring invoice template | Toistuva laskupohja | Korduva arve mall | Mall för återkommande faktura | Generates drafts for review; does not automatically issue/send | R/S accountant |
| Payment reference | Maksuviite | Makseviide | Betalningsreferens | Generic UI concept; national schemes remain distinct | R/S bank specialist |
| Estonian domestic reference | Virolainen maksuviite | Eesti riigisisene viitenumber | Estnisk inhemsk referens | Existing Estonian 7–3–1 algorithm, not a rule for every reference | R/S Estonian bank specialist |
| Check digit | Tarkiste | Kontrolljärk | Kontrollsiffra; Bankgirot checksiffra | Swedish official OCR terminology differs from generic RF/IBAN terminology | R/S bank specialist |
| Bankgiro number | Bankgironumero | Bankgiro number | Bankgironummer | Destination supplied by bank; no account-ownership verification | R/S Swedish bank specialist |
| Bankgirot OCR agreement | Bankgirotin OCR-sopimus | Bankgiroti OCR-leping | Avtal om Bankgirots OCR-kontroll | Settings mirror an existing agreement; app creates no banking agreement | R/S Swedish bank specialist |
| OCR 1 | Pehmeä tarkistevalvonta | Leebe kontrolljärgu kontroll | Mjuk kontroll av checksiffra | Existing explicit-confirmation exception does not make an invalid checksum valid | R/S Swedish bank specialist |
| OCR 2 | Tiukka tarkistevalvonta | Kontrolljärgu range kontroll | Hård kontroll av checksiffra | Existing check-digit validation unchanged | R/S Swedish bank specialist |
| OCR 3 | Vaihteleva pituus | Muutuva pikkuse kontroll | Hård kontroll med variabel längd | Existing length digit plus checksum; Swedish längdsiffra | R/S Swedish bank specialist |
| OCR 4 | Kiinteä pituus | Fikseeritud pikkuse kontroll | Hård kontroll med fast längd | One/two agreement lengths; no new allowed lengths | R/S Swedish bank specialist |
| Virtual bank barcode | Virtuaaliviivakoodi | Virtuaalne pangavöötkood | Virtuell bankstreckkod | Finnish national bank barcode as digits; not a Swedish barcode | R/S Finnish/Swedish bank specialist |
| EPC/SEPA QR | EPC SEPA -maksun QR-koodi | EPC SEPA makse QR-kood | QR-kod för EPC SEPA-betalning | Separate from national references/barcodes and Bankgirot OCR | R/S payments specialist |
| Signature | Allekirjoitus | Allkiri | Underskrift | Visual mark, no certified digital identity | R/S lawyer |
| Workspace settings | Työtilan asetukset | Tööruumi seaded | Arbetsytans inställningar | One UI-language preference across public/application views | R |
| Local-first storage | Paikallinen tallennus | Andmed salvestatakse vaikimisi seadmesse | Data lagras lokalt som standard | On-device by default; not a managed archive/security guarantee | R/S privacy specialist |
| Encrypted backup | Salattu varmuuskopio | Krüptitud varukoopia | Krypterad säkerhetskopia | Encryption describes exported .ipbackup, not live IndexedDB | R/S security/privacy specialist |
| Passphrase | Salasana | Parool | Lösenfras | Backup credential, not an account login | R/S security specialist |
| Privacy | Tietosuoja | Privaatsus / andmekaitse | Integritet | Data protection vs confidentiality sense; no fake contact identities | R/S privacy lawyer |
| Controller / processor | Rekisterinpitäjä / henkilötietojen käsittelijä | Vastutav töötleja / volitatud töötleja | Personuppgiftsansvarig / personuppgiftsbiträde | GDPR roles; never hardware controller/processor | R/S privacy lawyer |
| Withdrawal / subscription cancellation | Peruuttaminen ja irtisanominen | Taganemisõigus ja tellimuse lõpetamine | Ångerrätt och uppsägning | Not cash withdrawal or reservation cancellation | R/S consumer lawyer |
| Legal information | Oikeudelliset tiedot | Õigusteave | Juridisk information | Navigation, not a compliance claim | R/S lawyer |

## Source references actually consulted

Consulted 18 December 2026 as terminology/context references. No new regulatory, accounting or banking compliance claim follows from these sources; implementation algorithms and eligibility remain unchanged.

- Estonian Tax and Customs Board: [invoice fields](https://www.emta.ee/ariklient/maksud-ja-tasumine/kaibemaks/kaibemaksuarvestus-ja-arved/arvele-margitavad-andmed), [invoice issuance and credit invoices](https://www.emta.ee/ariklient/maksud-ja-tasumine/kaibemaks/kaibemaksuarvestus-ja-arved/arve-valjastamine).
- Estonian Banking Association: [reference-number standard](https://pangaliit.ee/arveldused/viitenumber). Working terms include viitenumber and kontrolljärk.
- Swedish Tax Agency: [invoicing](https://www.skatteverket.se/foretag/moms/saljavarorochtjanster/fakturering.4.58d555751259e4d66168000403.html). Kreditfaktura is used for the existing correcting document.
- Bankgirot: [OCR reference checking](https://www.bankgirot.se/tjanster/inbetalningar/bankgiro-inbetalningar/ocr-referenskontroll/), [Swedish user manual](https://www.bankgirot.se/globalassets/dokument/anvandarmanualer/bankgiroinbetalningar_anvandarmanual_sv.pdf). Mjuk/hård kontroll, checksiffra, längdsiffra and agreement-specific lengths inform descriptions only.
- Estonian Data Protection Inspectorate: [controller and processor](https://www.aki.ee/vastutav-ja-volitatud-tootleja); Swedish IMY: [corresponding GDPR roles](https://www.imy.se/verksamhet/dataskydd/det-har-galler-enligt-gdpr/personuppgiftsansvariga-och-personuppgiftsbitraden/).
- Swedish Consumer Agency: [subscription rules](https://www.konsumentverket.se/marknadsratt-foretag/abonnemang-regler-for-foretag/), distinguishing withdrawal and termination.
- Apple: [Swedish Livetext feature name](https://support.apple.com/sv-se/120004). Estonian retains the proper product name LiveText with natural surrounding language.

## Boundaries

Brand names and examples such as Company Tools and Lumen Works are preserved. User-entered text is never translated. Original English legal contract bodies remain authoritative drafts and unchanged. Swedish choices apply to Sweden; no Finland-Swedish legal equivalence is asserted. Finnish national barcode v4/v5, ISO RF, EPC/SEPA and Bankgirot OCR remain separate mechanisms with their existing country/account/currency restrictions. See the [specialist register](D_1_3_2_SPECIALIST_REVIEW_REGISTER.md) before any commercial-language approval.
