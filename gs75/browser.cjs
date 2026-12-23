// Optional replay with Playwright Core and Chrome.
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
   for(const id of ['proof','play','whole']){
    await page.click('[data-tab="'+id+'"]');
    if(id==='play')await page.click('#end');
    if(id==='whole')await page.click('#bad');
    if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],id+width+'.png'),fullPage:true});
   }
   const result=await page.evaluate(()=>{
    function check(x){if(!x)throw Error('Control or incidence check')}
    let overflow=0;
    function audit(){overflow=Math.max(overflow,document.documentElement.scrollWidth-window.innerWidth)}
    tab('proof');audit();
    const buttons=[...$('clues').querySelectorAll('button')];
    check(buttons.length===20);
    for(const b of buttons){
     b.click();audit();check(+document.querySelector('#result .big').textContent===data.drop[b.dataset.cell].count);
     b.click();check(!omitted)
    }
    tab('whole');
    for(const id of ['good','bad','clear']){$(id).click();audit()}
    pick(tests);audit();check($('tracks').innerText.includes('13 / 13'));
    tab('play');trial(false);
    const initial=history.length;
    for(let n=0;n<=initial;n++){show(n);audit()}
    $('back').click();$('next').click();$('start').click();
    $('hard').click();check(history.length===54);$('end').click();audit();
    $('base').click();check(history.length===49);
    let seed=75;
    Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
    const counts=[];
    for(let n=0;n<500;n++){trial(true);counts.push(history.length)}
    return {overflow,initial,shuffles:counts.length,min:Math.min(...counts),max:Math.max(...counts)}
   });
   assert.equal(result.overflow,0);assert.deepEqual(errors,[]);
   console.log(width,JSON.stringify(result))
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
