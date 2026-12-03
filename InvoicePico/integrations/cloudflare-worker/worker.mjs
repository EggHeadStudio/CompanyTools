/**
 * InvoicePico production billing adapter -- NOT deployed or used by the local demo.
 * Cloudflare Worker + D1 + Firebase JWT + Stripe REST API.
 * Secrets are strictly server-side. Requires production security review and staging tests.
 */
const json=(value,status=200,headers={})=>new Response(JSON.stringify(value),{status,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff',...headers}});
function cors(origin,env){return {'Access-Control-Allow-Origin':origin===env.FRONTEND_ORIGIN?origin:'null','Access-Control-Allow-Methods':'GET,POST,OPTIONS','Access-Control-Allow-Headers':'Authorization,Content-Type','Vary':'Origin'}}
function decodeB64Url(v){const padded=v.replace(/-/g,'+').replace(/_/g,'/').padEnd(Math.ceil(v.length/4)*4,'=');return Uint8Array.from(atob(padded),c=>c.charCodeAt(0))}
async function verifyFirebaseToken(req,env){
 if(!env.FIREBASE_PROJECT_ID)throw new Error('Production authentication not configured');
 const header=req.headers.get('authorization')||'';if(!header.startsWith('Bearer '))throw new Error('Missing Bearer ID token');
 const token=header.slice(7);if(token.length>6000)throw new Error('Malformed token');
 const parts=token.split('.');if(parts.length!==3)throw new Error('Malformed token');
 const headerClaims=JSON.parse(new TextDecoder().decode(decodeB64Url(parts[0]))),claims=JSON.parse(new TextDecoder().decode(decodeB64Url(parts[1])));
 if(headerClaims.alg!=='RS256'||typeof headerClaims.kid!=='string')throw new Error('Unsupported auth token');
 const now=Math.floor(Date.now()/1000),project=env.FIREBASE_PROJECT_ID;
 if(claims.aud!==project||claims.iss!==`https://securetoken.google.com/${project}`||typeof claims.sub!=='string'||!claims.sub||claims.sub.length>128||!(claims.exp>now)||!(claims.iat<=now)||!(claims.auth_time<=now))throw new Error('Expired or invalid authentication token');
 const response=await fetch('https://www.googleapis.com/service_accounts/v1/jwk/securetoken@system.gserviceaccount.com');if(!response.ok)throw new Error('Unable to verify identity at this time');
 const jwks=await response.json();const keyData=jwks.keys?.find(k=>k.kid===headerClaims.kid&&k.kty==='RSA'&&(k.alg==='RS256'||!k.alg));if(!keyData)throw new Error('Unrecognized authentication key');
 const key=await crypto.subtle.importKey('jwk',keyData,{name:'RSASSA-PKCS1-v1_5',hash:'SHA-256'},false,['verify']);
 const signed=new TextEncoder().encode(`${parts[0]}.${parts[1]}`);const valid=await crypto.subtle.verify({name:'RSASSA-PKCS1-v1_5'},key,decodeB64Url(parts[2]),signed);
 if(!valid)throw new Error('Invalid authentication signature');return claims;
}
function planPrice(plan,env){return {simple:env.STRIPE_PRICE_SIMPLE,advanced:env.STRIPE_PRICE_ADVANCED,entrepreneur:env.STRIPE_PRICE_ENTREPRENEUR}[plan]||''}
async function stripe(method,path,form,env,idempotencyKey=''){
 if(!env.STRIPE_SECRET_KEY)throw new Error('Stripe not configured');
 const headers={'Authorization':`Bearer ${env.STRIPE_SECRET_KEY}`};if(idempotencyKey)headers['Idempotency-Key']=idempotencyKey;
 let body;if(form){headers['Content-Type']='application/x-www-form-urlencoded';body=new URLSearchParams(form)}
 const response=await fetch(`https://api.stripe.com/v1${path}`,{method,headers,body});const data=await response.json();if(!response.ok)throw new Error(`Stripe request failed: ${data.error?.message||response.status}`);return data;
}
function timingSafeCompareHex(a,b){if(typeof a!=='string'||typeof b!=='string'||a.length!==b.length||!/^[a-f0-9]{64}$/i.test(a))return false;let diff=0;for(let i=0;i<a.length;i++)diff|=a.charCodeAt(i)^b.charCodeAt(i);return diff===0}
async function verifyStripeWebhook(text,signature,secret){
 if(!secret||!signature)throw new Error('Missing webhook credentials');
 const parts=Object.fromEntries(signature.split(',').map(p=>p.trim().split('=')));const t=Number(parts.t),v1=parts.v1;
 if(!Number.isSafeInteger(t)||Math.abs(Math.floor(Date.now()/1000)-t)>300||!v1)throw new Error('Invalid webhook timestamp');
 const key=await crypto.subtle.importKey('raw',new TextEncoder().encode(secret),{name:'HMAC',hash:'SHA-256'},false,['sign']);
 const mac=new Uint8Array(await crypto.subtle.sign('HMAC',key,new TextEncoder().encode(`${t}.${text}`)));
 const hex=[...mac].map(b=>b.toString(16).padStart(2,'0')).join('');if(!timingSafeCompareHex(hex,v1))throw new Error('Webhook signature rejected');return JSON.parse(text);
}
async function applyWebhook(event,env){
 const obj=event.data?.object;if(!obj)return;
 if(event.type==='checkout.session.completed'&&obj.mode==='subscription'&&obj.client_reference_id&&obj.customer){
   const uid=obj.client_reference_id,plan=obj.metadata?.plan||'simple';
   await env.BILLING.prepare(`INSERT INTO subscriptions (uid,stripe_customer_id,stripe_subscription_id,plan,status,updated_at) VALUES (?,?,?,?,?,?) ON CONFLICT(uid) DO UPDATE SET stripe_customer_id=excluded.stripe_customer_id,stripe_subscription_id=excluded.stripe_subscription_id,plan=excluded.plan,updated_at=excluded.updated_at`).bind(uid,obj.customer,obj.subscription||'',plan,'pending',Date.now()).run();
 }
 if(['customer.subscription.created','customer.subscription.updated','customer.subscription.deleted'].includes(event.type)){
   const uid=obj.metadata?.firebase_uid;const plan=obj.metadata?.plan;
   if(!uid||!['simple','advanced','entrepreneur'].includes(plan))throw new Error('Subscription metadata missing');
   const period=obj.current_period_end||obj.items?.data?.[0]?.current_period_end||0;
   await env.BILLING.prepare(`INSERT INTO subscriptions (uid,stripe_customer_id,stripe_subscription_id,plan,status,current_period_end,updated_at) VALUES (?,?,?,?,?,?,?) ON CONFLICT(uid) DO UPDATE SET stripe_customer_id=excluded.stripe_customer_id,stripe_subscription_id=excluded.stripe_subscription_id,plan=excluded.plan,status=excluded.status,current_period_end=excluded.current_period_end,updated_at=excluded.updated_at`).bind(uid,obj.customer||'',obj.id,plan,event.type==='customer.subscription.deleted'?'canceled':obj.status||'unknown',period,Date.now()).run();
 }
}
async function handleWebhook(req,env){
 const body=await req.text();if(body.length>500000)return json({error:'Too large'},413);
 let event;try{event=await verifyStripeWebhook(body,req.headers.get('Stripe-Signature'),env.STRIPE_WEBHOOK_SECRET)}catch{return json({error:'Signature rejected'},400)}
 if(typeof event.id!=='string'||!/^evt_/.test(event.id))return json({error:'Invalid event'},400);
 const previous=await env.BILLING.prepare('SELECT processed FROM webhook_events WHERE event_id=?').bind(event.id).first();if(previous?.processed===1)return json({ok:true,duplicate:true});
 await env.BILLING.prepare('INSERT OR IGNORE INTO webhook_events (event_id,processed,received_at) VALUES (?,0,?)').bind(event.id,Date.now()).run();
 await applyWebhook(event,env);await env.BILLING.prepare('UPDATE webhook_events SET processed=1 WHERE event_id=?').bind(event.id).run();
 return json({ok:true});
}
async function checkout(req,env,claims){
 if(!claims.email||claims.email_verified!==true)return json({error:'Verify your email address before checkout'},403);
 const {plan}=await req.json().catch(()=>({}));if(!['simple','advanced','entrepreneur'].includes(plan))return json({error:'Unknown plan'},400);
 const price=planPrice(plan,env);if(!/^price_/.test(price))return json({error:'Subscription price not configured'},503);
 const existing=await env.BILLING.prepare('SELECT status FROM subscriptions WHERE uid=?').bind(claims.sub).first();if(['active','trialing','past_due'].includes(existing?.status))return json({error:'You already have a subscription; use billing portal.'},409);
 const windowStart=Math.floor(Date.now()/3600000);await env.BILLING.prepare('INSERT INTO checkout_limits (uid,hour,attempts) VALUES (?,?,1) ON CONFLICT(uid,hour) DO UPDATE SET attempts=attempts+1').bind(claims.sub,windowStart).run();
 const attempts=await env.BILLING.prepare('SELECT attempts FROM checkout_limits WHERE uid=? AND hour=?').bind(claims.sub,windowStart).first();if(attempts.attempts>8)return json({error:'Too many checkout attempts. Try later.'},429);
 const base=env.FRONTEND_URL;if(!base||!base.startsWith('https://'))return json({error:'Frontend return URL not configured'},503);
 const form={'mode':'subscription','line_items[0][price]':price,'line_items[0][quantity]':'1','success_url':`${base}#/app/billing`,'cancel_url':`${base}#/app/billing`,'customer_email':claims.email,'client_reference_id':claims.sub,'metadata[plan]':plan,'metadata[firebase_uid]':claims.sub,'subscription_data[metadata][firebase_uid]':claims.sub,'subscription_data[metadata][plan]':plan,'billing_address_collection':'auto','tax_id_collection[enabled]':'true'};
 const session=await stripe('POST','/checkout/sessions',form,env,`ip-${claims.sub}-${plan}-${windowStart}`);
 return json({url:session.url});
}
async function portal(req,env,claims){
 const sub=await env.BILLING.prepare('SELECT stripe_customer_id FROM subscriptions WHERE uid=?').bind(claims.sub).first();if(!sub?.stripe_customer_id)return json({error:'No billing account'},404);
 const session=await stripe('POST','/billing_portal/sessions',{'customer':sub.stripe_customer_id,'return_url':env.FRONTEND_URL},env);
 return json({url:session.url});
}
async function entitlement(env,claims){const row=await env.BILLING.prepare('SELECT plan,status,current_period_end FROM subscriptions WHERE uid=?').bind(claims.sub).first();const active=!!row&&['active','trialing'].includes(row.status);return json({active,plan:active?row.plan:null,status:row?.status||'none',currentPeriodEnd:row?.current_period_end||0})}
export default {
 async fetch(req,env){const url=new URL(req.url),origin=req.headers.get('Origin')||'',headers=cors(origin,env);
 if(req.method==='OPTIONS')return new Response(null,{status:204,headers});
 if(origin&&origin!==env.FRONTEND_ORIGIN)return json({error:'Origin not allowed'},403,headers);
 if(url.pathname==='/api/health')return json({status:'available',billingConfigured:!!(env.STRIPE_SECRET_KEY&&env.FIREBASE_PROJECT_ID&&env.BILLING)},200,headers);
 if(!env.BILLING)return json({error:'Billing database is not configured'},503,headers);
 if(url.pathname==='/api/stripe/webhook'&&req.method==='POST'){
   try{const response=await handleWebhook(req,env);for(const [k,v]of Object.entries(headers))response.headers.set(k,v);return response}catch(e){console.error('Webhook processing error',e.message);return json({error:'Webhook processing failed'},500,headers)}
 }
 let claims;try{claims=await verifyFirebaseToken(req,env)}catch{return json({error:'Authentication required'},401,headers)}
 try{let response;
   if(url.pathname==='/api/checkout'&&req.method==='POST')response=await checkout(req,env,claims);
   else if(url.pathname==='/api/portal'&&req.method==='POST')response=await portal(req,env,claims);
   else if(url.pathname==='/api/entitlement'&&req.method==='GET')response=await entitlement(env,claims);
   else response=json({error:'Not found'},404);
   for(const [k,v]of Object.entries(headers))response.headers.set(k,v);return response;
 }catch(e){console.error('Billing adapter error',e.message);return json({error:'Billing service unavailable'},503,headers)}
 }
};
