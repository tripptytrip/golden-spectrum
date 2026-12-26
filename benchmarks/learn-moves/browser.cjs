const {chromium}=require(process.argv[2]||'playwright-core');
const assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
   const p=await browser.newPage(),errors=[];
   p.on('pageerror',e=>errors.push(e.message));
   await p.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
   for(const width of [1040,390,320]){
      await p.setViewportSize({width,height:900});
      if(process.argv[3])await p.screenshot({path:path.resolve(process.argv[3],'moves-'+width+'.png'),fullPage:true});
      const result=await p.evaluate(()=>{
         const size=()=>{if(document.body.scrollWidth>innerWidth)throw Error('Horizontal overflow')};
         size();
         const initial=$('choices').innerText;
         $('next').click();if($('ratio').textContent!=='53 / 47')throw Error('Next');
         $('prev').click();if($('ratio').textContent!=='54 / 46')throw Error('Back');
         let cases=0;
         for(const name of ['old','new','low','neutral']){
            $('series').value=name;
            for(let i=0;i<data[name].length;i++){
               init(i);size();
               if($('grid').children.length!==100)throw Error('Missing cells');
               $('finish').click();
               if(draw().join()!==run.last.join())throw Error('Final state');
               size();cases++;
            }
         }
         for(const b of $('budget').options){$('budget').value=b.value;evidence();size()}
         $('budget').value='240000';evidence();$('series').value='old';init(1);
         return [cases,initial];
      });
      assert.equal(result[0],60);assert.match(result[1],/-7.449/);assert.match(result[1],/-3.283/);assert.match(result[1],/\+1.768/);
      assert.deepEqual(errors,[]);console.log('60 replays checked at',width);
   }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
