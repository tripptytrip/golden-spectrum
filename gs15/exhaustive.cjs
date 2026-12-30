// Test the exact engine embedded in the offline page, independent of the
// code neighbourhood enumeration in verify.py. Only run on this local build.
const fs=require('node:fs'),assert=require('node:assert/strict');
const text=fs.readFileSync('repair.html','utf8');
const payload=text.slice(text.indexOf('const D=')+8,text.indexOf(';\n// Each row'));
const D=JSON.parse(payload);
const src=fs.readFileSync('engine.js','utf8');
assert(text.includes(src));
const repair=new Function('D',src+'\nreturn repair;')(D);
const rows=fs.readFileSync('trials.csv','utf8').trim().split('\n').slice(1);
let checked=0;
function masks(n,s,j=0,mask=0) {
  if(s===0)return [mask];
  let arr=[];
  for(let k=j;k<n;k++)arr.push(...masks(n,s-1,k+1,mask|(1<<k)));
  return arr;
}
for(const line of rows){
  const [name,wrong,missing,num]=line.split(',');
  const words=D.words[name], n=words[0].length;
  let count=0;
  for(const g of masks(n,+missing))for(const e of masks(n,+wrong))if(!(e&g)){
    for(let i=0;i<words.length;i++){
      const w=words[i];
      let a='';
      for(let j=0;j<n;j++)a+=g>>j&1?'?':e>>j&1?(w[j]==='1'?'0':'1'):w[j];
      const r=repair(name,a);
      if(r.id!==i||r.word!==w||r.min!==+wrong||r.missing!==+missing)throw Error(name+' '+a);
      count++;
    }
  }
  assert.equal(count,+num);
  console.log(name,wrong,missing,count);
  checked+=count;
}
console.log('Recovery checks passed',checked);
