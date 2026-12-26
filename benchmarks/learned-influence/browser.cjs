/* Optional offline browser check on the public witness and interactive variants. */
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
     if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'influence-'+width+'.png'),fullPage:true});
     await page.evaluate(()=>{
        function size(){
           if(document.documentElement.scrollWidth>innerWidth)throw Error('Page overflow');
           for(const el of document.querySelectorAll('section,.scores,.boards,.tiles,.message,.modes,button,select')){
             if(el.scrollWidth>el.clientWidth+1)throw Error('Overflow '+el.innerText)
           }
        }
        const eq=(a,b)=>{if(a!==b)throw Error('Mismatch '+a+' vs '+b)};
        const check=()=>{
           const rows=score(boards,mode),max=mode==='one'?.00722:.00657;
           for(const r of rows)if(Math.abs(r.actual-r.fit)>max)throw Error(JSON.stringify(r));
        };
        size();
        eq($('winner').textContent,'Button A wins');
        eq(document.querySelector('.scores b').textContent,'0.625');
        $('two').click();
        eq($('winner').textContent,'Button B wins');
        eq(document.querySelectorAll('.scores b')[1].textContent,'0.754');
        for(const m of ['one','two']){
           $(m).click();check();
           for(const btn of document.querySelectorAll('.tiles button')){
              btn.click();check();size();btn.click()
           }
           for(const value of ['only','flat','same','witness']){
              $('preset').value=value;
              $('preset').dispatchEvent(new Event('change'));
              check();size();
           }
           for(let i=0;i<=12;i++){
              $('n').value=i;$('n').dispatchEvent(new Event('input'));
              if(Math.abs(single(m,i/12)-reference(m,i/12))>(m==='one'?.01224:.02623))throw Error('Knot error');
              size();
           }
        }
        for(const s of document.querySelectorAll('summary'))s.click();
        $('reset').click();size();eq($('n').value,'3');eq($('winner').textContent,'Button A wins');
     });
     assert.deepEqual(errors,[]);console.log('Viewer OK at',width);
   }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
