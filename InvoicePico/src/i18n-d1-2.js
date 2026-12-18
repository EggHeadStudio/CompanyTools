/* New D.1.2 section headings only; existing control and document terms are reused. */
const HEADINGS=['Payment settings','Document appearance','Advanced settings'];
const VALUES={
 en:HEADINGS,
 fi:['Maksuasetukset','Asiakirjan ulkoasu','Lisäasetukset'],
 et:['Makseseaded','Dokumendi välimus','Täpsemad seaded'],
 sv:['Betalningsinställningar','Dokumentets utseende','Avancerade inställningar'],
 nb:['Betalingsinnstillinger','Dokumentutseende','Avanserte innstillinger'],
 da:['Betalingsindstillinger','Dokumentets udseende','Avancerede indstillinger'],
 de:['Zahlungseinstellungen','Dokumentgestaltung','Erweiterte Einstellungen'],
 es:['Configuración de pagos','Apariencia del documento','Configuración avanzada'],
 tr:['Ödeme ayarları','Belge görünümü','Gelişmiş ayarlar'],
 fr:['Paramètres de paiement','Présentation du document','Paramètres avancés'],
 it:['Impostazioni di pagamento','Aspetto del documento','Impostazioni avanzate'],
 nl:['Betalingsinstellingen','Documentopmaak','Geavanceerde instellingen'],
 pl:['Ustawienia płatności','Wygląd dokumentu','Ustawienia zaawansowane'],
 'pt-PT':['Definições de pagamento','Aspeto do documento','Definições avançadas'],
 'pt-BR':['Configurações de pagamento','Aparência do documento','Configurações avançadas'],
 uk:['Налаштування платежів','Оформлення документа','Розширені налаштування'],
 cs:['Nastavení plateb','Vzhled dokumentu','Pokročilá nastavení'],
 sk:['Nastavenia platieb','Vzhľad dokumentu','Rozšírené nastavenia'],
 hu:['Fizetési beállítások','Dokumentum megjelenése','Speciális beállítások'],
 ro:['Setări de plată','Aspectul documentului','Setări avansate'],
 el:['Ρυθμίσεις πληρωμών','Εμφάνιση εγγράφου','Σύνθετες ρυθμίσεις'],
 lt:['Mokėjimų nustatymai','Dokumento išvaizda','Išplėstiniai nustatymai'],
 lv:['Maksājumu iestatījumi','Dokumenta izskats','Papildu iestatījumi'],
};
export const D1_2_TRANSLATIONS=Object.fromEntries(Object.entries(VALUES).map(([locale,values])=>[locale,Object.fromEntries(HEADINGS.map((key,i)=>[key,values[i]]))]));
