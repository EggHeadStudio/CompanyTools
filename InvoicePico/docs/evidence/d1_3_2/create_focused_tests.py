"""Extend the established browser tests with separately authored ET/SV expectations."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];T=ROOT/'tests'
ui=(T/'browser_d1_3_1_linguistic_ui.py').read_text(encoding='utf-8').replace('d1_3_1_browser_support','d1_3_2_browser_support').replace("['en','fi']","['et','sv']").replace('EN/FI','ET/SV')
a=ui.index('   for route,selector,words in [');b=ui.index('    go(page,route,selector)',a)
ui=ui[:a]+'''   for route,selector,pair in [
    ('/','.landing h1',[['Andmed salvestatakse vaikimisi seadmesse','Taganemisõigus ja tellimuse lõpetamine'],['Data lagras lokalt som standard','Ångerrätt och uppsägning']]),
    ('/signin','main h1',[['Tere tulemast InvoicePicosse.'],['Välkommen till InvoicePico.']]),
    ('/app/dashboard','main h1',[['Registreeritud maksete ülevaade','Kliendid'],['Översikt över registrerade betalningar','Kunder']]),
    ('/app/documents','main h1',[['Dokumendid'],['Dokument']]),
    ('/app/clients','main h1',[['Kliendid'],['Kunder']]),
    ('/app/settings','#settings-form',[['Dokumentide vaikekeel'],['Standardspråk för dokument']]),
    ('/app/backups','main h1',[['Ekspordi krüptitud varukoopia'],['Exportera en krypterad säkerhetskopia']]),
    ('/app/billing','main h1',[['Demotase'],['demopaket']]),
    ('/app/help','main h1',[[],[]]),('/app/scan','main h1',[[],[]]),('/app/more','main h1',[[],[]]),
    ('/app/doc/invoice-issued','.editor-form',[['Maksete jälgimine'],['Betalningsuppföljning']])]:
    words=pair[0 if locale=='et' else 1]
'''+ui[b:]
a=ui.index('     expected_cards=');b=ui.index('    if route==',a)
ui=ui[:a]+'''     expected_cards=['Lihtne · testtööruum','Täiustatud · testtööruum','Ettevõtja · testtööruum'] if locale=='et' else ['Enkel · testarbetsyta','Avancerad · testarbetsyta','Företagare · testarbetsyta']
     assert page.locator('.demo-cards .demo-card strong').all_inner_texts()==expected_cards,(locale,'contextual demo captions')
'''+ui[b:]
a=ui.index("   for action,form,expected in [");b=ui.index('    reveal_control',a)
ui=ui[:a]+'''   for action,form,expected in [('open-payment','invoice-payment','Laekunud summa' if locale=='et' else 'Mottaget belopp'),('create-credit-note','create-credit-note','Krediteeritav kogus' if locale=='et' else 'Antal att kreditera'),('reverse-payment','payment-reversal','Tühista maksekirje' if locale=='et' else 'Återför betalningspost')]:
'''+ui[b:]
ui=ui.replace("linguistic-ui.json","et-sv-linguistic-ui.json");(T/'browser_d1_3_2_linguistic_ui.py').write_text(ui,encoding='utf-8')

s=(T/'browser_d1_3_1_language_switch.py').read_text(encoding='utf-8').replace('d1_3_1_browser_support','d1_3_2_browser_support').replace('OUT,READ,lang,go,install,geometry','OUT,READ,lang,go,install,geometry,SWITCHES').replace("['en','fi','sv','fi','en','fi']",'SWITCHES').replace("lang(page,'fi')","lang(page,'et')").replace('Maksusumman on oltava suurempi kuin nolla.','Maksesumma peab olema suurem kui null.').replace("lang(page,'en');assert 'Payment amount must be greater than zero.'", "lang(page,'sv');assert 'Betalningsbeloppet måste vara större än noll.'")
s=s.replace("[('en','Confirm restore'),('fi','Vahvista palautus'),('sv',None),('fi','Vahvista palautus')]","[('en','Confirm restore'),('et','Kinnita taastamine'),('sv','Bekräfta återställning'),('et','Kinnita taastamine'),('en','Confirm restore'),('et','Kinnita taastamine'),('sv','Bekräfta återställning'),('fi','Vahvista palautus'),('sv','Bekräfta återställning')]")
s=s.replace("[('en','Recorded payments · last seven months · USD'),('fi','Kirjatut maksut · viimeiset seitsemän kuukautta · USD'),('sv',None),('fi','Kirjatut maksut · viimeiset seitsemän kuukautta · USD')]","[('et','Registreeritud maksed · viimased seitse kuud · USD'),('sv','Registrerade betalningar · de senaste sju månaderna · USD')]")
s=s.replace("[('en',en),('fi',fi),('sv',None),('fi',fi)]","[('en',en),('fi',fi),('et','Algse arve number' if document=='credit' else 'Pakkumisest'),('sv','Ursprungsfakturans nummer' if document=='credit' else 'Från offert')]")
s=s.replace("[('en','Entrepreneur'),('fi','Yrittäjä')]","[('et','Ettevõtja'),('sv','Företagare')]")
s=s.replace('switch-restore-review-fi-','switch-restore-review-et-sv-').replace('d131-review.ipbackup','d132-review.ipbackup').replace("'draftSwitches':6","'draftSwitches':len(SWITCHES)").replace("'switchesPerDialog':6","'switchesPerDialog':len(SWITCHES)").replace("'restoreReviewSwitches':4","'restoreReviewSwitches':9").replace("'nonEurChartSwitches':4","'nonEurChartSwitches':2").replace('language-switch.json','et-sv-language-switch.json')
# Add genuine unsaved recurring form and verified-file result switching.
anchor='  # Opening the native lifecycle selector'
pos=s.index(anchor)
extra='''  go(page,'/app/recurring','main h1');reveal_control(page.locator('[data-action="edit-recurring-template"]').first).click();recurring=page.locator('[data-form="recurring-template"]');recurring.wait_for();name=reveal_control(recurring.locator('[name="templateName"]'));name.fill('Öö Årsservice — unsubmitted');node=name.element_handle();original=page.evaluate(READ)
  for locale in SWITCHES:
   lang(page,locale);assert node.evaluate('e=>e.isConnected');assert name.input_value()=='Öö Årsservice — unsubmitted';assert page.evaluate(READ)==original;geometry(page)
  reveal_control(page.locator('[data-action="close-modal"]')).click();go(page,'/app/doc/invoice-issued','.editor-form')
'''
s=s[:pos]+extra+s[pos:]
(T/'browser_d1_3_2_language_switch.py').write_text(s,encoding='utf-8')

p=(T/'browser_d1_3_1_document_language.py').read_text(encoding='utf-8').replace('d1_3_1_browser_support','d1_3_2_browser_support').replace('EN/FI','ET/SV').replace("['en','fi']","['et','sv']").replace('d131-','d132-').replace('D131 synthetic','D132 synthetic')
a=p.index('expected=');b=p.index('\nresults=[]',a)
p=p[:a]+"expected={'et':{'invoice':'ARVE','quote':'PAKKUMINE','credit':'KREEDITARVE','receipt':'KVIITUNG','payslip':'PALGALEHT','reminder':'MAKSEMEELDETULETUS'},'sv':{'invoice':'FAKTURA','quote':'OFFERT','credit':'KREDITFAKTURA','receipt':'KVITTO','payslip':'LÖNEBESKED','reminder':'BETALNINGSPÅMINNELSE'}}"+p[b:]
p=p.replace("'EMPLOYER' if row['locale']=='en' else 'TYÖNANTAJA'","'TÖÖANDJA' if row['locale']=='et' else 'ARBETSGIVARE'").replace("'EMPLOYEE' if row['locale']=='en' else 'TYÖNTEKIJÄ'","'TÖÖTAJA' if row['locale']=='et' else 'ANSTÄLLD'").replace("'Pay period' if row['locale']=='en' else 'Palkkakausi'","'Palgaperiood' if row['locale']=='et' else 'Löneperiod'")
p=p.replace("'Original invoice number' if row['locale']=='en' else 'Alkuperäisen laskun numero'","'Algse arve number' if row['locale']=='et' else 'Ursprungsfakturans nummer'").replace("'APPLIED CREDIT' if row['locale']=='en' else 'KOHDISTETTU HYVITYS'","'ARVE KATTEKS ARVESTATUD KREEDIT' if row['locale']=='et' else 'AVRÄKNAT KREDITBELOPP'")
p=p.replace("['PAYMENT DETAILS','Payment reference'] if row['locale']=='en' else ['MAKSUTIEDOT','Maksuviite']","['MAKSEANDMED','Makseviide'] if row['locale']=='et' else ['BETALNINGSUPPGIFTER','Betalningsreferens']")
p=p.replace('document-language.json','et-sv-document-language.json')
(T/'browser_d1_3_2_document_language.py').write_text(p,encoding='utf-8')
