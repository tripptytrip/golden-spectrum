// Optional offline checks, with Playwright Core and Chrome.
const { chromium }=require('playwright-core');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  for(const width of [1366,910,768,390,320]){
   const p=await b.newPage({viewport:{width,height:900},offline:true});
   const errors=[];
   p.on("pageerror",e=>errors.push(String(e)));
   await p.goto(pathToFileURL(__dirname+'/explore.html').href);
   await p.evaluate(()=>document.fonts.ready);
   if(process.env.GRAB)await p.screenshot({path:process.env.GRAB+'/viewer'+width+'.png',fullPage:width===390});
   const measured=await p.evaluate(()=>{
    function check(condition){if(!condition)throw new Error('Failed display check')}
    check([...document.fonts].every(f=>f.status==='loaded'));
    for(let item of $('examples').children){
     item.click(); check($('result').innerText.includes('512 of 512'));
     for(let i=1;i<=512;i++){
      $('group').value=i;
      $('group').dispatchEvent(new Event('input'));
      const choices=[...document.querySelectorAll('#board .choice.yes')].map(t=>t.innerText);
      check(choices.length===4&&choices[2]===choices[3]);
     }
     $('same').click();check($('caption').innerText.includes('agree'));
     $('differ').click();check($('caption').innerText.includes('differ'));
    }
    for(let i=0;i<21;i++)for(let j=i;j<21;j++){
     $('left').value=i;$('right').value=j;
     $('right').dispatchEvent(new Event('change'));
     let k=$('axes').querySelectorAll('.diff').length/2;
     check(document.querySelectorAll('#axes span').length===20);
     const common=512*(1+2*(-.5)**k)/3;
     check($('distance').innerText.endsWith(' '+common));
    }
    for(const c of [1,0,1]){
     $('switch').children[c].click();
     check($('unchanged').innerText==='210 / 210');
     check($('three').innerText===String(60+c));
     check($('size').innerText===(c?'177,147':'59,049'));
     check(edit.every(([i,a])=>a===orig[0][i]));
    }
    return document.documentElement.scrollWidth;
   });
   assert.deepEqual(errors,[]);assert.equal(measured,width);
   console.log('Passed at '+width+' px');await p.close();
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
