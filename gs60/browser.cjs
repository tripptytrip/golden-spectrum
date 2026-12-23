// Optional browser checks. Supply Playwright Core's path and a screenshot directory if desired.
const {chromium}=require(process.argv[2]||'playwright-core');
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  const p=await b.newPage();
  const errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  for(const width of [1080,390,320]){
   await p.setViewportSize({width,height:920});
   await p.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
   assert.equal(await p.textContent('#value'),'Depth 15');
   if(process.argv[3])await p.screenshot({path:path.resolve(process.argv[3],'width'+width+'.png')});
   for(const [k,d] of [['two',5],['none',0],['special',831],['invalid',-1],['best',15]]){
    await p.click('#'+k);
    assert.equal(await p.textContent('#value'),d<0?'Duplicate group':'Depth '+d);
    if(d>=0){
     assert.equal(await p.textContent('#digits'),(3n**BigInt(d)).toString());
     await p.evaluate(()=>document.getElementById('more').open=true);
     assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),width);
    }
   }
   await p.fill('#row','273');await p.fill('#col','183');
   assert.equal(await p.textContent('#value'),'Depth 15');
   await p.click('#map',{position:{x:1,y:1}});
   assert(Number(await p.inputValue('#row'))<=2);
   await p.click('#mix');
   await p.click('#all');
   assert.equal(await p.locator('#board .alt').count(),399);
   await p.click('#reset');
   assert.equal(await p.locator('#board .alt').count(),0);
   assert.equal(await p.textContent('#ways'),(2n**399n).toString());
   assert.deepEqual(errors,[]);
   console.log('Passed at',width,'pixels');
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
