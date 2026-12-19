/* Historical suites retain their original expected strings except where an
 * explicitly recorded subsequent linguistic decision supersedes that value.
 * This reads frozen review evidence, never the active runtime dictionaries. */
import {readFileSync} from 'node:fs';
const review=JSON.parse(readFileSync(new URL('../docs/evidence/d1_3_1/translation-review.json',import.meta.url)));
const expected=new Map(review.entries.map(entry=>[entry.locale+'\0'+entry.key,entry.newTranslation]));
const etSv=JSON.parse(readFileSync(new URL('../docs/evidence/d1_3_2/translation-review.json',import.meta.url)));
for(const entry of etSv.entries){
 if(!['et','sv'].includes(entry.locale)||entry.status==='PENDING'||!entry.newTranslation)throw Error('Incomplete superseding ET/SV review');
 expected.set(entry.locale+'\0'+entry.key,entry.newTranslation);
}
export const reviewedExpectation=(key,locale,original)=>expected.get(locale+'\0'+key)??original;
