const {chromium}=require(process.argv[2]||'playwright-core');
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
  try{
    const p=await browser.newPage(),errors=[];p.on('pageerror',e=>errors.push(e.message));
    p.setDefaultTimeout(4000);
    for(const width of [1050,390,320]){
      await p.setViewportSize({width,height:900});
      await p.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
      assert.equal(await p.innerText('#count'),'44 / 44 tests passed');
      if(process.argv[3])await p.screenshot({path:path.resolve(process.argv[3],'chain-'+width+'.png'),fullPage:true});
      await p.click('#chain button');
      assert.match(await p.innerText('#outcome'),/Unknown/);
      const result=await p.evaluate(()=>{
        let visited=0;
        for(const depth of ['1','2']){
          byId('fit').value=depth;show();
          for(let i=0;i<tests.length;i++){
            byId('board').children[i].click();
            if(word.join()!=tests[i].join()||document.body.scrollWidth>innerWidth)throw Error('Test '+i+' at '+innerWidth);
            visited++;
          }
        }
        return visited;
      });
      assert.equal(result,88);
      assert.deepEqual(errors,[]);
      console.log('Verified at width',width);
    }
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
