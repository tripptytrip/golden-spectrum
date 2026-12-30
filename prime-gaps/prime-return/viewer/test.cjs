'use strict';
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const path=require('node:path');
const {pathToFileURL}=require('node:url');

function isPrime(n){
 if(n<2)return false;
 for(let i=2;i*i<=n;i++)if(n%i===0)return false;
 return true;
}
const ref=[];
for(let p=2;p<=100000;p++)if(isPrime(p))ref.push(p);

(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  for (const width of [1240,390,320]){
   const page=await browser.newPage({viewport:{width,height:960},offline:true});
   const issues=[];
   page.on('request',r=>{if(!r.url().startsWith('file:'))issues.push(r.url())});
   page.on('pageerror',e=>issues.push(String(e)));
   page.setDefaultTimeout(2500);
   await page.goto(pathToFileURL(path.join(__dirname,'standalone.html')).href);
   const loc=id=>page.locator('#'+id);
   const txt=id=>loc(id).textContent();
   const choose=way=>page.locator('[data-way="'+way+'"]').click();
   async function shot(tag){
     const wide=await page.evaluate(()=>Array.from(document.querySelectorAll('html,.panel,.panel section,.toolbar,.bar,button,#survey,.strip,.controls')).filter(el=>el.scrollWidth>el.clientWidth+1).map(el=>el.id||el.className||el.localName));
     assert.deepEqual(wide,[],tag);
     if(process.env.RENDER) await page.screenshot({path:path.join(process.env.RENDER,'gaps-'+width+'-'+tag+'.png'),fullPage:true});
   }
   const verification=await page.evaluate(pr=>{
    if(pr.length!==primes.length || !pr.every((p,i)=>p===primes[i])) throw Error('Sieve differs from trial division');
    let checks=0;
    for(let q of [7,11,13,17,19]){
     for(let cap of [1000,10000,100000]){
       let a=census(q,cap);
       const indices=pr.map((p,i)=>i).filter(i=>pr[i]-30>q&&pr[i]+30<=cap&&(pr[i]-1)%q===0);
       if(a.centres.join()!=indices.map(i=>pr[i]).join())throw Error('Centres mismatch');
       for(let gap=2;gap<=30;gap+=2){
         for(let direction of [-1,1]){
           const side=direction===-1?'before':'after';
           const found=indices.filter(i=>pr[i+direction]===pr[i]+direction*gap).map(i=>pr[i]);
           const impossible=indices.every(i=>(pr[i]+direction*gap)%q===0);
           if(a[side][gap/2].join()!==found.join())throw Error('Pairs mismatch');
           if(impossible!==(excluded(q,gap)===side)||impossible&&found.length)throw Error('Exclusion mismatch');
           checks++;
         }
       }
     }
    }
    return checks;
   },ref);
   assert.equal(verification,450);
   assert.deepEqual(issues,[]);
   assert.equal(await txt('centre'),'449');
   assert.equal(await loc('answer').isVisible(),false);
   assert.equal(await loc('survey').isVisible(),false);
   await shot('start');
   await choose('before');
   assert.equal(await loc('outcome').getAttribute('data-correct'),'yes');
   assert.match(await txt('before'),/441 = 7 × 63/);
   assert.match(await txt('after'),/180 observed.*449 → 457/);
   assert.match(await txt('scope'),/1,591/);
   assert.equal(await page.locator('#bars button').count(),15);
   await shot('reveal');
   await loc('low').click();
   assert.equal(await txt('centre'),'239');
   assert.match(await txt('after'),/245 = 7 × 35/);
   assert.match(await txt('before'),/345 observed.*233 → 239/);
   await loc('again').click();
   assert.equal(await loc('answer').isVisible(),false);
   await loc('gap').press('ArrowRight');
   assert.equal(await loc('gap').inputValue(),'8');
   await choose('neither');
   assert.equal(await loc('outcome').getAttribute('data-correct'),'no');
   await page.locator('.tabs button').last().click();
   await loc('high').click();
   assert.equal(await loc('gap').inputValue(),'20');
   await loc('limit').selectOption('1000');
   assert.equal(await loc('after').getAttribute('data-status'),'unseen');
   assert.equal(await loc('before').getAttribute('data-status'),'blocked');
   await shot('small');
   await page.locator('#bars button').nth(0).click();
   assert.equal(await loc('gap').inputValue(),'2');
   assert.equal(await page.locator('#bars button[aria-pressed=true]').count(),1);
   await loc('again').click();
   await page.locator('[data-way="neither"]').press('Enter');
   assert.equal(await loc('outcome').getAttribute('data-correct'),'yes');
   await loc('reset').click();
   assert.equal(await loc('answer').isVisible(),false);
   assert.equal(await txt('centre'),'449');
   const series=JSON.parse(require('node:fs').readFileSync(path.join(__dirname,'../evidence/confirmation.json'),'utf8'));
   let chart=0;
   for(const group of ['initial','confirmation']) for(const ring of ['3','5']) for(const rule of ['forecast','consecutive','endpoints','composition']){
     await loc('expTest').selectOption(group);
     await loc('expRing').selectOption(ring);
     await loc('expRule').selectOption(rule);
     const bars=page.locator('#expPlot button');
     const truth=series[group].tables[ring].pool.bins;
     assert.equal(await bars.count(),Object.keys(truth).length);
     const values=await bars.evaluateAll(bs=>bs.map(b=>[b.value,...[b.children[2],b.children[3]].map(c=>Number(c.textContent))]));
     for(const [g,p,o] of values){
       assert.ok(Math.abs(p-truth[g][rule]*100)<.000501);
       assert.ok(Math.abs(o-truth[g].observed*100)<.000501);
       chart++;
     }
   }
   assert.equal(chart,112);
   await page.locator('#expPlot button[value="8"]').press('Enter');
   assert.equal(await txt('raw240'),'-4.505');
   assert.equal(await txt('adjusted240'),'+1.403');
   assert.match(await txt('expRead'),/reverses the sign/);
   await shot('adjustment');
   await loc('expRule').selectOption('consecutive');
   await page.locator('#expPlot button[value="10"]').press('Enter');
   assert.match(await txt('expRead'),/Gap 10/);
   await shot('profile');
   assert.deepEqual(issues,[]);
   console.log('PASS',width,'px, offline, 450 direction checks, 9,592 primes, both predictions, small-sample zero, keyboard, reset.');
   await page.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
