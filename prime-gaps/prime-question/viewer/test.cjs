'use strict';
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright');
const file=path.resolve(process.argv[2]||path.join(__dirname,'standalone.html'));
const offsets=Array.from({length:20},(_,j)=>2*(j+1));
const probes=Array.from({length:49},(_,j)=>2*j-48).filter(Boolean);
const small=[2,3,5,7,11,13,17,19,23,29,31];
const pass=n=>small.every(q=>n%q!==0);
function prime(n){
 for(let q=2;q*q<=n;q++)if(n%q===0)return false;
 return n>1;
}
const challenge=JSON.parse(fs.readFileSync(path.join(__dirname,'../../prime-selection/evidence/challenge.json'),'utf8')).example;
const centres=challenge.centres;
const interiors=centres.map(p=>offsets.filter(t=>prime(p+t)));
const possible=offsets.filter(t=>pass(centres[0]+t));
assert.deepEqual(interiors,[[],[4,10,30]]);
assert.deepEqual(possible,[4,10,22,24,30,34]);
for(const [k,p] of centres.entries()){
 assert.ok(prime(p)&&prime(p+42));
 assert.deepEqual(probes.filter(t=>prime(p+t)),challenge.prime_offsets[k]);
 assert.deepEqual(probes.filter(t=>pass(p+t)),probes.filter(t=>pass(centres[0]+t)));
}
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  for(const width of [1240,390,320]){
   const page=await browser.newPage({viewport:{width,height:910},offline:true,hasTouch:width<500});
   const issues=[];
   page.on('pageerror',e=>issues.push(e.message));
   page.on('request',r=>{if(!r.url().startsWith('file:'))issues.push(r.url())});
   await page.addInitScript(()=>{window.draw=.1;Math.random=()=>window.draw});
   page.setDefaultTimeout(3500);
   await page.goto(pathToFileURL(file).href);
   const id=n=>page.locator('#'+n);
   const txt=n=>id(n).textContent();
   const play=n=>page.locator('#checks button[value="'+n+'"]');
   async function shot(tag){
    const wide=await page.evaluate(()=>[...document.querySelectorAll('html,section,#cases,.record,.actions,button,summary,.rate,details[open]')].filter(z=>z.scrollWidth>z.clientWidth+1).map(z=>z.id||z.className||z.localName));
    assert.deepEqual(wide,[],tag);
    if(process.env.RENDER){
     fs.mkdirSync(process.env.RENDER,{recursive:true});
     await page.screenshot({path:path.join(process.env.RENDER,'question-'+width+'-'+tag+'.png'),fullPage:true});
    }
   }
   const data=await page.evaluate(()=>data);
   assert.deepEqual(data.centres,centres);
   assert.deepEqual(data.offsets,offsets);
   assert.deepEqual(data.interiors,interiors);
   assert.deepEqual(data.possible,possible);
   assert.equal(data.scores.length,20);
   for(const v of data.scores)assert.ok(v>=0&&v<=1);
   for(const mode of ['point','blind'])assert.ok(possible.includes(data[mode]));
   assert.equal(await page.locator('#checks button').count(),20);
   assert.equal(await page.locator('#checks button.pass').count(),6);
   assert.equal(await page.locator('#cases .prime').count(),3);
   for(const p of centres){
    assert.ok((await txt('cases')).includes(p.toLocaleString('en-GB')));
    assert.ok((await txt('cases')).includes((p+42).toLocaleString('en-GB')));
   }
   await shot('start');
   await play(4).press('Enter');
   assert.equal(await txt('verdict'),'Identified pair A.');
   assert.equal(await page.locator('#checks button:disabled').count(),20);
   assert.ok(!(await id('model').isVisible()));
   if(data.counts&&data.choices?.known){
    assert.equal(await id('history').isVisible(),true);
    assert.deepEqual(await page.locator('#counts strong').allTextContents(),data.counts.map(x=>x+' of 7'));
    assert.match(await txt('comparisonCounts'),/5 of the seven/);
   }
   await shot('point');
   await id('blind').click();
   assert.equal(await txt('verdict'),'Both explanations still fit.');
   assert.equal(await page.locator('#checks button:disabled').count(),20);
   await shot('contrast');
   await page.evaluate(()=>{window.draw=.95});
   await id('restart').click();
   assert.equal(await id('history').isVisible(),false);
   if(width<500)await play(10).tap();else await play(10).click();
   assert.equal(await txt('verdict'),'There is a prime inside.');
   await id('point').click();
   assert.equal(await txt('verdict'),'Identified pair B.');
   await id('restart').click();await play(2).click();
   assert.equal(await txt('verdict'),'Both pairs still fit.');
   assert.match(await txt('reason'),/already ruled out/);
   await id('restart').click();await id('model').click();
   assert.match(await txt('status'),new RegExp('\\+'+data.point+' ·'));
   await id('blind').click();await id('restart').click();await id('model').click();
   assert.match(await txt('status'),new RegExp('\\+'+data.blind+' ·'));
   assert.equal(await txt('badge'),'0 checks left');
   for(const item of await page.locator('summary').all())await item.click();
   assert.equal(await page.locator('#rates .rate').count(),6);
   assert.ok((await page.locator('#rates .fav').textContent()).startsWith('+'+data.blind));
   assert.equal(await page.locator('#clues .strip span').count(),96);
   const words=await page.locator('#clues .strip').evaluateAll(rows=>rows.map(r=>Array.from(r.children,s=>s.className)));
   for(let k=0;k<2;k++)assert.deepEqual(words[k],probes.map(t=>pass(centres[k]+t)?'pass':''));
   await shot('scores');
   const trials=await page.evaluate(()=>{
    const out=[];
    const id=n=>document.getElementById(n);
    for(const k of [0,1])for(const o of data.offsets){
     window.draw=k===0?.1:.9;
     id('point').click();
     id('restart').click();
     document.querySelector('#checks button[value="'+o+'"]').click();
     const point=id('verdict').textContent,bit=id('status').textContent;
     id('blind').click();
     document.querySelector('#checks button[value="4"]').click();
     out.push({k,o,point,bit,blind:id('verdict').textContent,after:id('status').textContent});
    }
    return out;
   });
   for(const {k,o,point,bit,blind,after} of trials){
    const hit=interiors[k].includes(o);
    assert.equal(point,interiors[1].includes(o)?'Identified pair '+(k?'B':'A')+'.':'Both pairs still fit.');
    assert.equal(bit,'Your pick · +'+o+' · '+(hit?'Prime':'Composite'));
    assert.equal(blind,hit?'There is a prime inside.':'Both explanations still fit.');
    assert.equal(bit,after);
   }
   assert.deepEqual(issues,[]);
   for(let i=0;i<4;i++){
     await page.evaluate(i=>{window.draw=(i+.5)/4;document.getElementById('jointReset').click()},i);
     const first=i%2?'38':'12';
     await id('joint'+first).click();
     assert.equal(await page.locator('#jointGrid .out').count(),2);
     assert.match(await txt('jointNote'),/50–50/);
     await id(i%2?'joint12':'joint38').click();
     assert.equal(await page.locator('#jointGrid .out').count(),3);
     assert.match(await txt('jointNote'),i<2?/first explanation/:/second explanation/);
   }
   await shot('joint');
   assert.deepEqual(issues,[]);
   console.log('PASS',width,'px, 80 outcomes, one-check lock, both policies, 96 mask cells, reset, keyboard, pointer and offline.');
   await page.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
