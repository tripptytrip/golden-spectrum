// Optional browser check. The exhaustive loop is here, outside the interactive replay.
const {chromium}=require(process.argv[2]||'playwright-core');
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict');
const data=require('node:fs').readFileSync(path.join(__dirname,'data','groups.csv'),'utf8').trim().split('\n').slice(1);
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  const page=await browser.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message));page.setDefaultTimeout(6000);
  for(const width of [1100,390,320]){
   await page.setViewportSize({width,height:1000});
   await page.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
   assert.equal(await page.innerText('#ca'),'270 / 507');
   await page.click('[data-q="2"]');await page.click('[data-q="3"]');
   assert.match(await page.innerText('#result'),/differ by 32/);
   await page.click('[data-q="1"]');await page.click('[data-q="12"]');
   assert.match(await page.innerText('#result'),/Same count/);
   await page.click('#clear');await page.click('#random');await page.click('#network');
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'screen'+width+'.png'),fullPage:true});
   const result=await page.evaluate(rows=>{
    function check(ok){if(!ok)throw Error('Mismatch in viewer')}
    const byName=new Map(rows.map(line=>{let [q,...counts]=line.split(',');return [q,counts.slice(-2).map(Number)]}));
    const seen=[];let tests=0;
    for(let k=0;k<3;k++){
     $(['main','left','right'][k]).click();
     check(pairs===[35,66,66][k]);
     let n=0,yes=0;
     function step(g,start){
      if(g.length<6){for(let j=start;j<=7+g.length;j++)step([...g,j],j+1);return}
      pick(g);
      let a=parseInt($('ca').textContent),b=parseInt($('cb').textContent);
      const mark=$('map').lastElementChild;
      check(+mark.getAttribute('x')===n%42*10+1 && +mark.getAttribute('y')===Math.floor(n/42)*10+1);
      check((a!==b)===D.supports[k].some(x=>String(x)===String(g)));
      if(k===0){
       let match=byName.get(g.join(' '));check(!!match===(a!==b));
       if(match)check(a===match[0]&&b===match[1])
      }
      if(a!==b){yes++;check(a-b===32)}
      tests++;n++;
     }
     step([],1);check(n===924&&yes===32);
     $('network').click();check(measure(chosen)[0]!==measure(chosen)[1]);
     check(document.body.scrollWidth<=innerWidth);seen.push(yes)
    }
    return {tests,seen}
   },data);
   console.log('Width',width,'groups',result.tests,'useful per panel',result.seen.join(' '));
   assert.deepEqual(errors,[]);
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
