// Optional check with Chrome and Playwright Core.
const {chromium}=require(process.argv[2]||'playwright-core');
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  const page=await browser.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message));page.setDefaultTimeout(4000);
  for(const width of [1080,390,320]){
   await page.setViewportSize({width,height:900});
   await page.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
   assert.deepEqual(errors,[]);
   for(const id of ['rig','study','limit']){
    await page.click('[data-view="'+id+'"]');
    if(id==='rig')await page.click('#step');
    if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],id+width+'.png'),fullPage:true});
   }
   const result=await page.evaluate(()=>{
    function check(x){if(!x)throw Error('Replay mismatch')}
    let overflow=0,trials=0,questions=0;
    function audit(){overflow=Math.max(overflow,document.documentElement.scrollWidth-window.innerWidth)}
    function visit(id){document.querySelector('[data-view="'+id+'"]').click();audit()}
    visit('limit');$('first').click();audit();$('second').click();audit();
    visit('study');
    for(const k of ['all',...Object.keys(data.costs)]){
      $('panel').value=k;compare();audit();check(document.querySelectorAll('.entry').length===7)
    }
    visit('rig');
    for(let i=0;i<3;i++)for(let f=-1;f<6;f++)for(let g=-1;g<6;g++){
     if(f===g&&f>=0)continue;
     $('truth').value=i;$('flip').value=f;$('gap').value=g;prepare();
     while(!$('step').disabled)$('step').click();
     check(document.querySelector('#reading .big').textContent===labels[i]);
     audit();trials++;questions+=at;$('back').click();$('all').click();$('start').click()
    }
    return {trials,questions,overflow}
   });
   assert.deepEqual(result,{trials:129,questions:484,overflow:0});assert.deepEqual(errors,[]);
   console.log(width,JSON.stringify(result))
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
