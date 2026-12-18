const key='There is no outstanding balance to record a payment.';
const values={
 en:'There is no outstanding balance to record a payment.',
 fi:'Laskulla ei ole avointa saldoa maksun kirjaamista varten.',
 et:'Arvel pole makse registreerimiseks tasumata summat.',
 sv:'Det finns inget utestående belopp att registrera en betalning mot.',
 nb:'Det er ikke noe utestående beløp å registrere en betaling mot.',
 da:'Der er intet udestående beløb at registrere en betaling imod.',
 de:'Es gibt keinen offenen Betrag, für den eine Zahlung erfasst werden kann.',
 es:'No hay saldo pendiente para registrar un pago.',
 tr:'Ödeme kaydedilecek bir kalan bakiye yok.',
 fr:'Aucun solde restant ne permet d’enregistrer un paiement.',
 it:'Non è presente un saldo residuo per cui registrare un pagamento.',
 nl:'Er is geen openstaand bedrag waarvoor een betaling kan worden geregistreerd.',
 pl:'Nie ma pozostałej kwoty, dla której można zarejestrować płatność.',
 'pt-PT':'Não existe saldo em dívida para registar um pagamento.',
 'pt-BR':'Não há saldo pendente para registrar um pagamento.',
 uk:'Немає непогашеного залишку, для якого можна зареєструвати платіж.',
 cs:'Není zde žádný neuhrazený zůstatek, ke kterému lze zaznamenat platbu.',
 sk:'Nie je tu žiadny neuhradený zostatok, ku ktorému možno zaznamenať platbu.',
 hu:'Nincs fennmaradó tartozás, amelyhez befizetést lehetne rögzíteni.',
 ro:'Nu există un sold restant pentru care să se înregistreze o plată.',
 el:'Δεν υπάρχει ανεξόφλητο υπόλοιπο για καταχώριση πληρωμής.',
 lt:'Nėra neapmokėto likučio, kuriam būtų galima užregistruoti mokėjimą.',
 lv:'Nav nesamaksāta atlikuma, kuram reģistrēt maksājumu.'
};
export const PAYMENT_UX_TRANSLATIONS=Object.fromEntries(Object.entries(values).map(([locale,value])=>[locale,{[key]:value}]));
// Correct the existing swapped currency-help entries in this affected dialog.
PAYMENT_UX_TRANSLATIONS.lt['Use the invoice currency']='Naudokite sąskaitos valiutą';
PAYMENT_UX_TRANSLATIONS.lv['Use the invoice currency']='Izmantojiet rēķina valūtu';
