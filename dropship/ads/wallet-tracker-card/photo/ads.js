// Photo statics for the wallet tracker card. Injected into a browser page that can load CJ images,
// then each ad is shown with show(n) and captured at 1080x1080.
(function(){
const B='https://oss-cf.cjdropshipping.com/product/2026/01/03/05/';
const IMG={two:'1b5b0e06-3aea-4c98-9d17-4177623f4c10_trans.jpeg',front:'08a0ca78-4553-4c96-8976-1bf3359396c9_trans.jpeg',
 travel:'be6c517e-b1f7-4f37-a1d7-3ffafccb2de8_trans.jpeg',hand:'cfd3f8a7-b9a7-4385-a1df-09d222c087f5_trans.jpeg',
 phone:'e7ab9330-fc7b-4b0a-ab67-474b194f9eb2_trans.jpeg',water:'c268c375-6991-4309-affb-5fa38a106e0e_trans.jpeg'};
const U=k=>B+IMG[k]+'?x-oss-process=image/resize,w_1400';
const CSS=`@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700;800;900&family=Caveat:wght@700&display=swap');
*{box-sizing:border-box;margin:0;padding:0}html,body{background:#ddd;overflow:hidden}
#stage{position:fixed;left:0;top:0;transform-origin:0 0}
.ad{width:1080px;height:1080px;position:relative;overflow:hidden;font-family:Inter,sans-serif;color:#111318;background:#f5f0e8}
.ph{position:absolute;object-fit:cover;display:block}
.k{font-size:26px;font-weight:800;letter-spacing:.14em;color:#ff5a2c}
h1{font-weight:900;letter-spacing:-.035em;line-height:.98}
.badge{display:inline-block;background:#ff5a2c;color:#fff;font-weight:800;font-size:30px;padding:14px 28px;border-radius:999px}
.cta{display:inline-block;background:#111318;color:#fff;font-weight:800;font-size:30px;padding:18px 34px;border-radius:16px}
.sub{font-size:34px;font-weight:500;color:#4b4f59;line-height:1.3}
.pill{display:inline-flex;align-items:center;gap:10px;background:#fff;border-radius:999px;padding:12px 22px;font-size:24px;font-weight:700;box-shadow:0 6px 20px rgba(0,0,0,.08)}`;
const A=[
// 1 hero
{n:'hero-card-slot',h:`<div class="ad" style="background:#fff;text-align:center;padding-top:76px">
 <div class="k">WALLET TRACKER CARD</div>
 <h1 style="font-size:88px;margin-top:20px">Fits in a card slot.<br>Shows up on the map.</h1>
 <img class="ph" src="${U('two')}" style="left:140px;top:330px;width:800px;height:560px;object-fit:contain">
 <div style="position:absolute;left:0;right:0;bottom:64px;display:flex;justify-content:center;gap:18px;align-items:center">
  <span class="pill"> iPhone · Find My</span><span class="pill">Android · Find Hub</span><span class="badge">Buy 2, Get 1 Free</span></div></div>`},
// 2 thin
{n:'same-size-bank-card',h:`<div class="ad" style="background:#fff">
 <img class="ph" src="${U('hand')}" style="left:0;top:0;width:1080px;height:560px;object-position:50% 0%">
 <div style="position:absolute;left:0;right:0;top:560px;bottom:0;background:#f5f0e8;padding:64px 80px">
  <h1 style="font-size:84px">Same size as<br>your bank card.</h1>
  <div class="sub" style="margin-top:22px">About 1.8 mm thin. Slides into any card slot.</div>
  <div style="margin-top:34px"><span class="badge">Buy 2, Get 1 Free</span></div></div></div>`},
// 3 ring it
{n:'ring-it-couch',h:`<div class="ad" style="background:#fff;text-align:center;padding-top:80px">
 <h1 style="font-size:96px;position:relative;z-index:2">Wallet in the<br>couch again?</h1>
 <img class="ph" src="${U('front')}" style="left:0px;top:300px;width:1080px;height:600px;transform:scale(1.12);object-fit:contain">
 <div style="position:absolute;left:0;right:0;bottom:70px">
  <div class="sub" style="color:#111318;font-weight:700">Tap “Play sound” and follow the beep.</div>
  <div class="sub" style="font-size:26px;margin-top:12px">Works with Find My (iPhone) or Find Hub (Android)</div></div></div>`},
// 4 travel
{n:'travel-bag-on-map',h:`<div class="ad" style="background:#0f1b2d;color:#fff">
 <div style="position:absolute;left:0;top:0;width:1080px;height:600px;overflow:hidden"><img class="ph" src="${U('travel')}" style="left:0;top:0;width:1080px;height:1080px;object-fit:cover;object-position:50% 0%"></div>
 <div style="position:absolute;left:0;right:0;top:600px;bottom:0;padding:70px 80px">
  <h1 style="font-size:82px">Bag didn’t make<br>the flight?</h1>
  <div class="sub" style="color:#c9d2e0;margin-top:20px">Slip a card in. See where it is from your phone.</div>
 </div><span class="badge" style="position:absolute;right:60px;top:40px">Buy 2, Get 1 Free</span></div>`},
// 5 offer
{n:'offer-3-for-6998',h:`<div class="ad" style="background:#0f1b2d;color:#fff;text-align:center;padding-top:70px">
 <div class="k" style="color:#ffb199">HOLIDAY OFFER</div>
 <h1 style="font-size:132px;margin-top:14px">Buy 2,<br>Get 1 Free</h1>
 <div style="position:absolute;left:190px;top:450px;width:700px;height:420px;background:#fff;border-radius:36px;overflow:hidden">
  <img class="ph" src="${U('two')}" style="left:0;top:0;width:700px;height:420px;object-fit:contain"></div>
 <div style="position:absolute;left:0;right:0;bottom:62px">
  <div style="font-size:44px;font-weight:800"><s style="opacity:.5;margin-right:16px">$104.97</s>3 cards for $69.98</div>
  <div style="font-size:26px;opacity:.75;margin-top:10px">Free US shipping · 30-day returns</div></div></div>`},
// 6 features
{n:'features-checklist',h:`<div class="ad" style="padding:76px 70px">
 <h1 style="font-size:76px">Everything a wallet<br>tracker should do.</h1>
 <div style="position:absolute;left:70px;top:330px;width:460px;height:600px;background:#fff;border-radius:32px;overflow:hidden">
  <img class="ph" src="${U('front')}" style="left:-60px;top:110px;width:580px;height:380px;object-fit:contain;transform:rotate(90deg) scale(1.45)"></div>
 <div style="position:absolute;left:580px;top:360px;font-size:38px;font-weight:700;line-height:2.05">
  <div>✓ No monthly fee</div><div>✓ Wireless charging</div><div>✓ Water resistant</div><div>✓ Left-behind alerts</div><div>✓ 1.8 mm thin</div></div>
 <div style="position:absolute;left:580px;bottom:80px"><span class="badge">Buy 2, Get 1 Free</span></div></div>`},
// 7 water
{n:'water-resistant',h:`<div class="ad" style="background:#fff">
 <img class="ph" src="${U('water')}" style="left:0;top:300px;width:1080px;height:780px;object-position:50% 70%">
 <div style="position:absolute;left:0;right:0;top:0;height:330px;background:#fff;padding:76px 80px 0">
  <h1 style="font-size:84px">Rain or a spilled drink?<br><span style="color:#ff5a2c">Still tracking.</span></h1></div>
 <span class="pill" style="position:absolute;left:60px;bottom:50px">Water resistant · Wireless charging</span></div>`},
// 8 gift
{n:'gift-loses-everything',h:`<div class="ad" style="background:#7d1d22;color:#fff;text-align:center;padding-top:74px">
 <div class="k" style="color:#ffd3a8">GIFT IDEA UNDER $35</div>
 <h1 style="font-size:82px;margin-top:16px">For the person who<br>loses everything.</h1>
 <div style="position:absolute;left:170px;top:400px;width:740px;height:440px;background:#fff;border-radius:36px;overflow:hidden">
  <img class="ph" src="${U('two')}" style="left:0;top:0;width:740px;height:440px;object-fit:contain"></div>
 <div style="position:absolute;left:0;right:0;bottom:66px">
  <span class="badge" style="background:#fff;color:#7d1d22">Buy 2, Get 1 Free: one for them, one for you</span></div></div>`},
// 9 stop losing list
{n:'stop-losing-list',h:`<div class="ad" style="background:#fff;padding:80px">
 <div style="font-family:Caveat,cursive;font-size:64px;color:#ff5a2c">things you'll stop losing:</div>
 <div style="margin-top:26px;font-size:64px;font-weight:800;line-height:1.35">
  <div>☑ Wallet</div><div>☑ Passport</div><div>☑ Carry-on</div><div>☑ Laptop bag</div></div>
 <img class="ph" src="${U('two')}" style="left:430px;top:360px;width:680px;height:540px;object-fit:contain">
 <div style="position:absolute;left:80px;bottom:80px;font-size:34px;font-weight:600;color:#4b4f59">One card-thin tracker each. <b style="color:#111318">3 for $69.98.</b></div></div>`},
// 10 phone map
{n:'open-app-see-wallet',h:`<div class="ad" style="background:#f5f0e8">
 <div style="position:absolute;left:0;right:0;top:0;height:300px;padding:72px 80px 0;text-align:center">
  <h1 style="font-size:86px">Open the app.<br>See your wallet.</h1></div>
 <div style="position:absolute;left:90px;top:320px;width:900px;height:680px;border-radius:36px;overflow:hidden">
  <img class="ph" src="${U('phone')}" style="left:0;top:-250px;width:900px;height:930px;object-position:50% 100%"></div>
 <span class="badge" style="position:absolute;right:120px;top:350px">Buy 2, Get 1 Free</span></div>`}
];
window.__ADS=A;
window.show=function(i,scale){document.open();document.write('<!doctype html><html><head><meta charset="utf-8"><style>'+CSS+'</style></head><body><div id="stage">'+A[i].h+'</div></body></html>');document.close();document.getElementById('stage').style.transform='scale('+scale+')';return A[i].n};
})();
