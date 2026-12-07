/* Local contact OCR. Tesseract.js and all model/core assets are same-origin. */
export const OCR_LANGUAGES = Object.freeze({
  en: { code: 'eng', name: 'English' }, fi: { code: 'fin', name: 'Finnish' },
  et: { code: 'est', name: 'Estonian' }, sv: { code: 'swe', name: 'Swedish' },
  de: { code: 'deu', name: 'German' }, fr: { code: 'fra', name: 'French' },
  es: { code: 'spa', name: 'Spanish' }, tr: { code: 'tur', name: 'Turkish' },
});

export function parseContactText(text, party = 'buyer') {
  const rawText = String(text || '').replace(/\r/g, '');
  const lines = rawText.split('\n').map(line => line.trim()).filter(Boolean);
  const heading = value => /^(?:from|seller|supplier|bill\s*to|billed\s*to|buyer|customer)\s*:?$/i.test(value);
  let selected = lines;
  const from = lines.findIndex(line => /^(?:from|seller|supplier)\s*:?$/i.test(line));
  const billTo = lines.findIndex(line => /^(?:bill\s*to|billed\s*to|buyer|customer)\s*:?$/i.test(line));
  const hasPartyBlocks = from >= 0 && billTo >= 0 && from !== billTo;
  if (hasPartyBlocks) {
    const start = party === 'seller' ? from : billTo;
    const stop = party === 'seller' ? billTo : lines.findIndex((line, index) => index > billTo && heading(line));
    selected = lines.slice(start + 1, stop < 0 ? undefined : stop);
  }
  const selectedText = selected.join('\n');
  const email = (selectedText.match(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/i) || [])[0] || '';
  const phoneSource = selected.filter(line => !/vat|tax\s*id|registration|business\s*id|y-tunnus|postal|zip/i.test(line)).join('\n');
  const phone = (phoneSource.match(/(?:\+\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?)?\d{3}[\s.-]\d{3,5}(?:[\s.-]?\d{2,4})?/) || [])[0] || '';
  const vatId = (selectedText.match(/\b(?:VAT(?:\s*ID)?|Tax\s*ID|ALV|UID)\s*[:#-]?\s*([A-Z]{0,2}[\d .-]{6,20})\b/i) || [])[1]?.trim() || '';
  const registrationNumber = (selectedText.match(/\b(?:Y-tunnus|Business\s*ID|Company\s*(?:No|Number)|Registration\s*(?:No|Number)?)\s*[:#-]?\s*([A-Z]{0,2}[\d .-]{5,20})\b/i) || [])[1]?.trim() || '';
  const contactPerson = (selectedText.match(/\b(?:Contact|Attn|For the attention of)\s*[:#-]?\s*([A-ZÀ-ž][\p{L} .'-]{2,50})/iu) || [])[1]?.trim() || '';
  const countries = ['Finland','Estonia','Sweden','Norway','Denmark','Germany','France','Spain','Turkey','United Kingdom','Ireland','Netherlands','Poland','Italy','Portugal','Lithuania','Latvia','United States','Canada','Australia'];
  const country = countries.find(value => new RegExp(`\\b${value.replace(/\s+/g,'\\s+')}\\b`,'i').test(selectedText)) || '';
  const excluded = line => heading(line) || line.includes('@') || /^\s*(phone|tel\.?|mobile|fax|vat|tax id|registration|business id|y-tunnus|www\.|https?:\/\/)/i.test(line) || /^\+?[\d\s+().-]{7,}$/.test(line);
  const clean = selected.filter(line => !excluded(line));
  const name = clean.find(line => !/^\d/.test(line) && line.length > 2) || '';
  const addressLines = clean.filter(line => /\d/.test(line) && line !== name);
  const address = addressLines.slice(0, 2).join(', ');
  const postalCity = selected.find(line => /\b\d{4,6}\b/.test(line) && /[A-Za-zÀ-ž]/.test(line) && line !== address);
  const postalMatch = postalCity?.match(/\b\d{4,6}\b/);
  const city = postalCity && postalMatch ? postalCity.slice(postalCity.lastIndexOf(postalMatch[0]) + postalMatch[0].length).trim() : '';
  return { name, email, phone, vatId, registrationNumber, contactPerson, address, postalCode: postalMatch?.[0] || '', city, country, rawText, partyBlocksDetected: hasPartyBlocks, selectedParty: party };
}

function safeLanguage(language) {
  const value = OCR_LANGUAGES[language] ? language : 'en';
  return OCR_LANGUAGES[value].code;
}
function withTimeout(promise, message) {
  let timer;
  return Promise.race([promise,new Promise((_,reject)=>{timer=setTimeout(()=>reject(new Error(message)),90_000)})]).finally(()=>clearTimeout(timer));
}

async function prepareImage(file, crop = {}) {
  const bitmap = await createImageBitmap(file);
  try {
    const left = Math.max(0, Math.min(.4, Number(crop.left) || 0)), top = Math.max(0, Math.min(.4, Number(crop.top) || 0));
    const right = Math.max(0, Math.min(.4, Number(crop.right) || 0)), bottom = Math.max(0, Math.min(.4, Number(crop.bottom) || 0));
    const sourceWidth = Math.max(1, Math.round(bitmap.width * (1 - left - right))), sourceHeight = Math.max(1, Math.round(bitmap.height * (1 - top - bottom)));
    const sourceX = Math.round(bitmap.width * left), sourceY = Math.round(bitmap.height * top);
    const scale = Math.min(1, 2400 / Math.max(sourceWidth, sourceHeight));
    const canvas = document.createElement('canvas');
    canvas.width = Math.max(1, Math.round(sourceWidth * scale));
    canvas.height = Math.max(1, Math.round(sourceHeight * scale));
    const context = canvas.getContext('2d', { alpha: false });
    if (!context) throw new Error('Image processing is unavailable in this browser.');
    context.fillStyle = '#fff'; context.fillRect(0, 0, canvas.width, canvas.height);
    context.drawImage(bitmap, sourceX, sourceY, sourceWidth, sourceHeight, 0, 0, canvas.width, canvas.height);
    return canvas;
  } finally { bitmap.close?.(); }
}

export async function recognizeClientImage(file, { language = 'en', onProgress = () => {}, rotation = 0, crop = {} } = {}) {
  if (!file || !['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) throw new Error('Choose a JPG, PNG or WebP image.');
  if (file.size > 12_000_000) throw new Error('Choose an image smaller than 12 MB.');
  let worker;
  try {
    onProgress({ status: 'loading', progress: 0 });
    const tesseract = await import('../assets/tesseract/tesseract.esm.min.js');
    const createWorker = tesseract.createWorker || tesseract.default?.createWorker;
    if (!createWorker) throw new Error('The local OCR engine could not initialize in this browser. You can enter the details manually.');
    const root = new URL('./assets/tesseract/', document.baseURI);
    const workerUrl = new URL('worker.min.js', root).href;
    const langUrl = new URL('lang/', root).href;
    const coreUrl = new URL('core/', root).href;
    worker = await withTimeout(createWorker(safeLanguage(language), 1, {
      workerPath: workerUrl, langPath: langUrl, corePath: coreUrl,
      gzip: true, cacheMethod: 'write',
      logger: message => onProgress(message),
    }), 'OCR setup took too long. Try again on a stable connection or enter the details manually.');
    const canvas = await prepareImage(file, crop);
    let image = canvas;
    if (rotation % 360) {
      const rotated = document.createElement('canvas');
      const sideways = Math.abs(rotation % 180) === 90;
      rotated.width = sideways ? canvas.height : canvas.width;
      rotated.height = sideways ? canvas.width : canvas.height;
      const ctx = rotated.getContext('2d', { alpha: false });
      ctx.translate(rotated.width / 2, rotated.height / 2);
      ctx.rotate(rotation * Math.PI / 180);
      ctx.drawImage(canvas, -canvas.width / 2, -canvas.height / 2);
      image = rotated;
    }
    const { data } = await withTimeout(worker.recognize(image), 'Text recognition took too long. Try a smaller, clearer image or enter the details manually.');
    if (!data.text?.trim()) throw new Error('No readable text detected. Try brighter light, a sharper photo, or enter details manually.');
    return { ...parseContactText(data.text), recognizedText: data.text, language, confidence: Number.isFinite(data.confidence) ? data.confidence : null };
  } catch (error) {
    if (error?.name === 'AbortError') throw error;
    const message = String(error?.message || '');
    if (/memory|allocation|abort\(\)/i.test(message)) throw new Error('This image exceeded the memory available for OCR. Try a smaller image or enter the details manually.');
    if (/failed to fetch|network|loading chunk|404/i.test(message)) throw new Error('Local OCR files could not be loaded. Reconnect once to load the OCR files, then retry.');
    throw error;
  } finally { await worker?.terminate().catch(() => {}); }
}
