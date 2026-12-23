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
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'gap'+width+'.png')});
   const result=await page.evaluate(()=>{
    const fits=()=>document.documentElement.scrollWidth<=innerWidth;
    for(let i=0;i<4;i++){
     el('tabs').children[i].click();const c=data.cases[i];
     if(!fits())return 'width for tab '+i;
     for(let d=0;d<=sum(c.G);d++){
      el('digits').children[d].click();
      if(!fits()||!el('digits').children[d].classList.contains('selected'))return 'selection';
      if(c.digits[d]&&sum(c.digits[d])!==d)return 'free sum';
      if(c.requests[d]&&sum(c.requests[d])-c.g!==d)return 'fixed sum';
     }
    }
    for(const [n,table] of Object.entries(data.fresh)){
     el('size').value=n;fresh(true);
     for(const [g,G] of Object.entries(table)){
      el('gap').value=g;fresh(false);
      if(!fits()||el('gapout').textContent!==g||sum(G)+Number(g)!==n*(+n+1)/4)return 'size '+n;
     }
    }
    for(let g=1;g<=5;g++)for(const b of data.bases)for(let e=0;e<=10;e++){
      el('pg').value=g;el('base').value=b;el('steps').value=e;arithmetic();
      if(!fits()|| +el('depth').textContent!==Number(g===3)+(b===3?e:0))return 'depth';
    }
    return true;
   });
   assert.equal(result,true);
   assert.deepEqual(errors,[]);
   console.log('All digits, sizes and arithmetic controls passed at',width);
  }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
