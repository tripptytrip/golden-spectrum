'use strict';
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const assert = require('node:assert/strict');
const {chromium} = require('playwright');
const file = path.resolve(process.argv[2] || path.join(__dirname,'standalone.html'));
(async()=>{
 const browser = await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  for(const width of [1240,390,320]){
   const page=await browser.newPage({viewport:{width,height:920},offline:true,hasTouch:width<500});
   const issues=[];
   page.on('pageerror',err=>issues.push(err.message));
   page.on('request',req=>{if(!req.url().startsWith('file:'))issues.push(req.url())});
   page.setDefaultTimeout(3200);
   await page.goto(pathToFileURL(file).href);
   const id=n=>page.locator('#'+n);
   const txt=n=>id(n).textContent();
   const set=async(n,k)=>id(n).evaluate((el,k)=>{el.value=k;el.dispatchEvent(new Event('input'))},k);
   const shoot=async tag=>{
    const wide=await page.evaluate(()=>[...document.querySelectorAll('html,.panel,section,button,#read,#slice,#map,#work')].filter(el=>el.scrollWidth>el.clientWidth+1).map(el=>el.id||el.localName));
    assert.deepEqual(wide,[],tag);
    if(process.env.RENDER){
     fs.mkdirSync(process.env.RENDER,{recursive:true});
     await page.screenshot({path:path.join(process.env.RENDER,'selection-'+width+'-'+tag+'.png'),fullPage:true});
    }
   };
   const raw=await page.evaluate(()=>data);
   assert.equal(raw.offsets.length,48);
   assert.deepEqual(raw.offsets,Array.from({length:49},(_,n)=>2*n-48).filter(v=>v!==0));
   assert.equal(await txt('id'),'A');
   assert.equal(await txt('d'),'+42');
   assert.equal(await txt('tag'),'Held out');
   assert.equal(await id('answer').isVisible(),false);
   assert.equal(await page.locator('#ticks .held').count(),48-2*raw.train.length);
   await shoot('start');
   const probe=page.locator('#pick');
   const box=await probe.boundingBox();
   const point={x:box.width*30.5/49,y:box.height*10.5/49};
   if(width<500)await probe.tap({position:point});else await probe.click({position:point});
   assert.equal(await txt('d'),'+28');
   assert.equal(await txt('j'),'+12');
   await id('distance').press('ArrowRight');
   assert.equal(await txt('d'),'+30');
   await id('position').press('ArrowLeft');
   assert.equal(await txt('j'),'+10');
   await id('left').click();await id('back').click();
   assert.equal(await txt('decision'),'Blocked by 3');
   await id('show').check();
   assert.match(await txt('decision'),/^(Marked|Unmarked)$/);
   await id('forward').click();await id('right').click();
   assert.equal(await txt('d'),'+30');
   assert.equal(await txt('j'),'+10');
   await set('position',raw.offsets.indexOf(30));
   assert.equal(await txt('decision'),'Second prime');
   await id('draw').click();
   assert.notEqual(await txt('id'),'A');
   await id('reset').click();
   let checked=0;
   for(const cat of ['A','B','C']){
    await page.locator('[data-cat="'+cat+'"]').click();
    assert.equal(await txt('id'),cat);
    assert.equal(await id('ask').isVisible(),true);
    const count=await page.evaluate(cat=>{
     const cells=[...document.querySelectorAll('#pixels rect')];
     let count=0;
     for(const [ri,d0] of data.offsets.entries()){
      for(const [ci,j0] of data.offsets.entries()){
       if(d0===j0)continue;
       const cell=cells[count++];
       const color=d0%3&&(d0+j0)%3===0?'#1a4045':tint(data.marks[cat][ri][ci]);
       if(+cell.getAttribute('x')!==245+5*j0-4.5||+cell.getAttribute('y')!==245-5*d0-4.5||cell.getAttribute('fill')!==color)throw Error('Incorrect cell '+d0+'/'+j0);
      }
     }
     return count;
    },cat);
    assert.equal(count,2256);
    checked+=count;
    for(const dist of raw.offsets){
     await set('distance',raw.offsets.indexOf(dist));
     assert.equal(await txt('tag'),raw.train.includes(Math.abs(dist))?'Training':'Held out');
     const probe=dist%3===0&&dist!==12?12:dist===4?10:4;
     await set('position',raw.offsets.indexOf(probe));
     if((dist+probe)%3!==0||dist%3===0){
      const value=raw.marks[cat][raw.offsets.indexOf(dist)][raw.offsets.indexOf(probe)];
      assert.equal(await txt('decision'),value?'Marked':'Unmarked');
     }
    }
    await set('distance',raw.offsets.indexOf(42));
    await set('position',raw.offsets.indexOf(12));
    const kind=raw.kinds[cat];
    const guess=k=>page.locator('[data-guess="'+k+'"]');
    await guess(kind==='between'?'random':'between').click();
    assert.equal(await id('status').getAttribute('data-correct'),'no');
    await id('hide').click();
    await guess(kind).press('Enter');
    assert.equal(await id('status').getAttribute('data-correct'),'yes');
    assert.ok((await txt('status')).includes(raw.names[cat]));
    assert.equal((await id('boundary').getAttribute('d')).length>0,kind!=='random');
    const result=await txt('auditText');
    const support=path.join(__dirname,'../evidence/support.json');
    {
     const {tp,fp,fn,tn}=JSON.parse(fs.readFileSync(support,'utf8')).counts.held.network[cat];
     const expected=kind==='random'?('marked '+fp+' of '+(tn+fp)):('marked '+tp+' of '+(tp+fn)+' positions in the rule and '+fp+' of '+(fp+tn));
     assert.ok(result.includes(expected),result);
    }
    await shoot(cat);
    await set('distance',raw.offsets.indexOf(-2));
    if(kind!=='random')assert.match(await txt('inside'),/no interior position/);
    await id('try42').click();
    assert.equal(await txt('d'),'+42');
    assert.equal(await txt('j'),'+12');
   }
   assert.match(await txt('progress'),/3 correct/);
   assert.equal(await id('firstStrip').getAttribute('aria-label'),await id('secondStrip').getAttribute('aria-label'));
   assert.equal(await page.locator('.rawbits .actual').count(),0);
   await id('showActual').press('Enter');
   assert.equal(await page.locator('#secondStrip .actual').count(),3);
   assert.match(await txt('actualAnswer'),/15,539/);
   await shoot('twins');
   await id('showActual').click();
   await id('next').click();
   assert.equal(await txt('d'),'+42');
   assert.equal(await id('answer').isVisible(),false);
   assert.deepEqual(issues,[]);
   console.log('PASS',width,'px offline,',checked,'cells, training and held-out rows, masked clues, both guesses, reset, keyboard and pointer.');
   await page.close();
  }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
