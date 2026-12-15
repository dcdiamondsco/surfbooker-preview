import assert from "node:assert/strict";
import { makeHandler, PRICES } from "../netlify/functions/surfbooker-listing-checkout.mjs";
const site = "https://preview.surfbooker.com";
const product = "prod_VofPgJqj0boxMz";
const successfulCalls = [];
const stripeFetch = async (url, opts) => {
  successfulCalls.push({url,opts});
  if(url.includes("/prices/")){
    const p=Object.values(PRICES).find(x=>url.endsWith(x.id));
    return Response.json({id:p.id,product,active:true,livemode:true,unit_amount:p.amount,currency:"gbp",type:"recurring",recurring:{interval:p.interval,interval_count:1,usage_type:"licensed"}});
  }
  return Response.json({url:"https://checkout.stripe.com/c/pay/cs_test_fake"});
};
const pretendEnv={SURFBOOKER_STRIPE_CHECKOUT_ENABLED:"true",SURFBOOKER_STRIPE_SECRET_KEY:["sk", "live", "TEST-STUB-NEVER-USED"].join("_")};
const handler=makeHandler({env:pretendEnv,stripeFetch});
function req(billing="monthly",changes={},headers={}){
 return {httpMethod:"POST",headers:{origin:site,"Content-Type":"application/json",...headers},body:JSON.stringify({billing,priceId:PRICES[billing]?.id,attemptId:"mock-attempt-key-10001",email:"test@example.com",name:"Example",business:"Example Surf",...changes})};
}
assert.equal((await handler({httpMethod:"OPTIONS",headers:{origin:site}})).statusCode,204);
assert.equal(JSON.parse((await handler({httpMethod:"GET",headers:{origin:site}})).body).available,true);
assert.equal(JSON.parse((await makeHandler({env:{},stripeFetch})({httpMethod:"GET",headers:{origin:site}})).body).available,false);
assert.equal((await handler(req("monthly",{}, {origin:"https://another-site.test"}))).statusCode,403);
assert.equal((await handler(req("monthly",{priceId:PRICES.yearly.id}))).statusCode,400);
assert.equal((await handler(req("yearly",{honeypot:"yes"}))).statusCode,400);
assert.equal((await handler(req("yearly",{email:"bad"}))).statusCode,400);
assert.equal(successfulCalls.length,0);
for(const plan of ["monthly","yearly"]){
 const r=await handler(req(plan,{amount:1,success_url:"https://bogus.test"}));
 assert.equal(r.statusCode,200);
 assert.equal(r.headers["Access-Control-Allow-Origin"],site);
 assert.equal(JSON.parse(r.body).url,"https://checkout.stripe.com/c/pay/cs_test_fake");
 const last=successfulCalls.at(-1);
 const body=new URLSearchParams(last.opts.body);
 assert.equal(body.get("mode"),"subscription");
 assert.equal(body.get("line_items[0][price]"),PRICES[plan].id);
 assert.equal(body.get("line_items[0][quantity]"),"1");
 assert.equal(body.get("success_url"),site+"/list-your-school/?checkout=returned");
 assert.equal(body.get("customer_email"),"test@example.com");
 assert.equal(body.get("subscription_data[metadata][business]"),"Example Surf");
}
const wrong=makeHandler({env:pretendEnv,stripeFetch:async()=>Response.json({id:PRICES.monthly.id,product:"prod_wrong",active:true})});
assert.equal((await wrong(req())).statusCode,503);
console.log("PASS: both prices, fixed GBP subscription amounts, allowlisted origins, safe redirects, readiness gate, invalid payloads and verified Stripe URL. No Stripe calls made.");
