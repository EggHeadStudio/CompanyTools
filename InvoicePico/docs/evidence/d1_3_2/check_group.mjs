/* Focused implementation gate: explicit decisions, keys, values and placeholders. */
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {t,LANGUAGES,TRANSLATION_SOURCE_KEYS,hasTranslation} from '../../../src/i18n.js';
import {placeholders} from '../../../../CompanyToolsCore/src/v1/i18n.js';
const review=JSON.parse(fs.readFileSync(new URL('./translation-review.json',import.meta.url)));
const baseline=JSON.parse(fs.readFileSync(new URL('./baseline/all-locale-values.json',import.meta.url)));
for(const e of review.entries)if(e.status!=='PENDING'){assert.equal(t(e.key,e.locale),e.newTranslation,e.id);assert.deepEqual(placeholders(e.newTranslation),placeholders(e.key),e.id)}
assert.equal(TRANSLATION_SOURCE_KEYS.length,1175);assert.equal(LANGUAGES.length,23);
for(const {code} of LANGUAGES)for(const key of TRANSLATION_SOURCE_KEYS){assert.ok(hasTranslation(key,code));assert.deepEqual(placeholders(t(key,code)),placeholders(key));if(!['et','sv'].includes(code))assert.equal(t(key,code),baseline[code][key])}
console.log('PASS group values/placeholders, all 23 catalogs, unchanged other 21 locales;',review.reviewedRecords,'review decisions');
