/* Optional offline browser check of all 245 reachable histories. */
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
     if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'sequence-'+width+'.png'),fullPage:true});
     await page.evaluate((width)=>{
       function size(){
         if(document.documentElement.scrollWidth>innerWidth)throw Error('Overflow');
         for(const el of document.querySelectorAll('section,.box,.row,.result,.bar,.metrics,.actions,.stone,button')){
           if(el.scrollWidth>el.clientWidth+1)throw Error('Overflow in '+el.innerText);
         }
       }
       const eq=(a,b)=>{if(a!==b)throw Error('Mismatch '+a+' vs '+b)};
       size();
       eq(action,2);
       for(let i=0;i<4;i++){
         document.querySelector('[data-id="'+i+'"]').click();
         for(let j=0;j<i+2;j++){
           if(action===-1)throw Error('Stopped early');
           $('next').click();size();
         }
         eq(action,-1);
         eq($('cost').textContent,(1-.05*(i+2)).toFixed(2));
         $('undo').click();eq(steps.length,i+1);
         $('reset').click();eq(steps.length,0);
       }
       for(const b of document.querySelectorAll('[data-mode],[data-k]')){b.click();size()}
       for(const s of document.querySelectorAll('summary'))s.click();
       for(let i=0;i<4;i++){
         $('colours').children[i].click();size();eq(steps[0][1],i);
         $('undo').click();
       }
       eq($('scores').querySelector('span').textContent,'84.32%');
       if(width===1040){
         let count=0;
         function walk(z,j,sign){
           const a=predict(z);eq(a.next,j);count++;
           if(j<0){eq(a.sign,sign);return 0}
           let length=1;
           for(let r=0;r<4;r++){
             let h=z.slice();h[j]=r;
             let code=fit.check.code[j][r];
             length+=walk(h,fit.check.child[j][code>>1],sign*(1-2*(code%2)))/4;
           }
           if(Math.abs(length-sum(a.last))>=0.018)throw Error('Length error');
           return length;
         }
         eq(walk(empty(),fit.check.start,1),2.875);
         eq(count,245);
       }
     },width);
     assert.deepEqual(errors,[]);console.log('Viewer OK at',width);
   }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
