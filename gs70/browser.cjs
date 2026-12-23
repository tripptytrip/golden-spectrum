// Optional checks for the offline demonstration.
const {chromium}=require(process.argv[2]||'playwright-core');
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  const page=await browser.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message));page.setDefaultTimeout(3000);
  for(const width of [1080,390,320]){
   await page.setViewportSize({width,height:930});
   await page.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
   assert.deepEqual(errors,[]);
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'clock'+width+'.png'),fullPage:true});
   const result=await page.evaluate(()=>{
    const fits=()=>document.documentElement.scrollWidth<=innerWidth;
    for(const [p,T,v] of data.bent){
      el('prime').value=p;
      change(false);
      if(paint()!==0||!fits())return 'flat '+p;
      change(true);
      const r=paint();
      if(!fits()||!r||(p===4951&&r!==3*257))return 'bend '+p;
    }
    for(const p of Object.keys(data.folds)){
      el('watch').value=p;
      for(gap=0;gap<5;gap++){
        if(!fold()||!fits())return 'gap '+p+' '+gap;
      }
    }
    for(let i=0;i<2;i++){
      batch(i);
      for(let j=0;j<data.trials[i].length;j++){
        el('cases').children[j].click();
        if(!fits())return 'trial '+j;
      }
    }
    return true;
   });
   assert.equal(result,true);
   assert.deepEqual(errors,[]);
   console.log('80 squares, 1000 gaps and 71 trials passed at',width);
  }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
