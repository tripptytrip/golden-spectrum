// Optional tests for the offline display. Pass a Playwright Core path and screenshot folder if desired.
const {chromium}=require(process.argv[2]||'playwright-core');
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  const page=await b.newPage();
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  for(const width of [1080,390,320]){
   await page.setViewportSize({width,height:945});
   await page.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
   assert.equal(await page.textContent('#decimal'),(3n**833n).toString());
   assert.equal(await page.textContent('#add'),'0 + 2 + 4 + 0 = 6');
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'depth'+width+'.png')});
   if(width===1080){
    assert.equal(await page.evaluate(()=>data.d.filter((s,e)=>verify(Array.from(s,c=>parseInt(c,16)),e).ok).length),834);
   }
   await page.click('#minus');
   assert.equal(await page.textContent('#decimal'),(3n**832n).toString());
   await page.click('#plus');
   await page.click('.focus button:last-child');
   assert.equal(await page.inputValue('#col'),'399');
   assert.equal(await page.textContent('#add'),'0 + 0 + 4 + 8 = 12');
   await page.fill('#col','55');
   await page.click('#next');
   assert.equal(await page.inputValue('#col'),'56');
   await page.locator('#grid').click({position:{x:29,y:16}});
   assert.equal(await page.inputValue('#col'),'0');
   await page.fill('#e','254');
   assert.equal(await page.textContent('#decimal'),(3n**254n).toString());
   for(const e of [0,1,111,512,831,832,833]){
    await page.evaluate(n=>{const x=document.querySelector('#slider');x.value=n;x.dispatchEvent(new Event('input'))},e);
    assert.equal(await page.textContent('#decimal'),(3n**BigInt(e)).toString());
    assert.equal(await page.textContent('#check'),'✓ Exact match');
    assert((await page.textContent('#rows')).split('\n').every(s=>/^[01]{400}$/.test(s)));
   }
   await page.click('.sets button:first-child');
   assert.equal(await page.textContent('#decimal'),'1');
   await page.click('.sets button:last-child');
   for(const s of await page.locator('summary').all())await s.click();
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
   assert.deepEqual(errors,[]);
   console.log('Integer checks and controls passed at',width,'pixels');
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
