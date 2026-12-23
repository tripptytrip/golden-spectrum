// Optional check with Chrome and Playwright Core.
const {chromium}=require(process.argv[2]||'playwright-core');
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  const page=await browser.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message));page.setDefaultTimeout(4000);
  for(const width of [1080,390,320]){
   await page.setViewportSize({width,height:900});
   await page.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);

   assert.deepEqual(errors,[]);
   await page.click('#finish');
   assert.match(await page.innerText('#situation'),/Identified A in 3 answers. 7 compatible reports/);
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'gs77_'+width+'.png'),fullPage:true});
   await page.click('#reset');
   await page.click('#modes button:nth-child(6)');
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'pairs_'+width+'.png'),fullPage:true});
   await page.click('#modes button:nth-child(2)');
   await page.click('#step');
   assert.match(await page.innerText('#situation'),/31 reports across 7 conditions. Ask question 5 next/);
   const result=await page.evaluate(()=>{
     let trials=0,total=0,overflow=0;
     function check(z){if(!z)throw Error("Policy replay failed")}
     for(let k=0;k<6;k++){
       $('modes').children[k].click();
       check(active===k);
       if(k===5){
         check(!$('pairs').hidden);
         for(let p=0;p<36;p++){
           $('whichpair').selectedIndex=p;check(compare());
         }
       }
       for(let i=0;i<70;i++){
         $('report').selectedIndex=i;
         $('report').dispatchEvent(new Event('change'));
         check(idx===i && !step);
         for(;;){
           const state=render();
           check(state.correct && state.done===(state.n===1));
           if(state.done)break;
           $('step').click();total++;
           check(step<=9);
         }
         overflow=Math.max(overflow,document.documentElement.scrollWidth-innerWidth);
         trials++;
       }
     }
     return {trials,total,overflow}
   });
   assert.deepEqual(result,{trials:420,total:1939,overflow:0});
   assert.deepEqual(errors,[]);
   console.log(width,result);
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
