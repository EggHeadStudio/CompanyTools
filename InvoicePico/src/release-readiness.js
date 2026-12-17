/* Public status only: never put private merchant identification or credentials here.
 * This declaration is a preflight input, NOT authentication or authorization.
 * No browser preference, workspace tier or localStorage value is consulted.
 */
export const COMMERCIAL_GATE_NAMES = Object.freeze(['productIdentity','trademarkClearance','sellerIdentity','marketScope','dataHandlingReview','legalReview','privacyReview','serverArchitecture','authBackend','billingBackend','productionSecurity','deploymentAcceptance','externalAcceptance']);
const DECISION_STATUSES = ['CONFIRMED_BY_OWNER','TECHNICALLY_VERIFIED','EXTERNALLY_REVIEWED','PENDING_OWNER_DECISION','PENDING_EXTERNAL_REVIEW','BLOCKED','NOT_APPLICABLE'];
function exact(value, keys, location) {
  if (!value || Object.getPrototypeOf(value) !== Object.prototype || Object.keys(value).some(key => !keys.includes(key)) || keys.some(key => !Object.hasOwn(value,key))) throw new TypeError(`Invalid commercial configuration: ${location}`);
}
function freeze(value) { for (const child of Object.values(value)) if (child && typeof child === 'object') freeze(child); return Object.freeze(value); }
export function defineCommercialState(input) {
  exact(input,['schemaVersion','releaseChannel','commercialReleaseApproved','identity','markets','gates','services','productionActivationImplemented'],'root');
  if (input.schemaVersion !== 1 || !['DEMO','DEVELOPMENT','STAGING','PRODUCTION'].includes(input.releaseChannel) || typeof input.commercialReleaseApproved !== 'boolean' || input.productionActivationImplemented !== false) throw new TypeError('Invalid commercial configuration: activation');
  exact(input.identity,['parentBrand','workingProductName','finalProductName','sellerPublicName'],'identity');
  for (const key of ['parentBrand','workingProductName']) if (typeof input.identity[key] !== 'string' || !input.identity[key].trim()) throw new TypeError('Invalid commercial configuration: brand');
  for (const key of ['finalProductName','sellerPublicName']) if (input.identity[key] !== null && (typeof input.identity[key] !== 'string' || !input.identity[key].trim())) throw new TypeError('Invalid commercial configuration: identity decision');
  exact(input.markets,['customerTypes','salesCountries','sellerCountries','buyerCountries','reviewedCountries'],'markets');
  if (![null,'B2B','B2C','BOTH'].includes(input.markets.customerTypes)) throw new TypeError('Invalid commercial configuration: customer types');
  for (const key of ['salesCountries','sellerCountries','buyerCountries','reviewedCountries']) if (!Array.isArray(input.markets[key]) || input.markets[key].some(code => typeof code !== 'string' || !/^[A-Z]{2}$/.test(code)) || new Set(input.markets[key]).size !== input.markets[key].length) throw new TypeError('Invalid commercial configuration: countries');
  exact(input.gates,COMMERCIAL_GATE_NAMES,'gates');
  for (const gate of Object.values(input.gates)) {
    exact(gate,['status','evidence'],'gate');
    if (!DECISION_STATUSES.includes(gate.status) || (gate.evidence !== null && (typeof gate.evidence !== 'string' || !/^approval:[a-z0-9][a-z0-9.-]{1,100}$/.test(gate.evidence)))) throw new TypeError('Invalid commercial configuration: evidence');
  }
  exact(input.services,['authentication','billing','entitlements','apiBase','firebaseEnabled'],'services');
  // There is no implemented production adapter contract in D.1. Reject activation
  // rather than accepting a URL/flag and suggesting that services exist.
  if (input.services.authentication !== 'NOT_IMPLEMENTED' || input.services.billing !== 'DISABLED' || input.services.entitlements !== 'DEMO_ONLY' || input.services.apiBase !== '' || input.services.firebaseEnabled !== false) throw new TypeError('Invalid commercial configuration: services remain inactive');
  return freeze(structuredClone(input));
}
export const COMMERCIAL_STATE = defineCommercialState({
  schemaVersion:1, releaseChannel:'DEMO', commercialReleaseApproved:false,
  identity:{parentBrand:'EggHeadStudio',workingProductName:'InvoicePico',finalProductName:null,sellerPublicName:null},
  markets:{customerTypes:null,salesCountries:[],sellerCountries:[],buyerCountries:[],reviewedCountries:[]},
  gates:Object.fromEntries(COMMERCIAL_GATE_NAMES.map(name => [name,{status:['productIdentity','sellerIdentity','marketScope'].includes(name)?'PENDING_OWNER_DECISION':'PENDING_EXTERNAL_REVIEW',evidence:null}])),
  services:{authentication:'NOT_IMPLEMENTED',billing:'DISABLED',entitlements:'DEMO_ONLY',apiBase:'',firebaseEnabled:false},
  productionActivationImplemented:false
});
export function commercialStateReadiness(input = COMMERCIAL_STATE) {
  let state;
  try { state = defineCommercialState(input); } catch { return {overall:'BLOCKED',demoSafe:false,reasons:['invalid-commercial-configuration']}; }
  const reasons = [];
  if (!['DEMO','DEVELOPMENT'].includes(state.releaseChannel)) reasons.push('demo-publication-requires-demo-channel');
  if (!state.commercialReleaseApproved) reasons.push('owner-commercial-approval-missing');
  if (!state.identity.finalProductName) reasons.push('final-product-name-unconfirmed');
  if (!state.identity.sellerPublicName) reasons.push('legal-seller-unconfirmed');
  if (!state.markets.customerTypes || !state.markets.salesCountries.length || !state.markets.sellerCountries.length || !state.markets.buyerCountries.length) reasons.push('market-scope-unconfirmed');
  if (state.markets.salesCountries.some(code => !state.markets.reviewedCountries.includes(code))) reasons.push('unreviewed-sales-country');
  for (const name of COMMERCIAL_GATE_NAMES) {
    const gate = state.gates[name];
    // A self-declared status/evidence reference is not approval evidence.
    if (gate.status !== 'EXTERNALLY_REVIEWED' || !gate.evidence) reasons.push(`gate-unverified:${name}`);
  }
  reasons.push('production-activation-not-implemented','server-authorization-not-implemented','live-billing-disabled');
  return {overall:'BLOCKED',demoSafe:['DEMO','DEVELOPMENT'].includes(state.releaseChannel) && !state.commercialReleaseApproved,reasons};
}

/*
 * Commercial release gate for the current static validation build.
 * This is a risk checklist, not a legal-compliance certification.
 */
export const LEGAL_CONFIGURATION = Object.freeze({
  tradingName: COMMERCIAL_STATE.identity.workingProductName,
  productFamily: 'Company Tools',
  developerBrand: COMMERCIAL_STATE.identity.parentBrand,
  legalSellerName: '',
  countryOfEstablishment: '',
  registeredAddress: '',
  registrationNumber: '',
  vatId: '',
  legalContact: '',
  supportContact: '',
  privacyContact: '',
  paymentContractingEntity: '',
  governingLaw: '',
  supportedSalesTerritories: [],
  customerTypes: 'undecided',
  merchantOfRecord: 'undecided'
});

const result = (id, status, title, evidence, action = '') => ({id, status, title, evidence, action});

export function commercialReleaseChecks(config = LEGAL_CONFIGURATION) {
  const identityComplete = Boolean(config.legalSellerName && config.countryOfEstablishment && config.registeredAddress && config.registrationNumber && config.vatId && config.legalContact && config.supportContact && config.privacyContact);
  const salesScopeComplete = config.customerTypes !== 'undecided' && config.supportedSalesTerritories.length > 0;
  return [
    result('seller-identity', identityComplete ? 'PASS' : 'BLOCKED', 'Verified seller and contact identity', identityComplete ? 'Required identity fields are populated in the legal configuration.' : 'Legal seller, establishment country, registered address and monitored legal, support and privacy contacts are missing.', 'Provide and verify seller identity and mandatory company disclosures.'),
    result('company-identifiers', config.registrationNumber && config.vatId ? 'REVIEW' : 'BLOCKED', 'Registration and tax identifiers', `Registration: ${config.registrationNumber || 'unverified'}; VAT ID: ${config.vatId || 'unverified'}.`, 'Verify identifiers or explicitly record that they are not applicable.'),
    result('commercial-model', salesScopeComplete ? 'REVIEW' : 'BLOCKED', 'B2B / B2C sales model and territories', `Customer model: ${config.customerTypes}; sales territories: ${config.supportedSalesTerritories.length ? config.supportedSalesTerritories.join(', ') : 'not selected'}.`, 'Choose permitted customer types and markets; obtain country-specific review.'),
    result('payment-seller', config.merchantOfRecord !== 'undecided' ? 'REVIEW' : 'BLOCKED', 'Payment and contractual seller roles', `Payment model: ${config.merchantOfRecord}; live billing is disabled.`, 'Select and document who contracts, invoices, collects tax, handles refunds and supports subscriptions.'),
    result('contracting-entity', config.paymentContractingEntity ? 'REVIEW' : 'BLOCKED', 'Payment contracting entity', config.paymentContractingEntity || 'No contracting seller or Merchant of Record has been selected.', 'Identify the contracting entity and align the checkout, invoice and terms.'),
    result('governing-law', config.governingLaw && config.supportedSalesTerritories.length ? 'REVIEW' : 'BLOCKED', 'Governing law and mandatory local rights', `Governing law: ${config.governingLaw || 'not selected'}; markets: ${config.supportedSalesTerritories.length ? config.supportedSalesTerritories.join(', ') : 'not selected'}.`, 'Obtain review that choice of law does not displace mandatory consumer protections.'),
    result('hosting-processing', 'REVIEW', 'Hosting provider processing and transfers', 'GitHub Pages serves the static site. Deployment-specific request data, roles, locations, transfers and retention are not verified in this repository.', 'Confirm current provider terms, deployment configuration and applicable processor/controller arrangements.'),
    result('privacy-operations', 'BLOCKED', 'Privacy operations and rights contact', 'No production account, support intake, data-subject request channel, incident procedure or retention schedule is configured.', 'Establish monitored request and breach workflows, lawful bases, retention and any required processor terms.'),
    result('live-contract-evidence', 'BLOCKED', 'Verified contract acceptance and confirmation', 'The current optional record is editable browser-local demonstration data; there is no authenticated account or trusted server timestamp.', 'Implement authenticated server-side versioned acceptance, durable contract confirmation and retention controls before sales.'),
    result('withdrawal-cancellation', 'BLOCKED', 'Consumer withdrawal and subscription cancellation', 'There are no paid contracts and no operational endpoint. The app cannot submit a withdrawal or cancellation or issue a durable receipt.', 'Implement and verify backend-supported statutory withdrawal and ordinary cancellation flows where applicable.'),
    result('checkout-disclosures', 'BLOCKED', 'Checkout, payment obligation and pricing disclosures', 'No live checkout, provider, tax configuration, purchase prices, renewal or refund process is active.', 'Verify plan matrix and present seller, total price/tax, interval, renewal, cancellation, refund and payment-obligation wording before purchase.'),
    result('security-review', 'REVIEW', 'Production security and deployment controls', 'The static client has no application API. GitHub hosting configuration, HTTP response headers/CSP and independent deployment security review are outside source-level verification.', 'Review production headers, dependency/source changes, service-worker behavior, data recovery and deployment.'),
    result('country-compliance', config.supportedSalesTerritories.length ? 'REVIEW' : 'BLOCKED', 'Market-specific invoice, tax, payroll and accessibility review', config.supportedSalesTerritories.length ? `Selected territories require review: ${config.supportedSalesTerritories.join(', ')}.` : 'No sales territory has been selected or cleared.', 'Verify invoice/e-invoice, tax, payroll, consumer, privacy and accessibility scope in each launch market.'),
    result('legal-review', 'BLOCKED', 'Qualified legal review', 'Legal pages remain implementation drafts with unresolved provider details and jurisdiction-specific questions.', 'Obtain qualified review for the actual seller, product scope, territories and payment model.'),
    result('demo-mode', 'PASS', 'Demonstration mode remains non-commercial', 'The UI exposes local demo workspaces; Stripe and Firebase are disabled; no live payment is initiated.', 'Recheck after any billing or authentication changes.'),
    result('nonessential-tracking', 'N/A', 'Optional analytics or marketing tracking', 'No non-essential analytics or advertising identifiers were found in the inspected app source; no consent banner is needed for a feature that is absent.', 'If added later, block until separate, freely given consent and provide equal accept/reject controls.')
  ];
}

export function releaseReadiness(config = LEGAL_CONFIGURATION) {
  const checks = commercialReleaseChecks(config);
  return {overall: checks.some(check => check.status === 'BLOCKED') ? 'BLOCKED' : 'REVIEW', checks};
}
