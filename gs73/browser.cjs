// Optional interactive regression check. Supply a Playwright Core path and screenshot directory.
const {chromium}=require(process.argv[2]||'playwright-core');
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  const page=await browser.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message));page.setDefaultTimeout(4000);
  for(const width of [1080,390,320]){
   await page.setViewportSize({width,height:925});
   await page.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
   assert.deepEqual(errors,[]);
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'study'+width+'.png'),fullPage:true});
   const result=await page.evaluate(()=>{
    function check(cond){if(!cond)throw Error('Control check')}
    let tries=0,overflow=0;
    function audit(){overflow=Math.max(overflow,document.documentElement.scrollWidth-window.innerWidth)}
    const choose=i=>$('board').querySelectorAll('button')[i-1].click();
    choose(2);check($('headline').textContent.includes('early'));
    $('undo').click();choose(3);choose(2);check($('result').textContent.includes('order 4'));
    $('restart').click();check(+$('left').textContent===4);
    for(let i=0;i<4;i++){
     $('tabs').children[i].click();audit();
     for(let t=0;t<12;t++){
      if(t)$('shuffle').click();
      $('best').click();audit();
      const want=[2,3,4,2][i];
      check(+$('cuts').textContent===want && +$('left').textContent===1);
      check($('board').querySelectorAll('.removed').length===want);
      check($('result').textContent.includes(i===3?'at least 4':'order '+(want+2)));
      $('undo').click();check(+$('cuts').textContent===want-1);
      $('restart').click();audit();tries++;
     }
    }
    $('reveal').click();check($('compare').querySelectorAll('.change').length===4);audit();
    $('reveal').click();check($('compare').querySelectorAll('.yes').length===8);
    $('extra').value=19;$('extra').oninput();audit();
    check($('family').textContent.includes('80 and 100'));
    $('partial').click();check(index===3);
    return [tries,overflow];
   });
   assert.deepEqual(errors,[]);console.log(width,result);assert.deepEqual(result,[48,0]);
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
