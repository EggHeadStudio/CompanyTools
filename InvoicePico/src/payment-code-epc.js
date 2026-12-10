/* EPC069-12 v3.1 SCT payment QR payload validation and local QR symbol generation. */
import qrcodegen from './qrcodegen-nayuki.js';
import {validateRFReference} from './payment-reference.js';

export const EPC_QR_MAX_BYTES=331;
export const EPC_QR_MAX_VERSION=13;
export const EPC_QR_MAX_AMOUNT_CENTS=99999999999n;
export const EPC_QR_IBAN_LENGTHS=Object.freeze({AL:28,AD:24,AT:20,BE:16,BG:22,HR:21,CY:28,CZ:24,DK:18,EE:20,FI:18,FR:27,DE:22,GI:23,GR:27,HU:28,IS:26,IE:22,IT:27,LI:21,LT:20,LU:20,LV:21,MT:31,MC:27,MD:24,ME:22,NL:18,MK:19,NO:15,PL:28,PT:25,RO:24,SM:27,SK:24,SI:19,ES:24,SE:24,CH:21,GB:22,VA:22,RS:22,TR:26});
// EPC409-09 (2025-12, v8.0) SEPA scheme geography; a valid IBAN alone does not prove PSP adherence.
export const EPC_QR_SEPA_COUNTRIES=Object.freeze(['AD','AL','AT','BE','BG','CH','CY','CZ','DE','DK','EE','ES','FI','FR','GB','GI','GR','HR','HU','IE','IS','IT','LI','LT','LU','LV','MC','MD','ME','MK','MT','NL','NO','PL','PT','RO','SE','SI','SK','SM','VA']);
export const EPC_QR_NON_EEA_COUNTRIES=Object.freeze(['AD','AL','CH','GB','GI','MD','MC','ME','MK','SM','VA']);
const encoder=new TextEncoder();
const fail=(code,message)=>({valid:false,code,message});
const mod97=value=>{let remainder=0;for(const digit of value)remainder=(remainder*10+Number(digit))%97;return remainder};

export function validateEpcIban(value){
 const iban=String(value??'').replace(/\s+/gu,'').toUpperCase();
 if(!/^[A-Z]{2}\d{2}[A-Z0-9]+$/u.test(iban))return fail('invalid-iban-format','Enter a complete IBAN using letters and digits only.');
 const country=iban.slice(0,2),expected=EPC_QR_IBAN_LENGTHS[country];
 if(!expected)return fail('unsupported-iban-country','This IBAN country is not supported for EPC SEPA QR payments.');
 if(!EPC_QR_SEPA_COUNTRIES.includes(country))return fail('ineligible-destination','The IBAN country is outside the supported SEPA Credit Transfer area.');
 if(iban.length!==expected)return fail('invalid-iban-length',`The ${country} IBAN must contain ${expected} characters.`);
 const rearranged=iban.slice(4)+iban.slice(0,4),numeric=[...rearranged].map(c=>/[A-Z]/u.test(c)?String(c.charCodeAt(0)-55):c).join('');
 if(mod97(numeric)!==1)return fail('invalid-iban-checksum','The IBAN checksum is invalid.');
 return {valid:true,code:'valid',canonical:iban,country,nonEea:EPC_QR_NON_EEA_COUNTRIES.includes(country)};
}
function amountToCents(value){const raw=String(value??'');if(!/^(?:0|[1-9]\d*)(?:\.\d{1,2})?$/u.test(raw))return null;const [whole,fraction='']=raw.split('.');return BigInt(whole)*100n+BigInt(fraction.padEnd(2,'0'))}
function formatAmount(cents){return `EUR${cents/100n}.${String(cents%100n).padStart(2,'0')}`}
function cleanField(value,max,label,{required=false,pattern=null}={}){const text=String(value??'');if(/[\r\n\u0000-\u001f\u007f]/u.test(text))return fail('invalid-character',`${label} cannot contain line breaks or control characters.`);if(!text.trim()&&required)return fail(`missing-${label.toLowerCase().replace(/\s+/gu,'-')}`,`${label} is required.`);if([...text].length>max)return fail(`${label.toLowerCase().replace(/\s+/gu,'-')}-too-long`,`${label} cannot exceed ${max} characters.`);if(pattern&&!pattern.test(text))return fail(`invalid-${label.toLowerCase().replace(/\s+/gu,'-')}`,`${label} has an invalid format.`);return {valid:true,value:text}}

export function validateEpcPaymentData(input={}){
 const beneficiary=cleanField(input.beneficiary,70,'Beneficiary',{required:true});if(!beneficiary.valid)return beneficiary;
 const iban=validateEpcIban(input.iban);if(!iban.valid)return iban;
 const bicRaw=String(input.bic??'').replace(/\s+/gu,'').toUpperCase(),bic=cleanField(bicRaw,11,'BIC',{pattern:/^(?:[A-Z]{4}[A-Z]{2}[A-Z0-9]{2}|[A-Z]{4}[A-Z]{2}[A-Z0-9]{5})$/u});if(bicRaw&&!bic.valid)return bic;
 if(iban.nonEea&&!bicRaw)return fail('bic-required','A BIC is required for this non-EEA SEPA payment destination.');
 if(input.currency!=='EUR')return fail('unsupported-currency','EPC SEPA QR payments require an EUR invoice.');
 const cents=amountToCents(input.amount);if(cents===null)return fail('invalid-amount','The invoice total must have no more than two decimal places.');
 if(cents<1n||cents>EPC_QR_MAX_AMOUNT_CENTS)return fail(cents===0n?'zero-amount':'amount-out-of-range','The EPC QR amount must be from EUR 0.01 to EUR 999,999,999.99.');
 const purpose=cleanField(input.purpose,4,'Purpose code',{pattern:/^(?:[A-Z0-9]{1,4})?$/u});if(!purpose.valid)return purpose;
 const rfRaw=String(input.rfReference??'').trim();let rf='';if(rfRaw){const checked=validateRFReference(rfRaw);if(!checked.valid)return fail('invalid-rf-reference','The structured remittance must be a valid ISO 11649 RF reference.');rf=checked.canonical;if([...rf].length>35)return fail('rf-reference-too-long','The RF reference cannot exceed 35 characters.')}
 const message=cleanField(input.unstructuredMessage,140,'SEPA payment message');if(!message.valid)return message;const messageValue=message.value.trim()?message.value:'';
 let remittanceMode=input.remittanceMode??(rf?'rf':messageValue?'unstructured':'none');if(!['rf','unstructured','none'].includes(remittanceMode))return fail('invalid-remittance-mode','Choose an available SEPA remittance option.');if(rf&&remittanceMode==='none')remittanceMode='rf';
 if(rf&&messageValue)return fail('conflicting-remittance','Choose either the RF reference or an unstructured SEPA payment message, not both.');
 if(remittanceMode==='unstructured'&&!messageValue)return fail('message-required','Enter the unstructured SEPA payment message you selected.');
 if(messageValue&&remittanceMode!=='unstructured')return fail('message-mode-mismatch','Select unstructured remittance before using the SEPA payment message.');
 if(rf&&remittanceMode==='unstructured')return fail('conflicting-remittance','Choose either the RF reference or an unstructured SEPA payment message, not both.');
 if(remittanceMode==='rf'&&!rf)return fail('rf-mode-mismatch','Select a valid ISO 11649 RF reference for structured remittance.');
 const info=cleanField(input.beneficiaryInfo,70,'Beneficiary information');if(!info.valid)return info;
 if(input.paymentReferenceScheme==='seOcr')return fail('bankgirot-incompatible','Swedish Bankgirot OCR is separate from EPC SEPA QR payment instructions.');
 if(['fiDomestic','eeDomestic'].includes(input.paymentReferenceScheme)&&(!messageValue||remittanceMode!=='unstructured'))return fail('domestic-reference-not-encoded','Domestic references are not RF references. Add an explicit SEPA payment message or use a valid RF reference.');
 const fields=['BCD','002','1','SCT',bicRaw,beneficiary.value,iban.canonical,formatAmount(cents),purpose.value,rf,messageValue,info.value];
 let last=fields.length-1;while(last>=0&&fields[last]==='')last--;
 const payload=fields.slice(0,last+1).join('\n'),bytes=encoder.encode(payload);
 if(bytes.length>EPC_QR_MAX_BYTES)return fail('payload-too-long',`The EPC payment data exceeds the ${EPC_QR_MAX_BYTES}-byte limit.`);
 return {valid:true,code:'valid',payload,bytes,byteLength:bytes.length,fields,amountCents:cents,iban:iban.canonical,bic:bicRaw,beneficiary:beneficiary.value,rfReference:rf,unstructuredMessage:messageValue,remittanceMode:rf?'rf':remittanceMode,warningKey:rf?'':messageValue?'An unstructured SEPA message is not a structured reference. The recipient may need to match it manually.':'No reference or payment message will be included. Payment matching may need manual review.',beneficiaryInfo:info.value,requiresBic:iban.nonEea};
}

export function buildEpcPaymentPayload(input){const result=validateEpcPaymentData(input);if(!result.valid)throw Object.assign(new RangeError(result.message),{code:result.code});return result}
export function parseEpcPaymentPayload(value){
 const payload=String(value??''),bytes=encoder.encode(payload),fields=payload.split('\n');
 if(bytes.length>EPC_QR_MAX_BYTES)return fail('payload-too-long',`The EPC payment data exceeds the ${EPC_QR_MAX_BYTES}-byte limit.`);
 if(fields.length<8||fields.length>12||fields[0]!=='BCD'||fields[1]!=='002'||!['1','2','3','4','5','6','7','8'].includes(fields[2])||fields[3]!=='SCT')return fail('invalid-payload-header','The payment data is not a supported EPC SCT payload.');
 if(fields.some(field=>/[\r\u0000-\u001f\u007f]/u.test(field)))return fail('invalid-character','The EPC payload contains an invalid control character.');
 return {valid:true,fields,payload,byteLength:bytes.length,version:fields[1],characterSet:fields[2],bic:fields[4]||'',beneficiary:fields[5]||'',iban:fields[6]||'',amount:fields[7]||'',purpose:fields[8]||'',rfReference:fields[9]||'',unstructuredMessage:fields[10]||'',beneficiaryInfo:fields[11]||''};
}

export function encodeEpcQr(payload){
 const bytes=typeof payload==='string'?encoder.encode(payload):payload;
 if(!(bytes instanceof Uint8Array)||bytes.length>EPC_QR_MAX_BYTES)throw Object.assign(new RangeError(`EPC QR data must be ${EPC_QR_MAX_BYTES} bytes or fewer.`),{code:'payload-too-long'});
 const segment=qrcodegen.QrSegment.makeBytes([...bytes]);
 const qr=qrcodegen.QrCode.encodeSegments([segment],qrcodegen.QrCode.Ecc.MEDIUM,1,EPC_QR_MAX_VERSION,-1,false);
 return {version:qr.version,size:qr.size,errorCorrection:'M',errorCorrectionOrdinal:qr.errorCorrectionLevel.ordinal,quietZone:4,modules:Array.from({length:qr.size},(_,y)=>Array.from({length:qr.size},(_,x)=>qr.getModule(x,y)))};
}
export function renderEpcQrSvg(symbol,{moduleSize=4,ariaLabel='EPC SEPA payment QR code'}={}){const {size,modules,quietZone}=symbol,dimension=size+quietZone*2,rects=[];for(let y=0;y<size;y++)for(let x=0;x<size;x++)if(modules[y][x])rects.push(`<rect x="${x+quietZone}" y="${y+quietZone}" width="1" height="1"/>`);const label=String(ariaLabel).replace(/[&<>"']/gu,char=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${dimension} ${dimension}" width="${dimension*moduleSize}" height="${dimension*moduleSize}" role="img" shape-rendering="crispEdges" aria-label="${label}"><rect width="100%" height="100%" fill="#fff"/><g fill="#000">${rects.join('')}</g></svg>`}
