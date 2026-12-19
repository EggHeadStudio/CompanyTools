# InvoicePico working terminology — English and Finnish

The separate [D.1.3.2 Estonian/Swedish extension](D_1_3_2_ET_SV_TERMINOLOGY_GLOSSARY.md) adds working terminology and independent specialist limitations without replacing any EN/FI decision below.

D.1.3.1 · 18 December 2026. **AI-assisted contextual engineering review**, not independent native-speaker, accounting, tax, legal or bank certification. `REVIEWED` below means the working linguistic choice matches the existing product. The complete per-entry specialist flags take precedence over a short glossary label.

## Financial documents and parties

| English | Finnish | Context / decision | Status |
|---|---|---|---|
| Invoice | Lasku | Document type, not a payment | REVIEWED |
| Draft invoice | Laskuluonnos | Editable draft | REVIEWED |
| Issued invoice | Vahvistettu lasku | App finalisation/frozen snapshot; does not prove delivery | REQUIRES_SPECIALIST_REVIEW |
| Quote; quotation | Tarjous | **Quote** is the concise UI term; never *lainaus* or *luottotieto* | REVIEWED |
| Receipt | Kuitti | Manually entered payment information; not payment processing | REVIEWED |
| Credit note | Hyvityslasku | Corrects an invoice; does not transfer money | REVIEWED |
| Payment reminder | Maksumuistutus | Current fee-free local reminder | REQUIRES_SPECIALIST_REVIEW |
| Recurring invoice | Toistuva lasku | Generated as a draft, not automatically delivered | REVIEWED |
| Recurring invoice template | Toistuvan laskun pohja / toistuva laskupohja | Reusable schedule and content | REVIEWED |
| Document number | Asiakirjan numero | Document identity, not a payment reference | REVIEWED |
| Original invoice number | Alkuperäisen laskun numero | Stable source key `Original invoice reference`; value is the source invoice's number | REVIEWED |
| Customer | Asiakas | Canonical EN term for the `clients` collection; do not rename stored fields | REVIEWED |
| Customer number | Asiakasnumero | No new customer-number feature is introduced | OWNER_DECISION_REQUIRED |
| Seller | Myyjä | Invoice seller/company details | REVIEWED |
| Employer | Työnantaja | Payroll template party; not an invoice seller | REVIEWED |
| Employee | Työntekijä | Payroll recipient; not an invoiced customer | REVIEWED |
| Pay period | Palkkakausi | Payroll date range with an en dash; no change to stored dates | REVIEWED |
| Issuer | Asiakirjan antaja | Role, not necessarily sender; jurisdictional meaning needs review | REQUIRES_SPECIALIST_REVIEW |
| Customer reference / purchase order | Asiakasviite / ostotilaus | Buyer-supplied reference, separate from bank payment reference | REVIEWED |
| Invoice line / line item | Laskurivi | May describe a product or a service | REVIEWED |
| Catalog item | Nimike | Product/service in the saved catalog | REVIEWED |
| Pay item | Palkkaerä | Manual payroll row; never *maksutavara* | REVIEWED |
| Payroll statement | Palkkalaskelma | Existing manual template, not statutory payroll calculation | REQUIRES_SPECIALIST_REVIEW |
| Notes | Huomautukset | Free text; separate from additional information | REVIEWED |
| Additional information | Lisätiedot | Separate document field | REVIEWED |

## Financial status and ledger

| English | Finnish | Context / decision | Status |
|---|---|---|---|
| Draft | Luonnos | Manually selectable lifecycle | REVIEWED |
| Sent | Lähetetty | Manually selectable lifecycle; owner-specified caption retained | REVIEWED |
| Cancelled | Peruutettu | Manually selectable where current guards allow | REVIEWED |
| Paid | Maksettu | Automatically calculated from required recorded financial transactions; green badge | REVIEWED |
| Unpaid | Maksamaton | Payment state | REVIEWED |
| Partially paid | Osittain maksettu | Incoming recorded payment covers only part | REVIEWED |
| Overdue | Myöhässä | Automatically calculated effective caption; never manually assigned | REVIEWED |
| Overdue invoices | Erääntyneet laskut | Plural filter/receivables heading; not a different automatic status | REVIEWED |
| Settled by credit | Hyvitetty | Balance covered by allocated credit; **not Paid** | REVIEWED |
| Fully credited | Kokonaan hyvitetty | Explanatory phrase only; no new state | REQUIRES_SPECIALIST_REVIEW |
| Settled by payment and credit | Maksettu ja hyvitetty | Mixed settlement; not cash-only Paid | REVIEWED |
| Partially credited | Osittain hyvitetty | Partial allocated credit | REVIEWED |
| Partially covered | Osittain katettu | Partial combined coverage | REVIEWED |
| Outstanding balance | Avoin saldo | Remaining receivable, not invoice face value | REVIEWED |
| Outstanding receivables | Avoimet myyntisaamiset | Current financial summary | REVIEWED |
| Record payment | Kirjaa maksu | Local user entry; no bank confirmation | REVIEWED |
| Received amount | Vastaanotettu summa | Amount of the recorded incoming payment | REVIEWED |
| Payment reversal | Maksukirjauksen kumoaminen | Corrects the local ledger; does not refund bank funds | REQUIRES_SPECIALIST_REVIEW |
| Credit allocation | Hyvityksen kohdistus | Separate from cash payments | REQUIRES_SPECIALIST_REVIEW |
| Reverse credit application | Kumoa hyvityksen kohdistus | Reverse an allocation record, not the credit-note document | REVIEWED |
| Payment history | Maksuhistoria | Recorded entries and reversals retained | REVIEWED |
| Recorded payments overview | Kirjattujen maksujen yhteenveto | Chart uses effective payments by payment date, including partial payments; **not accounting turnover** | REVIEWED |

## Payment details

| English | Finnish | Context / decision | Status |
|---|---|---|---|
| IBAN | IBAN / IBAN-tilinumero | Keep standard identifier; local checksum does not verify ownership | REVIEWED |
| BIC | BIC | Keep identifier | REVIEWED |
| Bank account | Pankkitili | Destination account, not a signed-in app account | REVIEWED |
| Bank transaction reference | Pankkitapahtuman viite | Optional statement/transaction identifier | REVIEWED |
| Invoice payment reference | Maksuviite | Reference carried with the invoice payment | REVIEWED |
| Reference-number scheme | Viitetyyppi | Chosen validation/representation scheme | REVIEWED |
| Finnish domestic reference | Suomalainen viite (FI) | Never infer domestic country from interface language | REQUIRES_SPECIALIST_REVIEW |
| Estonian domestic reference | Virolainen viite (EE) | Distinct from Finnish reference | REQUIRES_SPECIALIST_REVIEW |
| ISO RF reference | RF-viite (ISO 11649) | Keep RF prefix and standard number | REQUIRES_SPECIALIST_REVIEW |
| Reference body | Viitteen perusosa | Input before generated check digits | REVIEWED |
| Swedish Bankgirot OCR | Ruotsalainen Bankgirot OCR -viite | Bank-agreement reference checks; distinct from camera OCR | REQUIRES_SPECIALIST_REVIEW |
| OCR 1 soft control | Salliva tarkistenumeron tarkistus | Invalid check digit remains explicitly invalid | REQUIRES_SPECIALIST_REVIEW |
| OCR 2 hard control | Pakollinen tarkistenumeron tarkistus | Required check-digit validation | REQUIRES_SPECIALIST_REVIEW |
| OCR 3 variable length digit | Vaihtuva pituus, pituustarkiste | Length-check digit, not *muuttuva pituusnumero* | REQUIRES_SPECIALIST_REVIEW |
| Finnish bank barcode | Suomalainen pankkiviivakoodi | Existing v4/v5 encoder unchanged | REQUIRES_SPECIALIST_REVIEW |
| Virtual bank barcode | Virtuaaliviivakoodi | Numeric representation, not a generic virtual payment | REQUIRES_SPECIALIST_REVIEW |
| EPC / SEPA payment QR | EPC SEPA -maksun QR-koodi | Payment data, not verified execution | REQUIRES_SPECIALIST_REVIEW |
| Unstructured SEPA message | Vapaamuotoinen SEPA-viesti | Not a structured RF reference | REVIEWED |

The Finnish Tax Administration's [invoicing guidance](https://www.vero.fi/syventavat-vero-ohjeet/ohje-hakusivu/48090/laskutusvaatimukset-arvonlisaverotuksessa3) supports invoice/credit-note and original-invoice terminology. Finance Finland's [bank barcode guide](https://www.finanssiala.fi/wp-content/uploads/2021/03/Pankkiviivakoodi-opas.pdf) and [consumer financial guide](https://www.finanssiala.fi/wp-content/uploads/2019/08/fa_opasomantaloudenhoitoonelamanmuutoskohdissa_2026-2.pdf) support *pankkiviivakoodi* and *virtuaaliviivakoodi*. These references inform terminology, **not InvoicePico compliance or bank certification**.

## Invoicing amounts and dates

| English | Finnish | Context / decision | Status |
|---|---|---|---|
| Net amount | Veroton summa | Financial base before applicable tax | REVIEWED |
| Taxable amount | Veron peruste | Use only for the actual taxable base | REQUIRES_SPECIALIST_REVIEW |
| VAT | ALV / arvonlisävero | Keep VAT where it is a technical identifier | REVIEWED |
| VAT rate | ALV-kanta | Percentage; do not derive it from language | REVIEWED |
| Discount | Alennus | Existing row/document discounts unchanged | REVIEWED |
| Subtotal | Välisumma | Existing calculated intermediate amount | REVIEWED |
| Total | Yhteensä / loppusumma | Context determines label vs prose | REVIEWED |
| Amount due | Maksettava | Existing document total; distinguish live outstanding balance | REVIEWED |
| Payment terms | Maksuehdot | Broader than payment period | REVIEWED |
| Payment term in days | Maksuaika päivinä | Numeric offset from invoice date | REVIEWED |
| Issue date / Issued (date heading) | Päiväys / Päivätty | Date label; never globally replace with *Vahvistettu* | REVIEWED |
| Due date | Eräpäivä | Actual payment due date | REVIEWED |
| Payment date | Maksupäivä | Recorded receipt date; chart basis | REVIEWED |
| Currency | Valuutta | Independent document/workspace preference | REVIEWED |
| Quantity | Määrä | Existing numeric precision unchanged | REVIEWED |
| Unit price | Yksikköhinta | Existing calculation unchanged | REVIEWED |
| Unit | Yksikkö | User-entered units remain user data | REVIEWED |

## Storage, accounts and privacy

| English | Finnish | Context / decision | Status |
|---|---|---|---|
| Workspace | Työtila | Local business data container | REVIEWED |
| Local storage | Paikallinen tallennus | App data uses IndexedDB; do not imply all data uses the localStorage API | REVIEWED |
| Persistent storage | Pysyvä tallennustila | Browser persistence request, not password protection or a backup | REVIEWED |
| Encrypted backup | Salattu varmuuskopio | Exported .ipbackup file; live database is not password-encrypted by this feature | REVIEWED |
| Verify backup | Tarkista varmuuskopio | Implemented authentication/format/relationship checks only | REVIEWED |
| Restore backup | Palauta varmuuskopio | Reviewed new workspace; no silent overwrite | REVIEWED |
| Unsaved changes | Tallentamattomia muutoksia | Do not imply data has been committed | REVIEWED |
| Saved locally | Tallennettu paikallisesti | Browser-confirmed save; not external backup | REVIEWED |
| Storage conflict | Tallennusristiriita / ristiriitaisia muutoksia | Preserve local changes and conflict guards | REVIEWED |
| Subscription | Tilaus | Future production concept; inactive | OWNER_DECISION_REQUIRED |
| Subscription tier / demo tier | Tilaustaso / demotaso | Simple/Perus, Advanced/Laaja, Entrepreneur/Yrittäjä; current capability tables unchanged | REVIEWED |
| Account | Käyttäjätili | Future production account; local demo profile is not one | OWNER_DECISION_REQUIRED |
| Sign in / sign out | Kirjaudu sisään / kirjaudu ulos | Current entry/switching UI does not activate cloud identity | REVIEWED |
| Data controller | Rekisterinpitäjä | Determines purposes and means | REQUIRES_SPECIALIST_REVIEW |
| Data processor | Henkilötietojen käsittelijä | Processes on the controller's behalf; not a CPU/prosessor | REQUIRES_SPECIALIST_REVIEW |
| Withdrawal / cancellation | Peruuttaminen / irtisanominen | Consumer withdrawal right vs ending a subscription; never cash *nosto* | REQUIRES_SPECIALIST_REVIEW |
| Local demo acknowledgement | Paikallinen tutustumismerkintä | Not contract acceptance, consent or a purchase | REQUIRES_SPECIALIST_REVIEW |
| Camera OCR | Tekstintunnistus | Distinct from Bankgirot OCR payment references | REVIEWED |
| Live Text | Liveteksti | Apple's named device feature, when available | REVIEWED |

The [Finnish Data Protection Ombudsman](https://www.tietosuoja.fi/organisaatiot/henkilotietojen-kasittelijat/) distinguishes controller/processor roles. KKV distinguishes [withdrawal rights](https://www.kkv.fi/kuluttaja-asiat/verkkokauppa/peruuttamisoikeus-verkkokaupassa/) and [subscription/contract disclosures](https://www.kkv.fi/kuluttaja-asiat/tietoa-ja-ohjeita-yrityksille/verkkokauppiaille/kuluttajalle-annettavat-tiedot-ja-niiden-esittaminen-verkkokaupoissa/). Apple's [Finnish instructions](https://support.apple.com/fi-fi/guide/iphone/iph37fdd714b/27/ios/27) use *Liveteksti*. No legal contract body is replaced by these terminology decisions.

## Non-equivalences to preserve in every later locale

- Sent ≠ Paid; cash Paid ≠ credit-settled; local payment entry ≠ bank-confirmed settlement.
- Issuing/finalisation ≠ sending; downloading a PDF ≠ issuing.
- Invoice number ≠ invoice payment reference ≠ bank transaction reference.
- Interface Language ≠ Document Language ≠ date/currency locale ≠ currency ≠ jurisdiction.
- Country layout ≠ regulatory certification; manually entered authority evidence remains unverified.
- Encrypted backup ≠ password protection of live IndexedDB ≠ cloud synchronisation.
- Payroll statement template ≠ statutory payroll engine; demo level ≠ production subscription.

Unresolved external decisions: [legal wording register](D_1_3_1_LEGAL_WORDING_REGISTER.md). This glossary adds no product features.
