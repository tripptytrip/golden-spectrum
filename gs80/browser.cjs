const {chromium}=require(process.argv[2]||'playwright-core');
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  const page=await browser.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message));page.setDefaultTimeout(4000);
  for(const width of [1100,390,320]){
   await page.setViewportSize({width,height:950});
   await page.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
   assert.deepEqual(errors,[]);
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'start'+width+'.png'),fullPage:true});
   await page.click('#step');
   assert.equal(await page.innerText('#request'),'One safe group');
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'answer'+width+'.png'),fullPage:true});
   const n=await page.evaluate(()=>{
    const check=(b)=>{if(!b)throw Error('Bad state '+[mode,$('which').selectedIndex,log.length,$('request').textContent])};
    let n=0;
    for(let m=0;m<4;m++){
     $(ids[m]).click();
     for(let a=0;a<(m===3?4:3);a++){
      for(let distract=0;distract<=(m<2?1:0);distract++){
       $('which').selectedIndex=a;$('which').dispatchEvent(new Event('change'));
       if(distract)$('junk').click();
       let length=0;
       while(action&&length<12){
        check(document.body.scrollWidth<=innerWidth);
        $('step').click();length++;
       }
       check(length===[[1,1,1],[2,1,2],[1,1,1],[6,5,10,10]][m][a]);
       check(!!solution.invalid===(a===3));
       if(m===2)check(log[0].v===[24,80,72][a]);
       if(a<3){
        check(allowed.includes(a));
        if(m>0)check(allowed.length===1);
        check(Array.from($('chosen').querySelectorAll('.pill'),e=>e.textContent).join('')===(a===1?'24681012':'1246810'));
       }
       check(document.body.scrollWidth<=innerWidth);n++;
       $('reset').click();check(log.length===0)
      }
     }
    }
    return n
   });
   console.log('Width',width,'scenarios',n);
   assert.deepEqual(errors,[]);
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
