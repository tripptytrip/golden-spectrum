const {chromium}=require(process.argv[2]||'playwright-core');
const assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url');
const fs=require('node:fs');
(async()=>{
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
try {
 const p=await browser.newPage(),err=[];
 p.on('pageerror',e=>err.push(e.message));p.setDefaultTimeout(3000);
 const cases=JSON.parse(fs.readFileSync(path.join(__dirname,'data/large.json'),'utf8'));
 const small=fs.readFileSync(path.join(__dirname,'data/small.csv'),'utf8').trim().split('\n').slice(1).map(r=>{
   const [a,b]=r.split(',');return {counts:a.split(' ').map(Number),proposed:[+b]};
 });
 for(const width of [1040,390,320]){
  await p.setViewportSize({width,height:970});await p.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
  if(process.argv[3])await p.screenshot({path:path.resolve(process.argv[3],'joint-'+width+'.png'),fullPage:true});
  assert.match(await p.innerText('#price'),/^31 pairs/);
  if(width===1040)assert.equal(await p.evaluate(c=>c.every(x=>rank(x.counts).best===x.proposed[0]),cases.concat(small)),true);
  await p.click('#equal');assert.match(await p.innerText('#price'),/^99 pairs/);
  await p.fill('#weights','6 1');await p.click('#run');assert.match(await p.innerText('#price'),/^Check/);
  await p.click('#tiny');await p.click('#next');await p.click('#reveal');
  for(const w of ['hard','odd','even','rare']){
   await p.selectOption('#world',w);
   const r=await p.evaluate(()=>{
    let trial=JSON.stringify(rows.map(r=>[...r]));
    for(const m of ['fixed','moving']){
     el(m).click();
     if(JSON.stringify(rows.map(r=>[...r]))!==trial)throw Error('batch changed');
     for(let i=0;i<29;i++){
       el('strip').children[i].click();
       const get=s=>document.querySelectorAll('#grid .'+s).length;
       if(get('seen')+get('found')!==51||get('found')!==readings[i]||get('missed')+get('found')!==rows[i].size)throw Error('bad observation');
       if(document.body.scrollWidth>innerWidth)throw Error('overflow');
     }
    }
    return true;
   }); assert.equal(r,true);
  }
  assert.deepEqual(err,[]);console.log('Checked at width',width);
 }
}finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
