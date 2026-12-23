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
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'initial'+width+'.png'),fullPage:true});
   for(let i=0;i<3;i++)await page.click('#advance');
   assert.equal(await page.innerText('#choice'),'Open with Q8');
   await page.click('#right');
   assert.equal(await page.innerText('#choice'),'Open with Q1 or Q5');
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'revealed'+width+'.png'),fullPage:true});
   const counts=await page.evaluate(()=>{
     let trials=0,overflow=0;
     function check(ok){if(!ok)throw Error('Mismatched decision')}
     for(let k=0;k<5;k++){
       $('tabs').children[k].click();
       let options=[null];
       for(let i=1;i<=p.d;i++)for(let j=i+1;j<=p.d;j++)options.push([i,j]);
       for(const pair of options){
         if(pair){
           $('pair').click();$('a').value=pair[0];$('b').value=pair[1];$('b').dispatchEvent(new Event('change'));
         }else $('all').click();
         for(let index=0;index<2;index++){
           $('reset').click();$(index?'right':'left').click();
           let both=menu().filter(i=>p.cost.every(c=>c[i]===Math.min(...menu().map(j=>c[j]))));
           let expected=both.length?both:menu().filter(i=>p.cost[index][i]===Math.min(...menu().map(j=>p.cost[index][j])));
           check(pos===0);
           while(!$('advance').disabled){$('advance').click();check(pos<p.levels.length)}
           check(pos===(both.length?0:p.levels.length-1));
           check(String(render())===String(expected));
           overflow=Math.max(overflow,document.documentElement.scrollWidth-window.innerWidth);
           trials++;
         }
       }
     }
     return {trials,overflow};
   });
   assert.deepEqual(errors,[]);assert.equal(counts.overflow,0);console.log(width,counts)
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
