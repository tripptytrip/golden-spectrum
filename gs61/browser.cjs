// Optional browser test. Playwright Core path and screenshot directory are optional.
const {chromium}=require(process.argv[2]||'playwright-core');
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  const page=await b.newPage();
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  for(const width of [1080,390,320]){
   await page.setViewportSize({width,height:920});
   await page.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
   const bars=page.locator('.bar');
   assert.equal(await bars.count(),18);
   assert.equal(await page.textContent('#ratio'),'103.7720%');
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'case'+width+'.png')});
   for(let i=0;i<18;i++){
    await bars.nth(i).click();
    assert.equal(parseFloat(await page.textContent('#ratio'))>100,i===0);
   }
   await page.click('#reset');
   assert.equal(await page.textContent('#upper'),'50.743');
   assert.equal(await page.textContent('#lower'),'51.672');
   for(let i=0;i<4;i++){
    await page.selectOption('#case',String(i));
    for(let n=0;n<25;n++){
     await page.evaluate(n=>{const x=document.querySelector('#slider');x.value=n;x.dispatchEvent(new Event('input'))},n);
     const l=Number(await page.textContent('#lower')),u=Number(await page.textContent('#upper'));
     assert(l>=49&&l<=56&&u>=49&&u<=56);
     if(n===12)assert(l>51.4&&u<51);
     if(n===0||n===24)assert(l<u);
     assert.equal((await page.textContent('#verdict')).startsWith('Impossible'),l>u);
    }
   }
   await page.click('#reset');
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
   assert.deepEqual(errors,[]);
   console.log('18 patterns and 100 settings passed at',width,'pixels');
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
