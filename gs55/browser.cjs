// Optional offline checks in Chrome using Playwright Core.
const {chromium}=require('playwright-core'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),fs=require('node:fs/promises');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  for(let width of [1366,868,768,390,320]){
   const p=await b.newPage({viewport:{width,height:940},offline:true});
   const errors=[];p.on('pageerror',e=>errors.push(String(e)));
   await p.goto(pathToFileURL(__dirname+'/explore.html').href);
   await p.evaluate(()=>document.fonts.ready);
   if(process.env.GRAB)await p.screenshot({path:process.env.GRAB+'/shot'+width+'.png',fullPage:width===390||width===1366});
   const seen=await p.evaluate(all=>{
    const check=b=>{if(!b)throw new Error('Display check failed')};
    check([...document.fonts].every(f=>f.status==='loaded'));
    check($('prime').innerText==='13,688,299');
    for(let i of seq(27)){
     const [a,b,c,e,p]=corners[i];
     [a,b,c].forEach((v,j)=>$('choices'+j).children[v].click());
     check($('solution').innerText===String((b+c-a+3)%3));
     check($('prime').innerText===fmt(p));
    }
    $('next').click();check(state===0);$('reset').click();check(state===5);
    for(let d of [8,10]){
     $('gchoose').querySelector('[data-d="'+d+'"]').click();
     check(dots.length===2**(d-1));
     for(let i of (all?seq(n):[0,1,n-1])){
      $('ref').value=i;$('ref').dispatchEvent(new Event('input'));
      const actual=seq(n).filter(j=>j!==i&&earliest[j]>m);
      const expected=[...seq(d-1).map(k=>i^(1<<k)),i^(n-1)];
      check(actual.length===d&&expected.every(j=>actual.includes(j)));
     }
     $('none').click();check(+$('count').innerText===n-1);
     $('half').click();check(+$('count').innerText>=d);
     $('all').click();check(+$('count').innerText===d);
     $('wchoose').querySelector('[data-d="'+d+'"]').click();
     check(primes[d].length===3**d&&new Set(primes[d]).size===3**d);
     for(let i of seq(d)){
      $('a').children[i].click();$('b').children[d-i-1].click();
      check($('coverage').innerText.includes(n+' / '+n+' choices'));
     }
     $('random').click();$('original').click();check($('coverage').innerText.includes(n+' / '+n+' choices'));
    }
    check($('pa').innerText==='3,331'&&$('pb').innerText==='5,869'&&$('pc').innerText==='20,235,421');
    return document.documentElement.scrollWidth;
   },width===1366);
   assert.equal(seen,width);assert.deepEqual(errors,[]);
   if(width===1366)for(let d of [8,10]){
    await p.locator('#wchoose [data-d="'+d+'"]').click();
    const waiter=p.waitForEvent('download');await p.locator('#download').click();
    const dl=await waiter,txt=await fs.readFile(await dl.path(),'utf8');
    assert.equal(txt.trim().split('\n').length,1+3**d);
    assert.equal(dl.suggestedFilename(),'gs55-'+d+'-factors.csv');
   }
   console.log('Offline controls passed at '+width+' px');await p.close();
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
