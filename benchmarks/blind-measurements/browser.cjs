const {chromium}=require(process.argv[2]||'playwright-core');
const assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
   const p=await browser.newPage(),errors=[];
   p.on('pageerror',e=>errors.push(e.message));
   await p.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
   for(const width of [1024,390,320]){
      await p.setViewportSize({width,height:920});
      if(process.argv[3])await p.screenshot({path:path.resolve(process.argv[3],'blind-'+width+'.png'),fullPage:true});
      const ok=await p.evaluate(()=>{
         for(const v of ['8','16','36','64','100']){
            el('size').value=v;el('size').onchange();
            for(let s=0;s<3;s++){
               el('net').click();el('new').click();
               if(chosen.length!==n/2+1||chosen.some(i=>classes[i]===0))throw Error('Wrong coverage');
               if(document.body.scrollWidth>innerWidth)throw Error('Overflow');
               el('marginal').click();let before=chosen.join();el('regroup').click();
               if(chosen.join()!==before||!chosen.includes(hit))throw Error('Control leak');
               if(document.body.scrollWidth>innerWidth)throw Error('Overflow');
            }
         }
         el('net').click();
         return scores;
      });
      assert.deepEqual(ok,[[-7.217058,-3.001138],[-7.023515,-2.875034],[-6.510131,-2.651267],[-6.895407,-2.877615],[-4.435201,-2.360426]]);
      assert.deepEqual(errors,[]);console.log('Checked at width',width);
   }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
