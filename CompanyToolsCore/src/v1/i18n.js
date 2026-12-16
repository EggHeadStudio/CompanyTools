/** Pure text helpers. Interpolation returns text, never trusted HTML. */
export function interpolate(template, params = {}) {
  return String(template).replace(/\{(\w+)\}/g, (_, key) => String(Object.hasOwn(params, key) ? params[key] ?? `{${key}}` : `{${key}}`));
}
export function placeholders(template) { return [...new Set([...String(template).matchAll(/\{(\w+)\}/g)].map(match => match[1]))].sort(); }
export function matchingPlaceholders(source, translated) { return JSON.stringify(placeholders(source)) === JSON.stringify(placeholders(translated)); }
export function lookupTranslation(catalog, source, locale, fallback = 'en', params = {}, onMissing) {
  const own = (entries, key) => entries && Object.hasOwn(entries, key) ? entries[key] : undefined;
  const translated = own(catalog?.[locale], source) ?? own(catalog?.[fallback], source);
  if (translated === undefined) onMissing?.(source, locale);
  return interpolate(translated ?? source, params);
}
export function languageMetadata(languages, code, fallback) { return languages.find(item => item.code === code) || languages.find(item => item.code === fallback) || languages[0]; }
/** Aliases/defaults belong to each app. Does not conflate interface language with formatting locale. */
export function negotiateLanguage(preferred, languages, fallback, aliases = {}) {
  for (const candidate of Array.isArray(preferred) ? preferred : []) {
    const raw = String(candidate).replace('_','-');
    const exact = languages.find(item => item.code.toLowerCase() === raw.toLowerCase() || item.locale.toLowerCase() === raw.toLowerCase());
    if (exact) return exact.code;
    const base = raw.split('-')[0].toLowerCase();
    const alias = Object.hasOwn(aliases, base) ? aliases[base] : undefined;
    if (languages.some(item => item.code === alias)) return alias;
    const match = languages.find(item => item.code === base); if (match) return match.code;
  }
  return languageMetadata(languages, fallback, fallback)?.code ?? fallback;
}
export function safeLocale(value, fallback = 'en-GB') { try { return Intl.getCanonicalLocales(typeof value === 'string' ? value : '')[0] || fallback; } catch { return fallback; } }
export function formatNumber(value, locale = 'en-GB', options = {}) {
  if (typeof value !== 'number' || !Number.isFinite(value)) throw new TypeError('Invalid numeric input');
  return new Intl.NumberFormat(safeLocale(locale), options).format(value);
}
export function formatCurrency(value, currency, locale = 'en-GB') {
  if (typeof currency !== 'string' || !/^[A-Z]{3}$/.test(currency)) throw new TypeError('Invalid currency');
  return formatNumber(value, locale, {style:'currency',currency});
}
export function formatCalendarDate(value, locale = 'en-GB', options = {day:'numeric',month:'short',year:'numeric'}) {
  if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) throw new TypeError('Invalid calendar date');
  const date = new Date(value+'T12:00:00Z');
  if (!Number.isFinite(date.getTime()) || date.toISOString().slice(0,10) !== value) throw new TypeError('Invalid calendar date');
  return new Intl.DateTimeFormat(safeLocale(locale), {...options,timeZone:'UTC'}).format(date);
}
