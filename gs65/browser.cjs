// Optional, for the offline demonstration only.
const {chromium}=require(process.argv[2]||'playwright-core');
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  const page=await browser.newPage();
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.setDefaultTimeout(3000);
  for(const width of [1080,390,320]){
   await page.setViewportSize({width,height:920});
   await page.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
   assert.deepEqual(errors,[]);
   assert.equal(await page.textContent('#pTotal'),'68');
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'hierarchy'+width+'.png')});
   assert(await page.evaluate(()=>{
     let possible=0;
     for(let m=0;m<128;m++){
       const s=data.F.filter((w,i)=>!i||(m>>(i-1)&1)),t=solve(s);
       showCut(s);
       if(t.ok){possible++;if(count(t.free)+count(s)!==68)return false}
       else if(m!==127)return false;
     }
     return possible===127 && get('answer').dataset.missing==='yes';
   }));
   await page.locator('#alone').click();await page.getByRole('button',{name:'5',exact:true}).click();
   assert((await page.textContent('#answer')).startsWith('The selected weights total 8.'));
   for(const [key,total] of [['repeat','68'],['larger','72'],['16','68']]){
     await page.selectOption('#version',key);
     assert.equal(await page.textContent('#mTotal'),total)
   }
   for(const size of [8,12,16,20,32,64,128,256]){
     await page.locator('#sizes').getByRole('button',{name:String(size),exact:true}).click();
     await page.locator('#next').click();
     assert(await page.evaluate((size)=>{
       if(n!==size || document.documentElement.scrollWidth>innerWidth)return false;
       for(let j=0;j<n-1;j++)if(count(b.rows.map((r,i)=>r[j]==='+'?b.w[i]:-b.w[i]))!==0)return false;
       column(n-1);
       return get('pTotal').textContent===format(n*(n+1)/4) && get('mTotal').textContent===get('pTotal').textContent;
     },size));
   }
   await page.locator('#step').press('End');
   assert((await page.textContent('#power')).includes((3n**48n).toLocaleString('en-GB')));
   assert.deepEqual(errors,[]);
   console.log('All cuts, all sizes, comparison panels and powers passed at width',width);
  }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
