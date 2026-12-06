/* Offline canvas typesetting. No remote stylesheets or font requests. */
const inks={ink:['#292b30','#292b30'],indigo:['#25496a','#25496a'],jade:['#27645c','#27645c'],
 vermilion:['#963f33','#963f33'],duotone:['#284b65','#a34f3c']};
function citySignature(g,w,h,horizon,sky){
 const mode=$('sigMode').value,en=$('cityEn').value.trim(),zh=$('cityZh').value.trim();
 if(mode==='off'||!en)return;
 if(mode==='zh'&&!zh)throw Error('请填写中文城名。');
 const rows=[],colors=inks[$('sigInk').value];
 function add(t,face,maxW,maxH,ink){
  g.font='200px '+face;const m=g.measureText(t),l=m.actualBoundingBoxLeft,r=m.actualBoundingBoxRight;
  const a=m.actualBoundingBoxAscent,b=m.actualBoundingBoxDescent,k=Math.min(w*maxW/(l+r),h*maxH/(a+b));
  rows.push({t,face,w:(l+r)*k,h:(a+b)*k,l:l*k,a:a*k,px:200*k,ink});
 }
 if(zh&&(mode==='both'||mode==='zh'))add(zh,'"UserBrush","STXingkai","华文行楷","Kaiti SC","KaiTi","STKaiti",serif',.235,mode==='both'?.067:.105,colors[1]);
 if(mode==='en'||mode==='both')add(en,'"UserScript","Allura","Freestyle Script","Segoe Script","Snell Roundhand",cursive',.27,rows.length?.088:.117,colors[0]);
 const gap=h*.009,W=Math.max(...rows.map(r=>r.w)),H=rows.reduce((v,r)=>v+r.h,0)+gap*(rows.length-1);
 for(const s of [1,.88,.74,.60]){
  let best=null;
  for(const cy of [.465,.435,.405,.495,.375,.525,.345,.31,.28,.24,.20,.16])for(const cx of [.5,.475,.525,.45,.55]){
   const x=cx*w-W*s/2,y=cy*h-H*s/2,bot=Math.ceil(y+H*s+2),L=Math.floor(x-2),R=Math.ceil(x+W*s+2);
   if(L<0||R>=w||bot>=h||y<2)continue;
   let ok=true;
   for(let xx=L;xx<=R&&ok;xx+=Math.max(1,Math.floor(w/640))){
    if(!sky){if(horizon[xx]<bot)ok=false}
    else{for(let yy=Math.floor(y-2);yy<=bot;yy+=Math.max(1,Math.floor(h/360)))if(sky[(yy*w+xx)*4]<225){ok=false;break}}
   }
   const score=Math.abs(cy-.465)+1.8*Math.abs(cx-.5);if(ok&&(!best||score<best.score))best={cx,y,score};
  }
  if(best){let y=best.y;for(const row of rows){g.font=(row.px*s)+'px '+row.face;g.fillStyle=row.ink;
    g.fillText(row.t,best.cx*w-row.w*s/2+row.l*s,y+row.a*s);y+=(row.h+gap)*s}return}
 }
 throw Error('中央没有足够留白。请更换线稿、调整天空蒙版或关闭中央艺术字。');
}
async function customFont(file, family){
 if(!file)return;
 const ff=new FontFace(family,await file.arrayBuffer());await ff.load();
 for(const f of document.fonts)if(f.family===family)document.fonts.delete(f);
 document.fonts.add(ff);preview();
}
