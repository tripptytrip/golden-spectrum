// Optional browser checks. Pass the path to playwright-core and a screenshot directory.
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
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'test'+width+'.png'),fullPage:true});
   let result=await page.evaluate(()=>{
    let known=0,off=0,read=0,overflow=0;
    for(let sample=0;sample<2;sample++){
     $('sample').value=String(sample);$('sample').onchange();
     for(const b of $('bases').children){
      b.click();
      for(let i=0;i<6;i++){
       $('prime').value=String(i);$('prime').onchange();
       for(let h=0;h<4;h++){
        $('lines').querySelectorAll('button')[h].click();
        if(![1,3].includes($('lookup').querySelectorAll('.hl').length))throw Error('table');
        overflow=Math.max(overflow,document.documentElement.scrollWidth-window.innerWidth);
       }
       $('show').click();
       if($('truth').hidden)throw Error('hidden');
       known+=+$('truth').textContent.includes('All five match');
       off+=+($('rough').textContent!==$('seen').textContent);
       if($('fine').textContent!==$('seen').textContent)throw Error('position');
       read++;
      }
     }
    }
    $('dim').value='25';$('dim').oninput();
    return [known,off,read,overflow,$('bound').textContent]
   });
   assert.deepEqual(errors,[]);
   console.log(width,result);assert.deepEqual(result,[48,13,84,0,'25 directions · 51 fixed readings'])
  }
 }finally{await browser.close()}
})().catch(e=>{ console.error(e);process.exit(1) })
