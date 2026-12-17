/* Test-only independent consumer: no InvoicePico/Core imports. Synthetic password via environment. */
import {readFile} from 'node:fs/promises';import {pbkdf2Sync,createDecipheriv} from 'node:crypto';import assert from 'node:assert/strict';
const outer=JSON.parse(await readFile(process.argv[2],'utf8'));
assert.equal(outer.format,'invoicepico.encrypted-backup');assert.equal(outer.version,2);assert.equal(outer.iterations,600000);assert.equal(outer.kdf,'PBKDF2-SHA256');assert.equal(outer.cipher,'AES-256-GCM');
const header={};for(const key of ['format','version','kdf','iterations','cipher','salt','iv','payloadSchema','ciphertextBytes'])header[key]=outer[key];
const data=Buffer.from(outer.data,'base64'),key=pbkdf2Sync(process.env.C4_SYNTHETIC_PASSWORD,Buffer.from(outer.salt,'base64'),600000,32,'sha256'),decipher=createDecipheriv('aes-256-gcm',key,Buffer.from(outer.iv,'base64'));decipher.setAAD(Buffer.from(JSON.stringify(header)));decipher.setAuthTag(data.subarray(-16));
const value=JSON.parse(Buffer.concat([decipher.update(data.subarray(0,-16)),decipher.final()]).toString('utf8'));key.fill(0);assert.equal(value.format,'invoicepico.workspace');assert.equal(value.version,2);
const w=value.workspace,c=value.manifest.counts;assert.equal(c.workspaces,1);for(const [kind,count] of Object.entries(c.documents))assert.equal(w.documents.filter(d=>d.kind===kind).length,count);for(const [field,count] of [['clients',c.customers],['catalog',c.products],['paymentLedger',c.payments],['creditAllocations',c.credits],['paymentReminders',c.reminders],['recurringTemplates',c.templates]])assert.equal(w[field].length,count);
process.stdout.write(JSON.stringify({version:2,scope:value.manifest.scope,counts:c,workspaceId:w.id,authenticatedHeader:true}));
