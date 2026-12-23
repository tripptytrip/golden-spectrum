// Optional tests for the offline demonstration.
const {chromium}=require(process.argv[2]||'playwright-core');
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  const page=await browser.newPage();
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  for(const width of [1080,390,320]){
   await page.setViewportSize({width,height:940});
   await page.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
   assert.equal(await page.textContent('#exact'),(3n**833n).toString());
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'cube'+width+'.png'),fullPage:true});
   if(width===1080)assert(await page.evaluate(()=>data.series.every((s,i)=>s.every((v,e)=>verify(v,e,K).ok && describe(v).profile.join(' · ')===names[i]))));
   for(const [e,h] of [[545,'−3'],[831,'18'],[832,'12'],[833,'18']]){
    await page.getByRole('button',{name:String(e),exact:true}).click();
    assert.equal(await page.textContent('#exact'),(3n**BigInt(e)).toString());
    assert.equal(await page.textContent('#cube .missing'),h);
   }
   for(let i=0;i<9;i++){
    await page.selectOption('#choose',String(i));
    const a=await page.textContent('#formula');
    await page.locator('#slider').press('Home');
    assert.equal(await page.textContent('#exact'),'1');
    assert.equal(await page.textContent('#formula'),a);
    await page.locator('#slider').press('End');
    assert.equal(await page.textContent('#exact'),(3n**833n).toString());
   }
   for(let i=0;i<4;i++){
    await page.locator('#steps button').nth(i).click();
    assert.equal(await page.locator('#flips b.on').count(),i);
    assert((await page.textContent('#equation')).endsWith('= '+3**i));
   }
   await page.locator('summary').click();
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   console.log('Examples, series, path and full integer passed at',width);
  }
  assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
