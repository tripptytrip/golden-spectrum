// Each row in D.words is the exact word in GS14 catalogue order.
const book={};
for (const [k,words] of Object.entries(D.words)) book[k]=words.map(w=>parseInt(w,2));
function pop(v) {
  let w=0;
  while(v){v&=v-1;w++}
  return w;
}
function repair(k,text) {
  const d=D.d[k], words=D.words[k], n=words[0].length;
  const r=text.replace(/\s/g,'');
  if(r.length!==n||/[^01?]/.test(r))return {error:'Enter exactly '+n+' positions using 0, 1 or ?.'};
  let bits=parseInt(r.replaceAll('?','0'),2), known=parseInt(r.replace(/[01]/g,'1').replaceAll('?','0'),2);
  const missing=n-pop(known),radius=Math.floor((d-1-missing)/2);
  let min=n+1, tie=0, id=-1;
  book[k].forEach((word,i)=>{
    const w=pop((word^bits)&known);
    if(w<min){min=w;tie=1;id=i}
    else if(w===min)tie++;
  });
  const ok=radius>=0&&tie===1&&min<=radius;
  return {r,missing,radius,min,tie,id:ok?id:-1,word:ok?words[id]:null};
}
function seed(i,side){
  const a=D.coords[i],t=BigInt(a[2*side]),w=BigInt(a[2*side+1]);
  const U=(x,y)=>x*x+5n*x*y+5n*y*y;
  return [U(t,w),U(2n*t+5n*w,t+2n*w)];
}
const lookup=new Map();
function fromTerms(x,y){
  if (![x,y].every(s=>/^[0-9]{1,4000}$/.test(s)&&BigInt(s)>0n))return null;
  x=BigInt(x);y=BigInt(y);
  // All positive forward sequences increase. Rewind as long as the
  // next predecessor stays positive, comparing against the finite start list.
  if(!lookup.size)for(let i=0;i<D.coords.length;i++)for(let k=0;k<2;k++){
    const [a,b]=seed(i,k);lookup.set(a+','+b,[i,k]);
  }
  let n=0;
  while(x>0n&&y>x){
    const hit=lookup.get(x+','+y);
    if(hit)return {i:hit[0],side:hit[1],n};
    [x,y]=[18n*x-y,x];n++;
  }
  return null;
}
