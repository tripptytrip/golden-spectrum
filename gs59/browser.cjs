// Optional browser checks. Pass the path to Playwright Core and optionally a screenshot directory.
const {chromium}=require(process.argv[2]||'playwright-core'), assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),path=require('node:path');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  const p=await browser.newPage();
  const errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  for(const width of [1050,390,340]){
   await p.setViewportSize({width,height:900});
   await p.goto(pathToFileURL(path.resolve(__dirname,'explore.html')).href);
   assert.equal((await p.textContent('#number')).length,245);
   if(process.argv[3])await p.screenshot({path:path.resolve(process.argv[3],'width'+width+'.png')});
   for(const [id,n] of [['joinA',360],['joinB',360],['joinA',438],['both',512],['both',360]]){
    await p.click('#'+id);
    assert.equal((await p.textContent('#number')),(3n**BigInt(n)).toString());
   }
   for(const d of [5,9]){
    await p.selectOption('#size',String(d));
    for(let i=1;i<=d+1;i++){
     await p.locator('#rows').fill(String(i));
     assert.match(await p.textContent('#rank'),new RegExp('Rank '+(i-1)+' of '+d));
     assert.equal(await p.locator('#success').isVisible(),i===d+1);
    }
    const want=d===5?['factor of 3.','no factors']:['factor of 3.','factor of 9.','missing.','Two entries','no factors'];
    for(let i=0;i<want.length;i++){
     await p.selectOption('#panel',String(i));
     assert.ok((await p.textContent('#answer')).includes(want[i]));
     assert.equal(await p.locator('#signs div').count(),d*d);
     assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    }
   }
   await p.locator('#samples').fill('3');
   assert.match(await p.textContent('#prob'),/0.00001/);
   await p.locator('#samples').fill('13');
   assert.match(await p.textContent('#prob'),/99.999/);
  }
  assert.deepEqual(errors,[]);
  console.log('All seven targets, rank steps, links and sampling controls passed at three widths.');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
