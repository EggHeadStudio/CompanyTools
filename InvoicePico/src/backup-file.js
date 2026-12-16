export function downloadBlob(data,filename,mime='application/octet-stream'){
 const blob=data instanceof Blob?data:new Blob([data],{type:mime}),url=URL.createObjectURL(blob);
 const a=document.createElement('a');a.href=url;a.download=filename;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);return blob;
}
export async function saveToChosenFile(data,filename){
 if(typeof window.showSaveFilePicker!=='function')return {saved:false,unsupported:true};
 try {const handle=await window.showSaveFilePicker({suggestedName:filename,types:[{description:'InvoicePico encrypted backup',accept:{'application/json':['.ipbackup']}}]});
   const stream=await handle.createWritable();await stream.write(data);await stream.close();return {saved:true,filename:handle.name};
 }catch(e){if(e.name==='AbortError')return {saved:false,cancelled:true};throw e}
}
export function backupFileName(workspace){return `InvoicePico-${new Date().toISOString().slice(0,19).replace(/:/gu,'-')}.ipbackup`}
