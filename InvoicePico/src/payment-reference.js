/* Locally calculated payment-reference formats. Check rules are sourced from:
   Finance Finland domestic reference guide, Nov 2009, current max noted by FA:
   https://www.finanssiala.fi/wp-content/uploads/2021/03/Forming_a_Finnish_reference_number.pdf
   Estonian Banking Association 7-3-1 reference standard:
   https://pangaliit.ee/arveldused/viitenumber
   ISO 11649 RF structure, Finance Finland, valid from 18 Nov 2024:
   https://www.finanssiala.fi/wp-content/uploads/2024/04/structure-of-the-rf-creditor-reference-iso-11649.pdf
*/

const whitespace=/\s+/gu;
const domesticSchemes=new Set(['fiDomestic','eeDomestic','seOcr']);

export function normalizePaymentReference(scheme,value){
 const text=String(value??'');
 if(domesticSchemes.has(scheme))return text.replace(whitespace,'');
 if(scheme==='iso11649')return text.replace(whitespace,'').replace(/[a-z]/gu,character=>character.toUpperCase());
 return text;
}

export function formatFinnishReference(value){return groupFromRight(normalizePaymentReference('fiDomestic',value),5)}
export function formatEstonianReference(value){return groupFromRight(normalizePaymentReference('eeDomestic',value),4)}
export function formatRFReference(value){const s=normalizePaymentReference('iso11649',value);return (s.match(/.{1,4}/gu)||[]).join(' ')}
export function formatPaymentReference(scheme,value){return scheme==='fiDomestic'?formatFinnishReference(value):scheme==='eeDomestic'?formatEstonianReference(value):scheme==='iso11649'?formatRFReference(value):String(value??'')}

function groupFromRight(value,size){return String(value??'').replace(/\s+/gu,'').replace(new RegExp(`\\B(?=(\\d{${size}})+(?!\\d))`,'g'),' ')}
function invalid(code,canonical=''){return {valid:false,code,canonical}}
function valid(canonical,formatted){return {valid:true,code:'valid',canonical,formatted}}
function stripPresentation(value){return String(value??'').replace(whitespace,'')}

function domesticCheckDigit(base){let sum=0,weight=7;for(let i=base.length-1;i>=0;i--){sum+=(base.charCodeAt(i)-48)*weight;weight=weight===7?3:weight===3?1:7}return String((10-(sum%10))%10)}

// Bankgirot OCR uses Modulus 10 (Luhn), alternating weights 2 and 1 from
// the right. Products above 9 are reduced by summing their decimal digits.
export function bankgirotMod10Digit(body){if(!/^\d+$/u.test(String(body)))throw Object.assign(new TypeError('Reference base must contain digits only.'),{code:'invalid-character'});let sum=0,weight=2;for(let i=String(body).length-1;i>=0;i--){const product=(body.charCodeAt(i)-48)*weight;sum+=product>9?product-9:product;weight=weight===2?1:2}return String((10-sum%10)%10)}
function ocrLengths(agreement={}){return [...new Set((Array.isArray(agreement.fixedLengths)?agreement.fixedLengths:String(agreement.fixedLengths||'').split(/[\s,;]+/u)).map(Number).filter(n=>Number.isInteger(n)&&n>=2&&n<=25))].slice(0,2)}
export function validateSwedishOcr(value,agreement={}){const canonical=stripPresentation(value);if(!canonical)return invalid('empty');if(!/^\d+$/u.test(canonical))return invalid('invalid-character',canonical);if(canonical.length<2||canonical.length>25)return invalid('invalid-length',canonical);const mode=agreement.mode||'';if(!['ocr1','ocr2','ocr3','ocr4'].includes(mode))return invalid('agreement-required',canonical);if(mode==='ocr4'){const lengths=ocrLengths(agreement);if(!lengths.length)return invalid('fixed-length-required',canonical);if(!lengths.includes(canonical.length))return invalid('invalid-length',canonical)}if(mode==='ocr3'){if(canonical.length<3)return invalid('invalid-length',canonical);const expectedLength=String(canonical.length%10);if(canonical.at(-2)!==expectedLength)return invalid('invalid-length-digit',canonical)}if(canonical.at(-1)!==bankgirotMod10Digit(canonical.slice(0,-1)))return invalid('invalid-check-digit',canonical);return valid(canonical,canonical)}
export function generateSwedishOcr(baseValue,agreement={}){const base=stripPresentation(baseValue),mode=agreement.mode||'';if(!/^\d+$/u.test(base))throw Object.assign(new TypeError('Reference base must contain digits only.'),{code:'invalid-character'});if(!['ocr1','ocr2','ocr3','ocr4'].includes(mode))throw Object.assign(new RangeError('Bankgirot OCR agreement mode is required.'),{code:'agreement-required'});let body;if(mode==='ocr3'){body=base+String((base.length+2)%10)}else if(mode==='ocr4'){const lengths=ocrLengths(agreement);if(!lengths.length)throw Object.assign(new RangeError('Configure one or two permitted fixed lengths.'),{code:'fixed-length-required'});const length=lengths.find(n=>n-1>=base.length);if(!length)throw Object.assign(new RangeError('Reference base cannot fit a configured fixed length.'),{code:'invalid-length'});body=base.padStart(length-1,'0')}else body=base;if(body.length+1<2||body.length+1>25)throw Object.assign(new RangeError('Swedish OCR references must contain 2 to 25 digits.'),{code:'invalid-length'});return body+bankgirotMod10Digit(body)}

function generateDomestic(baseValue,country){
 const base=stripPresentation(baseValue),min=country==='FI'?3:1;
 if(!/^\d+$/u.test(base))throw Object.assign(new TypeError('Reference base must contain digits only.'),{code:'invalid-character'});
 if(base.length<min||base.length>19)throw Object.assign(new RangeError(`Reference base must contain ${min} to 19 digits.`),{code:'invalid-length'});
 if(country==='FI'&&base[0]==='0')throw Object.assign(new RangeError('Finnish references are shown without leading zeros.'),{code:'leading-zero'});
 return base+domesticCheckDigit(base);
}

export function generateFinnishReference(base){return generateDomestic(base,'FI')}
export function generateEstonianReference(base){return generateDomestic(base,'EE')}

function validateDomestic(value,country){
 const canonical=stripPresentation(value),min=country==='FI'?4:2;
 if(!canonical)return invalid('empty');
 if(!/^\d+$/u.test(canonical))return invalid('invalid-character',canonical);
 if(canonical.length<min||canonical.length>20)return invalid('invalid-length',canonical);
 if(country==='FI'&&canonical[0]==='0')return invalid('leading-zero',canonical);
 const expected=domesticCheckDigit(canonical.slice(0,-1));
 if(canonical.at(-1)!==expected)return invalid('invalid-check-digit',canonical);
 return valid(canonical,country==='FI'?formatFinnishReference(canonical):formatEstonianReference(canonical));
}

export function validateFinnishReference(value){return validateDomestic(value,'FI')}
export function validateEstonianReference(value){return validateDomestic(value,'EE')}

function mod97NumericText(text){let remainder=0;for(const digit of text)remainder=(remainder*10+(digit.charCodeAt(0)-48))%97;return remainder}
function expandRFCharacters(text){let digits='';for(const character of text){if(character>='0'&&character<='9')digits+=character;else if(character>='A'&&character<='Z')digits+=String(character.charCodeAt(0)-55);else return null}return digits}

export function generateRFReference(bodyValue){
 const rawBody=stripPresentation(bodyValue);
 if(!/^[A-Za-z0-9]+$/u.test(rawBody))throw Object.assign(new TypeError('RF reference body must contain letters A to Z and digits only.'),{code:'invalid-character'});
 const body=rawBody.replace(/[a-z]/gu,character=>character.toUpperCase());
 if(body.length<1||body.length>21)throw Object.assign(new RangeError('RF reference body must contain 1 to 21 characters.'),{code:'invalid-length'});
 const expanded=expandRFCharacters(`${body}RF00`),check=String(98-mod97NumericText(expanded)).padStart(2,'0');
 return `RF${check}${body}`;
}

export function validateRFReference(value){
 const raw=stripPresentation(value);
 if(!raw)return invalid('empty');
 if(!/^[Rr][Ff]\d{2}[A-Za-z0-9]{1,21}$/u.test(raw))return invalid('invalid-format',raw);
 const canonical=normalizePaymentReference('iso11649',raw);
 const expanded=expandRFCharacters(`${canonical.slice(4)}${canonical.slice(0,4)}`);
 if(expanded===null)return invalid('invalid-format',canonical);
 if(mod97NumericText(expanded)!==1)return invalid('invalid-check-digit',canonical);
 return valid(canonical,formatRFReference(canonical));
}

export function validatePaymentReference(scheme,value,options={}){
 if(scheme==='fiDomestic')return validateFinnishReference(value);
 if(scheme==='eeDomestic')return validateEstonianReference(value);
 if(scheme==='iso11649')return validateRFReference(value);
 if(scheme==='seOcr')return validateSwedishOcr(value,options.agreement||options);
 if(scheme==='unstructured')return String(value??'').trim()?{valid:true,code:'unstructured',canonical:String(value)}:invalid('empty');
 return {valid:true,code:'none',canonical:String(value??'')};
}

export function generatePaymentReference(scheme,base,options={}){
 if(scheme==='fiDomestic')return generateFinnishReference(base);
 if(scheme==='eeDomestic')return generateEstonianReference(base);
 if(scheme==='iso11649')return generateRFReference(base);
 if(scheme==='seOcr')return generateSwedishOcr(base,options.agreement||options);
 throw Object.assign(new RangeError('This payment-reference scheme cannot generate references.'),{code:'unsupported-scheme'});
}

