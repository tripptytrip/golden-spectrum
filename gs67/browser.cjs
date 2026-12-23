// Optional checks for the offline demonstration.
const {chromium}=require(process.argv[2]||'playwright-core');
const {pathToFileURL}=require('node:url'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/usr/bin/google-chrome'});
 try{
  const page=await browser.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(e.message));page.setDefaultTimeout(3000);
  for(const width of [1080,390,320]){
   await page.setViewportSize({width,height:930});
   await page.goto(pathToFileURL(path.join(__dirname,'explore.html')).href);
   assert.deepEqual(errors,[]);
   if(process.argv[3])await page.screenshot({path:path.resolve(process.argv[3],'vis'+width+'.png')});
   const result=await page.evaluate(()=>{
    for(let k=0;k<2;k++){
     el('tabs').children[k].click();
     if(el('map').children.length!==128)return 'cell count';
     const n=[0,0,0];
     for(let i=0;i<128;i++){
      el('map').children[i].click();
      if(selected!==i || el('number').textContent!=='Group '+i)return 'click';
      if(document.documentElement.scrollWidth>innerWidth)return 'width '+i;
      const v=[...el('list').rows].map(r=>r.cells[1].textContent);
      if(v.join('|')!==cases[k].words.map(w=>w[i]==='-'?'Miss':w[i]).join('|'))return 'data';
      if((v[3]==='Miss')!==(new Set(v.slice(0,3)).size===3))return 'support';
      n[kind(i)]++;
     }
     for(let i=0;i<3;i++){el('jump').children[i].click();if(kind(selected)!==i)return 'jump'}
     for(let i=0;i<8;i++){el('strip').children[i].click();if(selected!==d.rows[i])return 'strip'}
     if(k===1&&n.join(',')!=='15,29,84')return 'nine';
     if(k===0&&n[2]!==85)return 'three';
    }
    return true;
   });
   assert.equal(result,true);
   await page.locator('#map button[aria-current=true]').press('ArrowRight');
   assert.equal(await page.evaluate(()=>selected),16);
   assert.deepEqual(errors,[]);
   console.log('Both examples and all group choices passed at',width);
  }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
