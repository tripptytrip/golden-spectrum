// Optional checks. Pass the path to playwright-core and a screenshot folder.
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
   let result=await page.evaluate(()=>{
    let count=0,steps=0,overflow=0;
    function check(){overflow=Math.max(overflow,document.documentElement.scrollWidth-window.innerWidth)}
    for(const b of $('cases').children){
     b.click();
     for(const type of ['position','tick']){
      $(type).click();check();const s=samples[choice],d=type==='tick'?s.exact:s.coarse;
      if($('result').classList.contains('warn')!==(d>0))throw Error('rounding');
      if(type==='tick' && !$('result').textContent.includes('is '+s.value+' modulo'))throw Error('actual output');
      count++;
     }
    }
    for(const b of $('dims').children){
     b.click();check();
     const s=grids[g];if(+$('rank').textContent!==s.d-2)throw Error('rank');
     $('ii').value=s.hits.length-1;$('jj').value=s.hits.length-1;draw();
     if(!$('cell').textContent.includes('Term '+(2*s.hits.at(-1))+' is '+s.cells.at(-1).at(-1)))throw Error('cell');
     check();
    }
    for(let i=0;i<13;i++){
     $('orbit').value=i;$('orbit').onchange();
     for(let j=0;j<21;j++){
      $('shift').value=j;$('shift').oninput();check();
      if($('cycles').querySelectorAll('.zero').length!==1||$('cycles').children[(21-j)%21].textContent!=='0')throw Error('phase');
      steps++
     }
    }
    return [count,steps,overflow]
   });
   assert.deepEqual(errors,[]);console.log(width,result);assert.deepEqual(result,[8,273,0]);
   await page.locator('#heat').click({position:{x:2,y:2}});
   assert.match(await page.locator('#cell').innerText(),/Term 0 is 0/);
  }
 }finally{await browser.close()}
})().catch(e=>{ console.error(e);process.exit(1) })
