/* Dependency-free, fully on-device A4 PDF exporter. Draws Unicode via Canvas and embeds JPEG pages
   into a valid PDF 1.4 file. Rasterized text is an intentional v0.9 limitation. */
import {calculateDocument,formatMoney,formatDate,KIND,safeFilePart,planHasCapability} from './model.js';
import {t,documentLocale} from './i18n.js';
const W=1240,H=1754, PW=595.28,PH=841.89;
const C={ink:'#222034',muted:'#77758a',border:'#e8e5f1',purple:'#7653ec',light:'#f6f3ff',white:'#ffffff',green:'#26a377'};
function makeCanvas(){const c=document.createElement('canvas');c.width=W;c.height=H;return c}
function text(ctx,s,x,y,size=26,color=C.ink,weight='400',align='left') {ctx.fillStyle=color;ctx.font=`${weight} ${size}px -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif`;ctx.textAlign=align;ctx.fillText(String(s??''),x,y)}
function wrap(ctx,s,maxWidth,size=26,weight='400'){ctx.font=`${weight} ${size}px -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif`;const words=String(s??'').replace(/\r/g,'').split(/\s+/),lines=[];let line='';for(const word of words){if(!word)continue;const candidate=line?`${line} ${word}`:word;if(ctx.measureText(candidate).width>maxWidth&&line){lines.push(line);line=word}else line=candidate;if(ctx.measureText(line).width>maxWidth){while(line.length>1&&ctx.measureText(line).width>maxWidth){const len=Math.max(1,Math.floor(line.length*maxWidth/ctx.measureText(line).width));lines.push(line.slice(0,len));line=line.slice(len)}}}if(line)lines.push(line);return lines.length?lines:['']}
function multi(ctx,s,x,y,width,size=25,lineHeight=36,color=C.ink,weight='400',maxLines=8){const lines=wrap(ctx,s,width,size,weight).slice(0,maxLines);lines.forEach((l,i)=>text(ctx,l,x,y+i*lineHeight,size,color,weight));return y+lines.length*lineHeight}
function rule(ctx,y,x=84,width=1072){ctx.strokeStyle=C.border;ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x+width,y);ctx.stroke()}
function roundRect(ctx,x,y,w,h,r=22,fill=C.light){ctx.fillStyle=fill;ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fill()}
function glyph(ctx,x,y){ctx.save();ctx.translate(x,y);ctx.strokeStyle=C.purple;ctx.lineWidth=6;ctx.lineJoin='round';ctx.beginPath();ctx.moveTo(0,-25);ctx.lineTo(32,-7);ctx.lineTo(0,11);ctx.lineTo(-32,-7);ctx.closePath();ctx.stroke();ctx.beginPath();ctx.moveTo(-30,9);ctx.lineTo(0,28);ctx.lineTo(30,9);ctx.moveTo(-30,24);ctx.lineTo(0,43);ctx.lineTo(30,24);ctx.stroke();ctx.restore()}
function label(doc,key,params={}){return t(key,doc.documentLanguage||'en',params)}
function accentFor(doc,plan){const snapshot=doc.brandingSnapshot||{};return plan!=='simple'&&/^#[\da-f]{6}$/i.test(snapshot.accent||'')?snapshot.accent:C.purple}
function drawBase(ctx,doc,org,pageIndex,totalPages,plan,companyLogo=null,layout='classic'){
 const compact=plan==='entrepreneur'&&layout==='compact';
 const locale=documentLocale(doc.documentLanguage||'en'),date=d=>formatDate(d,locale),money=(v)=>formatMoney(v,doc.currency,locale);
 const accent=accentFor(doc,plan),brand=doc.brandingSnapshot||{},size=plan==='entrepreneur'?({small:48,medium:65,large:82}[brand.logoSize]||65):65,logoRight=plan==='entrepreneur'&&brand.logoPlacement==='right';
 ctx.fillStyle=C.white;ctx.fillRect(0,0,W,H);ctx.fillStyle=accent;ctx.fillRect(0,0,W,plan==='entrepreneur'&&doc.brandingSnapshot?.layout==='modern'?22:13);
 if(companyLogo&&plan!=='simple'){try{const scale=Math.min(size/companyLogo.naturalWidth,size/companyLogo.naturalHeight),w=companyLogo.naturalWidth*scale,h=companyLogo.naturalHeight*scale,x=logoRight?1055+(size-w)/2:83+(size-w)/2;ctx.drawImage(companyLogo,x,77+(size-h)/2,w,h)}catch{glyph(ctx,112,112)}}else if(plan!=='simple')glyph(ctx,logoRight?1096:112,112);const companyX=plan==='simple'||logoRight?84:170,titleRight=logoRight?1000:1155;text(ctx,org.name||'Your company',companyX,110,33,C.ink,'700');
 text(ctx,org.website||org.email||'',companyX,144,20,C.muted);text(ctx,label(doc,KIND[doc.kind]||'Invoice').toUpperCase(),titleRight,111,42,C.ink,'800','right');
 text(ctx,doc.number,titleRight,147,22,C.muted,'500','right');rule(ctx,183);roundRect(ctx,84,compact?204:219,1072,compact?186:208,20,'#f8f7fd');
 text(ctx,label(doc,'FROM'),114,compact?240:261,17,accent,'700');text(ctx,label(doc,'BILL TO'),653,compact?240:261,17,accent,'700');
 const seller=[org.name,[org.address,org.postalCode,org.city].filter(Boolean).join(', '),org.country,org.vatId?`${label(doc,'Tax ID')}: ${org.vatId}`:'',org.email].filter(Boolean);
 const buyer=doc.kind==='payslip'?[doc.employeeName,doc.employeeId?`${label(doc,'Employee ID')}: ${doc.employeeId}`:'',`${label(doc,'Period start')}: ${date(doc.payPeriodStart)} – ${date(doc.payPeriodEnd)}`].filter(Boolean):[doc.client?.name,[doc.client?.address,doc.client?.postalCode,doc.client?.city].filter(Boolean).join(', '),doc.client?.country,doc.client?.vatId?`${label(doc,'Tax ID')}: ${doc.client.vatId}`:'',doc.client?.email].filter(Boolean);
 seller.slice(0,5).forEach((line,i)=>{text(ctx,String(line).slice(0,48),114,(compact?273:298)+i*(compact?23:27),compact?18:20,i===0?C.ink:C.muted,i===0?'700':'400')});
 buyer.slice(0,5).forEach((line,i)=>{text(ctx,String(line).slice(0,48),653,(compact?273:298)+i*(compact?23:27),compact?18:20,i===0?C.ink:C.muted,i===0?'700':'400')});
 const fields=doc.kind==='payslip'?[[label(doc,'Issued'),date(doc.issueDate)],[label(doc,'Period start'),date(doc.payPeriodStart)],[label(doc,'Period end'),date(doc.payPeriodEnd)],[label(doc,'Currency'),doc.currency]]:[[label(doc,'Issued'),date(doc.issueDate)],[label(doc,'Due date'),date(doc.dueDate)],[label(doc,'Reference'),doc.reference||'—'],[label(doc,'Currency'),doc.currency]];
 fields.forEach(([field,value],i)=>{const x=93+i*267;text(ctx,field.toUpperCase(),x,compact?433:486,16,C.muted,'700');text(ctx,String(value).slice(0,25),x,compact?462:522,22,C.ink,'600')});
 rule(ctx,compact?495:554);rule(ctx,1667);text(ctx,label(doc,'Page {page} of {total}',{page:pageIndex+1,total:totalPages}),1155,1700,17,C.muted,'400','right');
 if(plan==='simple')text(ctx,label(doc,'Created with InvoicePico'),86,1700,17,C.muted);else text(ctx,label(doc,'Thank you for your business.'),86,1700,17,C.muted);
}
function drawTableHead(ctx,y,doc,plan,compact=false){const accent=accentFor(doc,plan),height=compact?44:54,baseline=compact?29:35;roundRect(ctx,84,y,1072,height,10,'#f4f1ff');text(ctx,label(doc,'DESCRIPTION'),105,y+baseline,compact?15:17,accent,'700');text(ctx,label(doc,'QTY'),730,y+baseline,compact?15:17,accent,'700','right');text(ctx,label(doc,'UNIT PRICE'),905,y+baseline,compact?15:17,accent,'700','right');text(ctx,label(doc,'TAX'),1011,y+baseline,compact?15:17,accent,'700','right');text(ctx,label(doc,'AMOUNT'),1132,y+baseline,compact?15:17,accent,'700','right');return y+(compact?48:60)}
function drawTotal(ctx,doc,org,totals,y,plan){const accent=accentFor(doc,plan),locale=documentLocale(doc.documentLanguage||'en'),money=v=>formatMoney(v,doc.currency,locale);const rows=doc.kind==='payslip'?[[label(doc,'Gross pay'),totals.gross],[label(doc,'Deductions'),-totals.deductions]]:[[label(doc,'Subtotal'),totals.subtotal],...(totals.lineDiscount?[[label(doc,'Line discounts'),-totals.lineDiscount]]:[]),...(totals.invoiceDiscount?[[label(doc,'Invoice discount'),-totals.invoiceDiscount]]:[]),...totals.taxGroups.filter(t=>t.tax).map(t=>[`${label(doc,'TAX')} (${t.rate}%)`,t.tax]),...(totals.shipping?[[label(doc,'Additional fees'),totals.shipping]]:[])];
 const boxY=y+24;roundRect(ctx,610,boxY,545,Math.max(168,rows.length*46+98),20,'#f8f6ff');
 let cy=boxY+43;rows.forEach(([key,val])=>{text(ctx,key,639,cy,20,C.muted);text(ctx,money(val),1125,cy,21,C.ink,'600','right');cy+=45});rule(ctx,cy-19,639,486);cy+=32;
 const totalKey=doc.kind==='payslip'?'NET PAY':doc.kind==='quote'?'QUOTE TOTAL':doc.kind==='credit'?'TOTAL CREDIT':doc.kind==='receipt'?'TOTAL PAID':'TOTAL DUE';text(ctx,label(doc,totalKey),639,cy,24,C.ink,'700');text(ctx,money(totals.total),1126,cy,33,accent,'800','right');
 const textY=Math.max(boxY+Math.max(168,rows.length*46+98)+48,y+240);
 if(doc.kind!=='payslip'){
   if(doc.terms){text(ctx,label(doc,'PAYMENT TERMS'),92,textY,17,C.purple,'700');multi(ctx,doc.terms,92,textY+33,490,20,30,C.muted,'400',2)}
   if(org.iban||org.bank){text(ctx,label(doc,'PAYMENT DETAILS'),635,textY,17,C.purple,'700');const bank=[org.bank,org.iban?`IBAN: ${org.iban}`:'',org.bic?`BIC: ${org.bic}`:''].filter(Boolean).join(' Â· ');multi(ctx,bank,635,textY+33,490,20,30,C.muted,'400',2)}
   if(doc.notes&&textY+160<1640){text(ctx,label(doc,'NOTES'),92,textY+118,17,C.purple,'700');multi(ctx,doc.notes,92,textY+149,1020,19,28,C.muted,'400',2)}
 }else{ text(ctx,label(doc,'IMPORTANT'),92,textY,18,C.purple,'700');multi(ctx,label(doc,'Manual payroll statement'),92,textY+33,1000,20,30,C.muted,'400',3); }
}
function drawSignature(ctx,doc){const sig=doc.signature;if(doc.kind==='payslip'||!planHasCapability(doc.brandingSnapshot?.plan||'simple','document.signature')||!sig?.enabled||!Array.isArray(sig.strokes)||!sig.strokes.length)return;const chosenScale={small:.72,medium:1,large:1.28}[sig.size]||1,scale=sig.position==='seller'?Math.min(chosenScale,.55):chosenScale,width=190*scale,height=58*scale,x=sig.position==='seller'?110:86,y=sig.position==='seller'?425:sig.position==='below-notes'?1438:1460;text(ctx,label(doc,'Signature'),x,y,15,C.muted,'600');ctx.save();ctx.translate(x,y+8);ctx.scale(width,height);ctx.strokeStyle=C.ink;ctx.lineWidth=.014;ctx.lineCap='round';ctx.lineJoin='round';for(const stroke of sig.strokes){if(stroke.length<2)continue;ctx.beginPath();stroke.forEach((point,index)=>index?ctx.lineTo(point.x,point.y):ctx.moveTo(point.x,point.y));ctx.stroke()}ctx.restore()}
function renderDocumentPages(doc,org,plan,companyLogo=null){const totals=calculateDocument(doc);const layout=plan==='entrepreneur'&&doc.brandingSnapshot?.layout==='compact'?'compact':'classic',compact=layout==='compact',signatureOn=doc.kind!=='payslip'&&doc.signature?.enabled&&planHasCapability(plan,'document.signature');const canvases=[],chunks=[];let current=[],height=0;
 let temp=makeCanvas().getContext('2d');const start=compact?535:615,limitY=compact?1370:1275;
 if(doc.kind==='payslip'){
   const rows=[...(doc.earnings||[]).map(l=>({...l,group:'earnings'})),...(doc.deductions||[]).map(l=>({...l,group:'deductions'}))];
   rows.forEach(row=>{const sz=69;if(height+sz>limitY-start&&current.length){chunks.push(current);current=[];height=0}current.push(row);height+=sz});
 }else{
   (doc.lines||[]).forEach(row=>{const desc=String(row.description||'Item');const lines=wrap(temp,desc,compact?550:540,compact?20:23);const sz=Math.max(compact?52:74,(compact?27:34)+lines.length*(compact?23:28)+((row.discount||0)>0?15:17));if(height+sz>limitY-start&&current.length){chunks.push(current);current=[];height=0}current.push(row);height+=sz});
 }
 chunks.push(current);
 if(chunks.length>0){let lastHeight=chunks.at(-1).reduce((sum,r)=>sum+Math.max(compact?52:74,(compact?27:34)+wrap(temp,String(r.description||'Item'),compact?550:540,compact?20:23).length*(compact?23:28)),0);if(lastHeight>(signatureOn?270:480)||signatureOn&&(totals.taxGroups.length>4||(doc.notes||'').length>180))chunks.push([])}
 const count=chunks.length;
 chunks.forEach((rows,p)=>{
  const canvas=makeCanvas(),ctx=canvas.getContext('2d');drawBase(ctx,doc,org,p,count,plan,companyLogo,layout);let y=compact?523:603;
  if(doc.kind==='payslip'){
    roundRect(ctx,84,y,1072,54,10,'#f4f1ff');text(ctx,label(doc,'PAY COMPONENT'),105,y+35,17,C.purple,'700');text(ctx,label(doc,'AMOUNT'),1132,y+35,17,C.purple,'700','right');y+=62;
    for(const r of rows){text(ctx,String(r.description||'Payment').slice(0,76),107,y+30,23,C.ink,'500');text(ctx,formatMoney(r.group==='deductions'?-r.amount:r.amount,doc.currency,documentLocale(doc.documentLanguage||'en')),1132,y+30,23,C.ink,'600','right');y+=66;rule(ctx,y,104,1040)}
  }else{
    y=drawTableHead(ctx,y,doc,plan,compact);
    for(const row of rows){const t=totals.lines.find(x=>x.id===row.id)||{};const descriptionLines=wrap(ctx,row.description||'Item',compact?550:530,compact?20:23);const h=Math.max(compact?52:74,(compact?27:34)+descriptionLines.length*(compact?23:28)+((row.discount||0)>0?15:17));
      descriptionLines.forEach((line,i)=>text(ctx,line,106,y+(compact?25:31)+i*(compact?23:28),compact?20:23,C.ink,'500'));
      if(row.discount>0)text(ctx,`${row.discount}% ${label(doc,'Line discounts')}`,106,y+descriptionLines.length*(compact?23:28)+22,compact?14:16,C.purple);
      const locale=documentLocale(doc.documentLanguage||'en');text(ctx,new Intl.NumberFormat(locale).format(Number(row.quantity)||0),728,y+(compact?25:30),compact?19:23,C.ink,'400','right');text(ctx,formatMoney(row.price,doc.currency,locale),905,y+(compact?25:30),compact?18:22,C.ink,'400','right');text(ctx,`${new Intl.NumberFormat(locale).format(Number(row.taxRate)||0)}%`,1011,y+(compact?25:30),compact?18:22,C.ink,'400','right');text(ctx,formatMoney(t.total||0,doc.currency,locale),1133,y+(compact?25:30),compact?18:22,C.ink,'600','right');y+=h;rule(ctx,y,100,1042);
    }
  }
  if(p===chunks.length-1){drawTotal(ctx,doc,org,totals,Math.max(y+20,compact?820:905),plan);drawSignature(ctx,doc)}else text(ctx,'Continued on next page',1150,1599,20,C.muted,'400','right');
  canvases.push(canvas);
 });return canvases;
}
function jpgBytes(canvas){const data=canvas.toDataURL('image/jpeg',.91).split(',')[1];const binary=atob(data),bytes=new Uint8Array(binary.length);for(let i=0;i<binary.length;i++)bytes[i]=binary.charCodeAt(i);return bytes}
export function pdfFromCanvases(canvases){
 const enc=new TextEncoder(),parts=[];let pos=0;const offsets=[0];
 const push=value=>{const b=typeof value==='string'?enc.encode(value):value;parts.push(b);pos+=b.length};
 const object=(id,value)=>{offsets[id]=pos;push(`${id} 0 obj\n`);if(Array.isArray(value))value.forEach(push);else push(value);push('\nendobj\n')};
 push('%PDF-1.4\n%\xE2\xE3\xCF\xD3\n');
 object(1,'<< /Type /Catalog /Pages 2 0 R >>');
 const kids=canvases.map((_,i)=>`${3+i*3} 0 R`).join(' ');object(2,`<< /Type /Pages /Count ${canvases.length} /Kids [${kids}] >>`);
 canvases.forEach((canvas,i)=>{
   const pageId=3+i*3,contentId=4+i*3,imgId=5+i*3,jpeg=jpgBytes(canvas);
   object(pageId,`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${PW} ${PH}] /Resources << /XObject << /Im0 ${imgId} 0 R >> >> /Contents ${contentId} 0 R >>`);
   const stream=`q\n${PW} 0 0 ${PH} 0 0 cm\n/Im0 Do\nQ\n`;object(contentId,[`<< /Length ${enc.encode(stream).length} >>\nstream\n`,stream,'endstream']);
   object(imgId,[`<< /Type /XObject /Subtype /Image /Width ${W} /Height ${H} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${jpeg.length} >>\nstream\n`,jpeg,'\nendstream']);
 });
 const xref=pos;push(`xref\n0 ${offsets.length}\n0000000000 65535 f \n`);for(let id=1;id<offsets.length;id++)push(`${String(offsets[id]).padStart(10,'0')} 00000 n \n`);
 push(`trailer\n<< /Size ${offsets.length} /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF`);
 return new Blob(parts,{type:'application/pdf'});
}
export async function generatePdf(doc,org,plan){
 const renderPlan=doc.brandingSnapshot?.plan||plan;let companyLogo=null;
 if(renderPlan!=='simple'&&typeof org.logoData==='string'&&org.logoData.startsWith('data:image/')){
   try{companyLogo=new Image();companyLogo.src=org.logoData;await companyLogo.decode()}catch{companyLogo=null}
 }
 return pdfFromCanvases(renderDocumentPages(doc,org,renderPlan,companyLogo));
}
export function pdfFilename(doc){return `${safeFilePart(doc.number)}-${safeFilePart(doc.client?.name||doc.employeeName||'document')}.pdf`}
