// Optional Chrome check. Supply a Playwright Core path and a screenshot directory.
const {chromium}=require(process.argv[2]||'playwright-core');
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  const page=await browser.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message));page.setDefaultTimeout(4000);
  for(const width of [1080,390,320]){
   await page.setViewportSize({width,height:940});
   await page.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
   assert.deepEqual(errors,[]);
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'study'+width+'.png'),fullPage:true});
   const result=await page.evaluate(()=>{
    function check(cond){if(!cond)throw Error('Control or incidence check')}
    let overflow=0,pairs=0;
    function audit(){overflow=Math.max(overflow,document.documentElement.scrollWidth-window.innerWidth)}
    const click=i=>$('diagram').querySelector('[data-id="'+i+'"]').onclick();
    const endpoints=()=>[...$('diagram').querySelectorAll('g')].filter(g=>g.querySelector('circle:last-of-type').getAttribute('fill')!=='#fffefa').map(g=>+g.dataset.id);
    for(let j=0;j<13;j++){
     check(line(j).length===4);
     for(let i=0;i<13;i++)check(yes(i,j)===(dot(P[i],H[j])===0));
    }
    for(const id of ['wrap','hole','infty','gap']){$(id).click();audit()}
    check($('matrix').children.length===169 && active===12);
    $('toggle').click();$('coords').click();audit();
    check($('matrix').children.length===196 && !$('math').hidden);
    for(let i=0;i<13;i++)for(let j=i+1;j<13;j++){
     $('matrix').querySelector('[aria-label="Point '+name(i)+'"]').click();
     click(j);audit();
     check(active>=0&&yes(i,active)&&yes(j,active));
     check(JSON.stringify(endpoints())===JSON.stringify(line(active)));
     pairs++;
    }
    for(let i=0;i<13;i++){
     $('matrix').querySelector('[aria-label="Test '+(i+1)+'"]').click();audit();
     check(active===i&&$('matrix').querySelectorAll('.focus.yes').length===4);
    }
    const s=$('sample').innerHTML;$('two').click();audit();
    check($('sample').innerHTML===s&&$('status').textContent.includes('B + C'));
    $('one').click();$('gap').click();audit();
    return [pairs,overflow];
   });
   assert.deepEqual(errors,[]);console.log(width,result);assert.deepEqual(result,[78,0]);
   if(process.argv[3]&&width===1080)await page.screenshot({path:path.resolve(process.argv[3],'repaired.png'),fullPage:true});
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
