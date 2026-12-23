// Optional downstream browser test. First argument is a Playwright Core installation.
const {chromium}=require(process.argv[2]||'playwright-core');
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  const page=await b.newPage();
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  for(const width of [1080,390,320]){
   await page.setViewportSize({width,height:950});
   await page.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
   assert.equal(await page.locator('.cut').count(),7);
   assert.equal(await page.locator('option').count(),12);
   assert.equal(await page.textContent('#added'),'1248');
   for(let i=0;i<7;i++){
    await page.locator('.cut').nth(i).click();
    assert.deepEqual(await page.locator('#balance b').allTextContents(),['18','18']);
   }
   for(let i=0;i<12;i++){
    await page.selectOption('#choose',String(i));
    assert.equal(await page.locator('.cells i.active').count(),28);
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   }
   await page.click('#current');
   assert.equal(await page.textContent('#added'),'1248');
   await page.click('#next');
   assert.equal(await page.textContent('#added'),'4678');
   assert.deepEqual((await page.locator('.digit:not(.gap)').allTextContents()).map(Number),[0,4,6,7,8,10,11,12,13,14,15,17,18,19,21,25]);
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'balance'+width+'.png'),fullPage:true});
   console.log('All seven balances and 12 choices passed at',width);
  }
  assert.deepEqual(errors,[]);
 }finally{await b.close()}
})().catch(err=>{console.error(err); process.exitCode=1});
