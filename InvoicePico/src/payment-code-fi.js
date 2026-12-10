import {validateFinnishReference,validateRFReference} from './payment-reference.js';

const CODE128_PATTERNS=[
 '212222','222122','222221','121223','121322','131222','122213','122312','132212','221213','221312','231212','112232','122132','122231','113222','123122','123221','223211','221132','221231','213212','223112','312131','311222','321122','321221','312212','322112','322211','212123','212321','232121','111323','131123','131321','112313','132113','132311','211313','231113','231311','112133','112331','132131','113123','113321','133121','313121','211331','231131','213113','213311','213131','311123','311321','331121','312113','312311','332111','314111','221411','431111','111224','111422','121124','121421','141122','141221','112214','112412','122114','122411','142112','142211','241211','221114','413111','241112','134111','111242','121142','121241','114212','124112','124211','411212','421112','421211','212141','214121','412121','111143','111341','131141','114113','114311','411113','411311','113141','114131','311141','411131','211412','211214','211232','2331112'
];

function fail(code,message){return {valid:false,code,message}}
function digits(value){return /^\d+$/u.test(String(value??''))}
function mod97(text){let n=0;for(const digit of text)n=(n*10+Number(digit))%97;return n}
export function validateFinnishIban(value){
 const iban=String(value??'').replace(/\s+/gu,'').toUpperCase();
 if(!/^FI\d{16}$/u.test(iban))return fail('invalid-iban-format','Enter a Finnish IBAN with 16 digits after FI.');
 if(/^FI0{16}$/u.test(iban))return fail('zero-iban','The Finnish IBAN cannot be zero.');
 const numeric=iban.slice(4)+'1518'+iban.slice(2,4);
 if(mod97(numeric)!==1)return fail('invalid-iban-checksum','The Finnish IBAN check digits are invalid.');
 return {valid:true,code:'valid',canonical:iban,numericPart:iban.slice(2)};
}
function amountCents(value){
 const raw=String(value??'');if(!/^(?:0|[1-9]\d*)(?:\.\d{1,2})?$/u.test(raw))return null;
 const [whole,fraction='']=raw.split('.');return BigInt(whole)*100n+BigInt(fraction.padEnd(2,'0'));
}
function dueDatePart(value){
 if(value==null||value==='')return '000000';
 const raw=String(value);if(!/^\d{4}-\d{2}-\d{2}$/u.test(raw))return null;
 const [year,month,day]=raw.split('-').map(Number),date=new Date(Date.UTC(year,month-1,day));
 if(date.getUTCFullYear()!==year||date.getUTCMonth()!==month-1||date.getUTCDate()!==day)return null;
 return `${String(year%100).padStart(2,'0')}${String(month).padStart(2,'0')}${String(day).padStart(2,'0')}`;
}
export function validateFinnishPaymentCodeInputs(input={}){
 if(input.paymentProfile!=='FI')return fail('incompatible-profile','Finnish bank barcodes require the Finnish payment profile.');
 const account=validateFinnishIban(input.iban);if(!account.valid)return account;
 if(input.currency!=='EUR')return fail('unsupported-currency','Finnish bank barcodes require EUR.');
 const cents=amountCents(input.amount);if(cents===null)return fail('invalid-amount','The invoice total must be a non-negative amount with at most two decimal places.');
 if(cents>99999999n)return fail('amount-out-of-range','The invoice total exceeds the supported barcode amount.');
 const date=dueDatePart(input.dueDate);if(date===null)return fail('invalid-due-date','Enter a valid due date.');
 const reference=input.paymentReference||{},scheme=reference.scheme||'none',value=String(reference.value??'').replace(/\s+/gu,'');
 if(scheme==='fiDomestic'){
  const checked=validateFinnishReference(value);if(!checked.valid)return fail('invalid-reference','A valid Finnish domestic reference is required.');
  return {valid:true,version:4,iban:account.canonical,numericIban:account.numericPart,amountCents:cents,reference:checked.canonical,dueDate:date};
 }
 if(scheme==='iso11649'){
  const checked=validateRFReference(value);if(!checked.valid)return fail('invalid-reference','A valid ISO 11649 RF reference is required.');
  const numericBody=checked.canonical.slice(2);if(!digits(numericBody))return fail('rf-not-numeric','This RF reference contains letters and cannot be represented in a Finnish bank barcode. The original RF reference remains available.');
  if(numericBody.length>23)return fail('reference-out-of-range','The RF reference does not fit the Finnish bank barcode.');
  if(numericBody.length>1&&numericBody[2]==='0')return fail('rf-leading-zero-ambiguous','This RF reference has an ambiguous leading zero and cannot be safely represented in the barcode.');
  return {valid:true,version:5,iban:account.canonical,numericIban:account.numericPart,amountCents:cents,reference:checked.canonical,dueDate:date};
 }
 return fail('unsupported-reference-scheme','Choose a valid Finnish domestic or numeric ISO 11649 RF reference.');
}
export function encodeFinnishVirtualBarcode(input={}){
 const checked=validateFinnishPaymentCodeInputs(input);if(!checked.valid)throw Object.assign(new RangeError(checked.message),{code:checked.code});
 const euros=String(checked.amountCents/100n).padStart(6,'0'),cents=String(checked.amountCents%100n).padStart(2,'0');
 let referenceField;
 if(checked.version===4)referenceField=checked.reference.padStart(20,'0');
 else {const rfDigits=checked.reference.slice(2);referenceField=`${rfDigits.slice(0,2)}${rfDigits.slice(2).padStart(21,'0')}`;}
 const payload=`${checked.version}${checked.numericIban}${euros}${cents}${checked.version===4?'000':''}${referenceField}${checked.dueDate}`;
 if(!/^\d{54}$/u.test(payload))throw Object.assign(new Error('The Finnish bank barcode payload is not exactly 54 digits.'),{code:'invalid-payload-length'});
 return {version:checked.version,payload,decoded:decodeFinnishVirtualBarcode(payload)};
}
export function decodeFinnishVirtualBarcode(payload){
 const value=String(payload??'');if(!/^\d{54}$/u.test(value))throw Object.assign(new TypeError('Virtual bank barcode must contain exactly 54 digits.'),{code:'invalid-payload'});
 const version=Number(value[0]);if(version!==4&&version!==5)throw Object.assign(new RangeError('Unsupported Finnish bank barcode version.'),{code:'unsupported-version'});
 const numericIban=value.slice(1,17),amountCents=BigInt(value.slice(17,25));let referenceField,dueDate;
 if(version===4){if(value.slice(25,28)!=='000')throw Object.assign(new RangeError('Version 4 reserved field must be 000.'),{code:'invalid-reserved-field'});referenceField=value.slice(28,48);dueDate=value.slice(48,54)}
 else {referenceField=value.slice(25,48);dueDate=value.slice(48,54)}
 const reference=version===4?referenceField.replace(/^0+/u,''):`RF${referenceField.slice(0,2)}${referenceField.slice(2).replace(/^0+/u,'')}`;
 return {valid:true,version,ibanNumericPart:numericIban,amountCents,reference,dueDate,digits:value};
}
export function validateFinnishPaymentCodeConsistency(input){
 try{const encoded=encodeFinnishVirtualBarcode(input),decoded=decodeFinnishVirtualBarcode(encoded.payload);return {valid:decoded.version===encoded.version&&decoded.ibanNumericPart===String(input.iban).replace(/\s+/gu,'').slice(2)&&decoded.amountCents===amountCents(input.amount)&&decoded.reference===String(input.paymentReference.value).replace(/\s+/gu,'').toUpperCase()&&decoded.dueDate===dueDatePart(input.dueDate),encoded,decoded}}catch(error){return {valid:false,code:error.code||'invalid-input',message:error.message}}
}
export function encodeFinnishCode128C(payload){
 const value=String(payload??'');if(!/^\d{54}$/u.test(value))throw Object.assign(new TypeError('Code 128 Set C requires the 54-digit virtual barcode payload.'),{code:'invalid-payload'});
 const data=[];for(let i=0;i<value.length;i+=2)data.push(Number(value.slice(i,i+2)));
 const codewords=[105,...data];let sum=105;for(let i=0;i<data.length;i++)sum+=data[i]*(i+1);const checkDigit=sum%103;codewords.push(checkDigit,106);
 const patterns=codewords.map(code=>CODE128_PATTERNS[code]);if(patterns.some(pattern=>!pattern))throw new Error('Invalid Code 128 symbol value.');
 const runs=[];let x=0,bar=true;for(const pattern of patterns){for(const char of pattern){const width=Number(char);if(bar)runs.push({x,width});x+=width;bar=!bar}}
 return {codewords,checkDigit,patterns,runs,moduleCount:x};
}
export function paymentCodeInputForDocument(doc,org,paymentProfile,amount){return {iban:org?.iban,amount,currency:doc?.currency,dueDate:doc?.dueDate,paymentReference:doc?.paymentReference,paymentProfile}}
