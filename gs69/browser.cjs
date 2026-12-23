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
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'lift'+width+'.png'),fullPage:true});
   const result=await page.evaluate(()=>{
    const fits=()=>document.documentElement.scrollWidth<=innerWidth;
    if(!fits())return 'first width';
    for(let i=0;i<399;i++){
     show(i);
     if(el('count').textContent!=='402 of 402 agree'||el('dots').children.length!==402)return 'equation '+i;
     if(i%30===0||i===398){
      for(let j=0;j<3;j++){
       el('equation').querySelectorAll('button')[j].click();
       if(!el('dots').querySelector('.err')||!fits())return 'equation reversal '+i;
       el('equation').querySelectorAll('button')[j].click();
      }
     }
    }
    for(let i=0;i<=832;i++){
     choose(i);
     if(el('result').classList.contains('changed')||level!==i)return 'depth '+i;
     if(i%100===0||i===832){
      el('raw').parentElement.open=true;
      if(!fits())return 'exact integers';
      for(let j=0;j<4;j++){
       el('weights').children[j].click();
       if(i===832&&!el('result').querySelector('h2').textContent.startsWith('0 '))return 'last flip';
       if(!el('result').classList.contains('changed')||!fits())return 'flip '+j;
       el('weights').children[j].click();
      }
     }
    }
    return true;
   });
   assert.equal(result,true);
   assert.deepEqual(errors,[]);
   console.log('All 399 equations and 833 powers passed at',width);
  }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
