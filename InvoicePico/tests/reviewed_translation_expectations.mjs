/* Historical suites retain their original expected strings except where an
 * explicitly recorded subsequent linguistic decision supersedes that value.
 * This reads frozen review evidence, never the active runtime dictionaries. */
import {readFileSync} from 'node:fs';
const review=JSON.parse(readFileSync(new URL('../docs/evidence/d1_3_1/translation-review.json',import.meta.url)));
const expected=new Map(review.entries.map(entry=>[entry.locale+'\0'+entry.key,entry.newTranslation]));
export const reviewedExpectation=(key,locale,original)=>expected.get(locale+'\0'+key)??original;
