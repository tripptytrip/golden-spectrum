// Optional checks for the offline presentation.
const {chromium}=require('playwright-core'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  for(let width of [1366,868,768,390,320]){
   const p=await b.newPage({viewport:{width,height:940},offline:true});
   const errors=[];p.on('pageerror',e=>errors.push(String(e)));
   await p.goto(pathToFileURL(__dirname+'/explore.html').href);
   await p.evaluate(()=>document.fonts.ready);
   if(process.env.GRAB)await p.screenshot({path:process.env.GRAB+'/study'+width+'.png',fullPage:width===390||width===1366});
   const seen=await p.evaluate(()=>{
    const check=b=>{if(!b)throw new Error('Display check failed at '+innerWidth)};
    const fit=()=>check(document.documentElement.scrollWidth===innerWidth);
    check([...document.fonts].every(f=>f.status==='loaded'));fit();
    document.querySelectorAll('details').forEach(el=>el.open=true);fit();
    for(const i of seq(3)){
      buttons('shape')[i].click();
      check($('total').innerText===fmt([2187,81,729][i]));fit();
      $('colour').click();
      check($('total').innerText===fmt([3,81,9][i]));fit();
    }
    let matches=0;
    for(const [a,b,c,e,p] of data.certs){
      [a,b,c].forEach((v,i)=>buttons('seed'+i)[v].click());
      check(+$('last').innerText===e&&e===(b+c-a+3)%3);
      check($('prime').textContent===fmt(p));fit();
      if(!$('positive').classList.contains('fail'))matches++;
    }
    check(matches===9);
    $('missing').click();check($('prime').textContent==='425,821,969');
    $('example').click();check($('prime').textContent==='450,811');
    for(let strict of [false,true]){
      if($('strict').checked!==strict)$('strict').click();
      for(let i of seq(3)){
        buttons('stage')[i].click();
        check($('squares').children.length===336);
        check($('squares').querySelectorAll('.l1').length===[68,strict?332:292,336][i]);
        if(i===1)check($('product').textContent.includes(strict?'16':'3,606,947,894,919,168'));
        fit();
      }
    }
    return document.documentElement.scrollWidth;
   });
   assert.equal(seen,width);assert.deepEqual(errors,[]);
   console.log('Offline controls passed at '+width+' px');await p.close();
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
