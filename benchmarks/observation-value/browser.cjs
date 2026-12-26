/* Optional browser checks. Pass a Playwright Core path and optional screenshot folder. */
const {chromium}=require(process.argv[2]||'playwright-core');
const assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url');
const saved=require('./data/results.json');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
   const page=await browser.newPage(),errors=[];
   page.on('pageerror',e=>errors.push(e.message));
   page.on('request',req=>{if(!req.url().startsWith('file:'))errors.push(req.url())});
   for(const width of [1040,881,760,390,320]){
     await page.setViewportSize({width,height:900});
     await page.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
     if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'value-'+width+'.png'),fullPage:true});
     const result=await page.evaluate(({controls,gains,sharp})=>{
       const size=()=>{
         if(document.body.scrollWidth>innerWidth)throw Error('Horizontal overflow');
         for(const box of document.querySelectorAll('.card,.row,section,.grid>div,.compare')){
           if(box.scrollWidth>box.clientWidth+1)throw Error('Overflow in '+box.innerText);
         }
       };
       const read=id=>Number($(id).dataset.value);
       const check=(a,b,msg)=>{if(!(Math.abs(a-b)<1e-12))throw Error(msg+' '+[a,b])};
       const val=f=>{const [a,b=1]=f.split('/').map(Number);return a/b};
       size();
       if($('tv').textContent!=='4/63'||$('gap').textContent!=='0')throw Error('Default');
       for(const c of controls){
         document.querySelector('[data-n="'+c.links+'"]').click();
         const p=Math.round(756*val(c.p)),preset=document.querySelector('[data-p="'+p+'"]');
         if(preset)preset.click();
         else{$('mix').value=p;$('mix').dispatchEvent(new Event('input'))}
         size();
         check(read('tv'),val(c.total_variation),'full law');
         check(read('same')-read('cross'),val(c.joint),'pair');
         check(read('gap'),val(c.split_gain),'score');
         check(read('sole'),val(c.split_gain),'sole-hit score');
         check(read('old'),4*(c.links-1)*val(c.sole_interaction),'earlier estimate');
         check(read('perfect'),val(c.perfect_value_complement),'oracle');
         const row=gains[c.links+' links, '+c.p];
         if(row){
           check(read('rule'),val(row.gain),'rule');
           check(read('best'),val(row.optimal_one_report),'one report');
         }
       }
       for(const k of [2,3]){
         document.querySelector('[data-n="'+k+'"]').click();
         for(let p=0;p<=756;p++){
           $('mix').value=p;$('mix').dispatchEvent(new Event('input'));
           const prior=p/756,expected=k===2?(2*prior-1)/4:(7*prior-4)/18;
           check(read('gap'),expected,'formula');
           check(read('sole'),expected,'sole');
           check(read('old'),k===2?expected:(27*prior-16)/72,'predictor');
           check(read('rule'),expected**2/(k===2?2:4),'gain');
           if(read('rule')>read('best')+1e-12||read('best')>read('perfect')+1e-12)throw Error('Value bounds');
           if((read('tv')===0)!==(k===2&&p===378))throw Error('Visibility');
           if((read('best')===0)!==(expected===0))throw Error('Positive value');
           if(p%61===0||p===756)size();
         }
       }
       for(const row of sharp.slice(1,8)){
         $('bits').value=row.first_useful;$('bits').dispatchEvent(new Event('input'));
         for(const back of [-1,0,1]){
           document.querySelector('[data-offset="'+back+'"]').click();size();
           check(read('anon'),back===1?val(row.one_later_anonymous):back===0?val(row.gain):0,'anonymous');
           check(read('named'),back===1?val(row.one_later_labelled):back===0?val(row.gain):0,'labelled');
           check(read('extra'),read('named')-read('anon'),'labels');
         }
       }
       document.querySelector('summary').click();size();
       return controls.length;
     },{controls:saved.exact.controls,gains:saved.gain,sharp:saved.repeats.sharp});
     assert.equal(result,14);assert.deepEqual(errors,[]);console.log('14 saved controls and 1,514 panel + 21 parity settings checked at',width);
   }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
