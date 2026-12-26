const {chromium}=require(process.argv[2]||'playwright-core');
const assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
   const p=await browser.newPage(),errors=[];
   p.on('pageerror',e=>errors.push(e.message));
   await p.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
   for(const width of [1060,390,320]){
      await p.setViewportSize({width,height:900});
      if(process.argv[3])await p.screenshot({path:path.resolve(process.argv[3],'learn-'+width+'.png'),fullPage:true});
      const check=await p.evaluate(()=>{
         function fits(){if(document.body.scrollWidth>innerWidth)throw Error('Horizontal overflow')}
         let counts=[0,0,0,0];
         for(const [j,t] of ['15000','1500'].entries()){
            $('step').value=t;
            for(let i=0;i<20;i++){
              $('seed').value=String(i);
              const [g,c]=paint();
              if(!c.z&&!c.r)counts[2*j]++;
              if(!g.z&&!g.r)counts[2*j+1]++;
              if($('global').children.length!==100)throw Error('Missing links');
              fits();
              $('toggle').click();
              if($('local').children.length!==200)throw Error('Missing buttons');
              fits();$('toggle').click();
            }
         }
         for(let j=0;j<3;j++)for(let k=0;k<4;k++){
            $('model').value=String(j);$('history').value=String(k);$('shuffle').click();
            if(later()!==[0,100,[100,51,51,2][k]][j])throw Error('Incorrect follow-up');
            fits();
         }
         $('history').value='1';$('seed').value='0';$('step').value='15000';later();paint();
         return counts;
      });
      assert.deepEqual(check,[20,0,1,0]);assert.deepEqual(errors,[]);
      console.log('Checked all saved comparisons and follow-up histories at width',width);
   }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
