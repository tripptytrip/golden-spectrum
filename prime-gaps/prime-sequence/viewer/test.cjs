'use strict';
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright');
const file=path.resolve(process.argv[2]||path.join(__dirname,'standalone.html'));
const study=JSON.parse(fs.readFileSync(path.join(__dirname,'../../prime-question/evidence/diagnostics.json'),'utf8')).example;
function prime(n){
 for(let q=2;q*q<=n;q++)if(n%q===0)return false;
 return n>1;
}
const truths=study.centres.map((p,i)=>{
 assert.ok(prime(p)&&prime(p+42));
 const offsets=Array.from({length:41},(_,j)=>j+1).filter(x=>prime(p+x));
 assert.deepEqual(offsets,study.interiors[i]);
 return [12,38].map(x=>Number(offsets.includes(x)));
});
assert.deepEqual(truths,[[0,0],[1,1],[1,0],[0,1]]);
const probe=JSON.parse(fs.readFileSync(path.join(__dirname,'../evidence/probe.json'),'utf8'));
const route=probe.routing;
assert.equal(probe.four_mixed_partitions['1'],239);
assert.equal(probe.route_stats.learned.strict_optimal,238);
assert.equal(probe.route_stats.two.strict_optimal,239);
assert.deepEqual(route.trees.learned,['+20',['+12','Stop','Stop'],['+6','Stop','Stop']]);
const routeRecords=route.centres.map((p,i)=>{
 assert.ok(prime(p)&&prime(p+42));
 const all=route.names.map(name=>Number(prime(p+Number(name))));
 assert.deepEqual(all,route.x[i]);
 for(const k of ['+8','+26','+30'])assert.equal(all[route.names.indexOf(k)],0);
 return {p,row:['+6','+12','+20'].map(k=>all[route.names.indexOf(k)]),id:route.y[i]};
}).sort((a,b)=>a.id-b.id);
for(const fixed of [[0],[1],[2],[0,1],[0,2],[1,2]]){
 const groups=new Map();
 for(const {row,id} of routeRecords){
  const key=fixed.map(k=>row[k]).join('');
  if(!groups.has(key))groups.set(key,[0,0]);
  groups.get(key)[id]++;
 }
 assert.equal([...groups.values()].reduce((s,a)=>s+Math.max(...a),0),fixed.length===1&&fixed[0]===2?2:3);
}
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  for(const width of [1240,390,320]){
   const page=await browser.newPage({viewport:{width,height:910},offline:true,hasTouch:width<500});
   const issues=[];
   page.on('pageerror',e=>issues.push(e.message));
   page.on('request',r=>{if(!r.url().startsWith('file:'))issues.push(r.url())});
   await page.addInitScript(()=>{window.draws=[.01,.99];Math.random=()=>window.draws.shift()??.01});
   page.setDefaultTimeout(3500);
   await page.goto(pathToFileURL(file).href);
   const id=n=>page.locator('#'+n);
   const txt=n=>id(n).textContent();
   const play=async n=>width<500?id(n).tap():id(n).click();
   async function shot(tag){
    const wide=await page.evaluate(()=>[...document.querySelectorAll('html,section,.box,.profile,.breakrow,.score,button,summary,details[open]')].filter(z=>z.scrollWidth>z.clientWidth+1).map(z=>z.id||z.className||z.localName));
    assert.deepEqual(wide,[],tag);
    if(process.env.RENDER){
     fs.mkdirSync(process.env.RENDER,{recursive:true});
     await page.screenshot({path:path.join(process.env.RENDER,'sequence-'+width+'-'+tag+'.png'),fullPage:true});
    }
   }
   assert.deepEqual(await page.evaluate(()=>centres),study.centres);
   assert.deepEqual(await page.evaluate(()=>replies),truths);
   assert.equal(await txt('prob0'),'50%');
   assert.equal(await txt('spent'),'0.00 spent');
   await shot('opening');
   for(const summary of await page.locator('summary').all())await summary.press('Enter');
   assert.equal(await page.locator('details[open]').count(),3);
   const picks=await page.evaluate(()=>data.picks);
   assert.equal(picks.length,3);
   assert.ok(picks.every(v=>typeof v==='string'&&v.length));
   assert.deepEqual(await page.locator('#comparison .breakrow:not(.head) span:last-child').allTextContents(),picks);
   await shot('guide');
   await play('gauge');
   assert.equal(await txt('prob0'),'20%');
   await play('check38');
   assert.equal(await txt('prob0'),'20%');
   assert.equal(await txt('spent'),'0.16 spent');
   await shot('conflict');
   await play('check12');
   assert.equal(await txt('prob0'),'100%');
   await play('differ');
   assert.equal(await txt('verdict'),'Incorrect');
   assert.equal(await txt('score'),'Score −0.24');
   assert.equal(await page.locator('#tools button:disabled').count(),3);
   await shot('finish');
   await play('again');
   assert.equal(await txt('spent'),'0.00 spent');
   await play('check12');
   assert.equal(await txt('prob0'),'50%');
   await play('restart');
   assert.equal(await txt('spent'),'0.00 spent');
   // Closed forms use integer hundredths. Exercise every prefix in every order,
   // including all reversals of the simulated gauge and both final decisions.
   const count=await page.evaluate(({truths,starts})=>{
    const q=s=>document.querySelector(s);
    const text=s=>q(s).textContent;
    const n=s=>Math.round(100*parseFloat(s.replace('−','-')));
    const click=s=>q(s).click();
    const assertEq=(actual,expected,where)=>{
     if(actual!==expected)throw Error(where+' expected '+expected+', got '+actual);
    };
    const sequences=[];
    function extend(prior){
     sequences.push(prior);
     for(let a=0;a<3;a++)if(!prior.includes(a))extend([...prior,a]);
    }
    extend([]);
    let count=0;
    for(const [k,c] of [8,24,32].entries())for(const [i,row] of truths.entries()){
     const target=Number(row[0]!==row[1]);
     for(const wrong of [0,1])for(const seq of sequences)for(const guess of [0,1]){
      window.draws=[(i+.5)/4,wrong?.8:.79999];
      click('[data-rate="'+k+'"]');
      for(const a of seq){
       const sel='#tools [data-action="'+a+'"]';
       click(sel);
       assertEq(q(sel).disabled,true,sel);
       click(sel);
       assertEq(text(sel+' span'),a<2?(row[a]?'prime':'composite'):((target^wrong)?'They differ':'They match'),sel);
      }
      const used=seq.length,report=Number(seq.includes(2)),exact=used-report;
      const probA=exact===2?(1-target)*100:report?((target^wrong)?20:80):50;
      assertEq(text('#prob0'),probA+'%','A');
      assertEq(text('#prob1'),(100-probA)+'%','B');
      const spent=c*used;
      assertEq(n(text('#spent')),spent,'spent');
      const stop=Math.max(probA,100-probA)-spent;
      assertEq(document.querySelectorAll('#scoreboard [data-action]').length,4-used,'choices');
      const values=[];
      for(const r of document.querySelectorAll('#scoreboard [data-action]')){
       const a=+r.dataset.action;
       const now=a===-1?stop:a===2?Math.max(stop,80-spent)-c:exact===1?100-spent-c:stop-c;
       const both=100-spent-c*(2-exact+Number(a===2));
       const withGauge=80-spent-c*(1+Number(a!==2));
       const best=a===-1?stop:Math.max(now,both,report?-Infinity:withGauge);
       assertEq(n(r.children[1].textContent),now,'answer directly');
       assertEq(n(r.children[2].textContent),best,'later');
       values.push([best,r.classList.contains('top')]);
      }
      const high=Math.max(...values.map(v=>v[0]));
      for(const [v,wins] of values)assertEq(wins,v===high,'winner');
      click(guess?'#differ':'#match');
      assertEq(text('#verdict'),guess===target?'Correct':'Incorrect','verdict');
      assertEq(n(text('#score').slice(6)),100*Number(guess===target)-spent,'result');
      assertEq(text('.profile.reveal span'),starts[i].toLocaleString('en-GB'),'row');
      count++;
     }
    }
    return count;
   },{truths,starts:study.centres});
   assert.equal(count,768);
   await page.evaluate(()=>{window.draws=[.38,.59]});
   await play('exercise2');
   assert.equal(await id('routeReport').isHidden(),true);
   assert.equal(await id('tools').isHidden(),true);
   assert.equal(await id('routeTools').isVisible(),true);
   assert.deepEqual(await page.evaluate(()=>centres),routeRecords.map(v=>v.p));
   assert.deepEqual(await page.evaluate(()=>replies),routeRecords.map(v=>v.row));
   await page.locator('#guide summary').press('Enter');
   const winner=()=>page.locator('#scoreboard .top span:first-child').allTextContents();
   assert.deepEqual(await winner(),['Check +20']);
   await shot('routing');
   await play('route20');
   assert.equal(await txt('prob0'),'50%');
   assert.deepEqual(await winner(),['Check +6']);
   await play('route6');
   assert.equal(await txt('prob0'),'100%');
   await play('match');
   assert.equal(await txt('score'),'Score 0.84');
   assert.equal(await id('routeReport').isVisible(),true);
   await shot('route-prime');
   await play('again');
   assert.equal(await txt('spent'),'0.00 spent');
   await play('route20');
   assert.equal(await txt('prob0'),'50%');
   assert.deepEqual(await winner(),['Check +12']);
   await play('route12');
   assert.equal(await txt('prob1'),'100%');
   await play('differ');
   assert.equal(await txt('score'),'Score 0.84');
   await shot('route-composite');
   const paths=await page.evaluate(records=>{
    const q=s=>document.querySelector(s);
    const click=s=>q(s).click();
    const text=s=>q(s).textContent;
    const eq=(actual,expected,where)=>{
     if(actual!==expected)throw Error(where+' expected '+expected+', got '+actual);
    };
    let count=0;
    function check(seq){
     for(const [i,{p,row,id}] of records.entries())for(const guess of [0,1]){
      window.draws=[(i+.5)/4];
      click('#restart');
      eq(q('#routeReport').hidden,true,'hidden results');
      for(const a of seq){
       const sel='#routeTools [data-action="'+a+'"]';
       click(sel);
       click(sel);
       eq(text(sel+' span'),row[a]?'prime':'composite','route reply');
      }
      const possible=records.filter(r=>seq.every(k=>r.row[k]===row[k]));
      for(const t of [0,1]){
       const prob=possible.filter(r=>r.id===t).length/possible.length;
       eq(text('#prob'+t),Math.round(100*prob)+'%','route posterior');
      }
      if(seq.length===0){
       eq(text('#scoreboard .top span:first-child'),'Check +20','opening');
       eq(text('#scoreboard .top span:last-child'),'0.84','optimal');
      }
      if(seq.length===1&&seq[0]===2){
       eq(text('#scoreboard .top span:first-child'),row[2]?'Check +6':'Check +12','second');
      }
      click(guess?'#differ':'#match');
      eq(text('#verdict'),guess===id?'Correct':'Incorrect','route verdict');
      eq(text('.profile.reveal span'),p.toLocaleString('en-GB'),'revealed row');
      eq(text('#score'),'Score '+(Number(guess===id)-.08*seq.length).toFixed(2).replace('-','−'),'route score');
      eq(q('.paths article.live').id,row[2]?'primePath':'compositePath','active path');
      eq(q('#routeReport').hidden,false,'visible results');
      count++;
     }
     for(let a=0;a<3;a++)if(!seq.includes(a))check([...seq,a]);
    }
    check([]);
    return count;
   },routeRecords);
   assert.equal(paths,128);
   await play('exercise1');
   assert.equal(await id('routeReport').isHidden(),true);
   assert.equal(await id('routeTools').isHidden(),true);
   assert.equal(await id('tools').isVisible(),true);
   assert.equal(await txt('spent'),'0.00 spent');
   assert.deepEqual(await page.evaluate(()=>centres),study.centres);
   await page.locator('[data-rate="2"]').click();
   assert.deepEqual(await winner(),['Answer now']);
   assert.deepEqual(issues,[]);
   console.log('Offline '+width+'px passed '+count+' gauge decisions plus '+paths+' routing decisions.');
   await page.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
