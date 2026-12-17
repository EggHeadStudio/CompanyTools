/* Subscription adapter. No client-side Stripe secrets or fake production subscriptions. */
import {COMMERCIAL_STATE,commercialStateReadiness} from './release-readiness.js';
export const BILLING_CONFIG=Object.freeze({enabled:COMMERCIAL_STATE.services.billing !== 'DISABLED',apiBase:COMMERCIAL_STATE.services.apiBase,firebaseEnabled:COMMERCIAL_STATE.services.firebaseEnabled});
export async function startCheckout(plan,idToken){
 if(commercialStateReadiness().overall !== 'READY' || !BILLING_CONFIG.enabled || !BILLING_CONFIG.apiBase)throw new Error('Secure subscription checkout is not connected yet. Demo plans do not charge cards.');
 if(!idToken)throw new Error('Sign in with verified production authentication before purchasing.');
 const response=await fetch(`${BILLING_CONFIG.apiBase}/api/checkout`,{method:'POST',headers:{'Content-Type':'application/json','Authorization':`Bearer ${idToken}`},body:JSON.stringify({plan})});
 const data=await response.json();if(!response.ok||!/^https:\/\/checkout\.stripe\.com\//.test(data.url||''))throw new Error(data.error||'Checkout could not start');
 window.location.assign(data.url);
}
export async function openBillingPortal(idToken){
 if(commercialStateReadiness().overall !== 'READY' || !BILLING_CONFIG.enabled)throw new Error('Billing portal has not been configured.');
 if(!idToken)throw new Error('Sign in with production authentication first.');
 const response=await fetch(`${BILLING_CONFIG.apiBase}/api/portal`,{method:'POST',headers:{Authorization:`Bearer ${idToken}`}});
 const data=await response.json();if(!response.ok||!/^https:\/\/billing\.stripe\.com\//.test(data.url||''))throw new Error(data.error||'Portal unavailable');
 window.location.assign(data.url);
}
