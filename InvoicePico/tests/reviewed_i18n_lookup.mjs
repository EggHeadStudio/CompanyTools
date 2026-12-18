/* Test expectations resolve stable source keys separately from English display
 * values. EN is a translated catalog too. Production lookup is not modified.
 * Ambiguous display values fail rather than accepting multiple translations. */
import * as actual from '../src/i18n.js';
export * from '../src/i18n.js';
const sources=new Map();
for(const key of actual.TRANSLATION_SOURCE_KEYS){const value=actual.t(key,'en');sources.set(value,[...(sources.get(value)||[]),key])}
export function t(value,locale='en',params={}){
 if(actual.hasTranslation(value,'en'))return actual.t(value,locale,params);
 const keys=sources.get(value);
 if(!keys)return actual.t(value,locale,params);
 const targets=[...new Set(keys.map(key=>actual.t(key,locale,params)))];
 if(targets.length!==1)throw Error('Ambiguous English display expectation; bind the actual source: '+value+' / '+locale+' / '+JSON.stringify(keys));
 return targets[0];
}
