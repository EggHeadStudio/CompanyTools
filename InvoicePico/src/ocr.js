/* Camera-assisted client intake. Text detection via optional browser-native TextDetector.
   No image is uploaded; unsupported devices can paste OCR text from OS Live Text. */
export function parseContactText(text){
 const lines=String(text||'').replace(/\r/g,'').split('\n').map(l=>l.trim()).filter(Boolean);
 const email=(text.match(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/i)||[])[0]||'';
 const phone=(text.match(/(?:\+\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?)?\d{3}[\s.-]?\d{3,5}(?:[\s.-]?\d{2,4})?/)||[])[0]||'';
 const vat=(text.match(/\b(?:VAT|VAT ID|Tax ID|Y-tunnus|Business ID|ALV|UID)\s*[:#-]?\s*([A-Z]{0,2}[\d .-]{6,20})\b/i)||[])[1]||'';
 const excluded=l=>l.includes('@')||/^\s*(phone|tel\.?|mobile|fax|vat|tax id|www\.|https?:\/\/)/i.test(l)||/^\+?[\d\s+().-]{7,}$/.test(l);
 const clean=lines.filter(l=>!excluded(l));
 const addressLines=clean.filter(l=>/\d/.test(l));
 const name=clean.find(l=>!/^\d/.test(l)&&l.length>2)||'';
 const address=addressLines.slice(0,2).join(', ');
 return {name,email,phone,vatId:vat,address,rawText:String(text||'')};
}
export async function recognizeClientImage(file){
 if(!file?.type?.startsWith('image/'))throw new Error('Choose a photo or image.');
 if(file.size>12_000_000)throw new Error('Choose an image smaller than 12 MB.');
 if(typeof window.TextDetector!=='function')throw new Error('Native on-device text recognition is unavailable in this browser. You can paste text using your phone’s Live Text / Copy Text feature instead.');
 const bitmap=await createImageBitmap(file);
 try{const detector=new window.TextDetector();const fragments=await detector.detect(bitmap);const text=fragments.map(x=>x.rawValue||'').join('\n');if(!text.trim())throw new Error('No readable text detected. Try brighter light, a sharper photo or manual entry.');return parseContactText(text)}
 finally{bitmap.close()}
}
