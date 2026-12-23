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
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'chain'+width+'.png')});
   const result=await page.evaluate(()=>{
    const fits=()=>document.documentElement.scrollWidth<=innerWidth;
    if(!fits())return 'first width';
    for(let c=0;c<4;c++){
     if(c===1||c===3)el('sort').click();
     if(c===2)el('reveal').click();
     for(let j=0;j<42;j++){
      el('matrix').querySelectorAll('button')[j].click();
      if(!fits()||el('matrix').querySelectorAll('.mark').length!==2)return 'pair';
     }
     for(let h=0;h<=6;h++){
      el('sizes').children[h].click();
      if(selected!==h||el('read').children.length!==7||!fits())return 'pattern';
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
       if(!el('result').classList.contains('changed')||!fits())return 'flip '+j;
       el('weights').children[j].click();
      }
     }
    }
    return true;
   });
   assert.equal(result,true);
   assert.deepEqual(errors,[]);
   console.log('Every pair, all layer choices and 833 powers passed at',width);
  }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
