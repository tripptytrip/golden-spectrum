/* Optional visual and functional check of the offline viewer. */
const {chromium}=require(process.argv[2]||'playwright-core');
const assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
   const page=await browser.newPage(),errors=[];
   page.on('pageerror',e=>errors.push(e.message));
   page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())});
   for(const width of [1040,700,390,320]){
     await page.setViewportSize({width,height:900});
     await page.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
     if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'delayed-'+width+'.png'),fullPage:true});
     await page.evaluate(()=>{
       function size(){
         if(document.documentElement.scrollWidth>innerWidth)throw Error('Overflow');
         for(const el of document.querySelectorAll('section,.story,.line,.outcome,.stats>div,table')){
           if(el.scrollWidth>el.clientWidth+1)throw Error('Overflow in '+el.innerText);
         }
       }
       const eq=(a,b)=>{if(a!==b)throw Error('Mismatch '+a+' vs '+b)};
       eq($('chosen').textContent,'100%');
       eq(document.querySelectorAll('.line b')[2].textContent,'99.979%');
       size();
       for(const law of ['route','equal']){
         document.querySelector('[data-law="'+law+'"]').click();
         const win=law==='route'?'100%':'62.5%',other=law==='route'?'75%':'56.25%';
         for(let i=0;i<3;i++){
           document.querySelector('[data-first="'+i+'"]').click();size();
           eq($('fixed').textContent,other);eq($('fitted').textContent,win);
           eq($('chosen').textContent,i===1?win:other);
           eq(document.querySelectorAll('.pick').length,law==='equal'&&i!==1?8:4);
         }
       }
       for(const n of Array.from($('n').options)){
         $('n').value=n.value;
         for(const d of Array.from($('depth').options)){
           $('depth').value=d.value;$('depth').dispatchEvent(new Event('change'));size();
           eq(document.querySelectorAll('.line b')[2].textContent,pct(evidence.scores[n.value+'/'+d.value][2],3));
         }
       }
       let factors=[1];
       for(let n=2;n<=20;n++){
         factors=Array.from({length:n},(_,k)=>(factors[k-1]||0)+(factors[k]||0));
         $('N').value=n;$('N').dispatchEvent(new Event('input'));
         for(let h=1;h<=n;h++){
           $('H').value=h;$('H').dispatchEvent(new Event('input'));
           eq($('ratio').textContent,factors[h-1].toLocaleString('en-GB')+'×');
         }
       }
       for(const s of document.querySelectorAll('summary'))s.click();
       size();
     });
     assert.deepEqual(errors,[]);console.log('6 choices, 21 calibration settings, 209 bounds checked at',width);
   }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
