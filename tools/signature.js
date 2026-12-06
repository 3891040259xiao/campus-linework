/* Offline canvas typesetting. No remote stylesheets or font requests. */
const inks={ink:['#292b30','#292b30'],indigo:['#25496a','#25496a'],jade:['#27645c','#27645c'],
 vermilion:['#963f33','#963f33'],duotone:['#284b65','#a34f3c']};
function citySignature(g,w,h,horizon,sky,brandRect){
 const mode=$('sigMode').value,en=$(isCity()?'cityEn':'schoolEn').value.trim(),zh=$(isCity()?'cityZh':'schoolZh').value.trim();
 if(mode==='off')return;
 if(mode!=='en'&&!zh)throw Error('请填写已核实的中文名称。');
 if(mode!=='zh'&&!en)throw Error('请填写已核实的英文名称。');
 const rows=[],colors=inks[$('sigInk').value];
 function add(t,face,maxW,maxH,ink){
  g.font='200px '+face;const m=g.measureText(t),l=m.actualBoundingBoxLeft,r=m.actualBoundingBoxRight;
  const a=m.actualBoundingBoxAscent,b=m.actualBoundingBoxDescent,k=Math.min(w*maxW/(l+r),h*maxH/(a+b));
  rows.push({t,face,w:(l+r)*k,h:(a+b)*k,l:l*k,a:a*k,px:200*k,ink});
 }
 if(zh&&(mode==='both'||mode==='zh'))add(zh,'"UserBrush","MaShanZheng","STXingkai","华文行楷","Kaiti SC","KaiTi","STKaiti",serif',.316,mode==='both'?.102:.275,colors[1]);
 if(mode==='en'||mode==='both')add(en,'"UserScript","Allura","Freestyle Script","Segoe Script","Snell Roundhand",cursive',.318,rows.length?.187:.278,colors[0]);
 const gap=h*.007,W=Math.max(...rows.map(r=>r.w)),H=rows.reduce((v,r)=>v+r.h,0)+gap*(rows.length-1);
 // Mark any tile containing a protected pixel, including thin spires or cables.
 const step=8,cols=Math.ceil(w/step),blocked=sky?new Uint8Array(cols*Math.ceil(h/step)):null;
 if(sky)for(let y=0;y<h;y++){const row=Math.floor(y/step)*cols;
  for(let x=0;x<w;x++)if(sky[(y*w+x)*4]<225)blocked[row+Math.floor(x/step)]=1}
 const attempts=[1,.96,.91].map(s=>[s,[.660,.650,.640,.628],[.5]]);
 for(const s of [.88,.82,.76,.70])attempts.push([s,[.66,.64,.62,.60,.58,.56,.54],[.5,.485,.515,.47,.53]]);
 for(const [s,bottoms,centres] of attempts){
  let best=null;
  for(const bottom of bottoms)for(const cx of centres){
   const cy=bottom-H*s/(2*h);
   const x=cx*w-W*s/2,y=cy*h-H*s/2,bot=Math.ceil(y+H*s+2),L=Math.floor(x-2),R=Math.ceil(x+W*s+2);
   if(L<0||R>=w||bot>=h||y<2)continue;
   if(brandRect&&L<brandRect[2]+h*.012&&R>brandRect[0]-h*.012&&y<brandRect[3]+h*.012&&bot>brandRect[1]-h*.012)continue;
   let ok=true;
   if(!sky){for(let xx=L;xx<=R&&ok;xx++)if(horizon[xx]<=bot)ok=false}
   else for(let yy=Math.floor((y-2)/step);yy<=Math.floor(bot/step)&&ok;yy++)
    for(let xx=Math.floor(L/step);xx<=Math.floor(R/step);xx++)if(blocked[yy*cols+xx]){ok=false;break}
   const score=Math.abs(bottom-.660)+1.65*Math.abs(cx-.5);if(ok&&(!best||score<best.score))best={cx,y,score};
  }
  if(best){let y=best.y;for(const row of rows){g.font=(row.px*s)+'px '+row.face;g.fillStyle=row.ink;
    g.fillText(row.t,best.cx*w-row.w*s/2+row.l*s,y+row.a*s);y+=(row.h+gap)*s}return}
 }
 throw Error('中央题字放不下。请重排线稿或提供准确蒙版，保留校徽与全部地标后再导出。');
}
async function customFont(file, family){
 if(!file)return;
 const ff=new FontFace(family,await file.arrayBuffer());await ff.load();
 for(const f of document.fonts)if(f.family===family)document.fonts.delete(f);
 document.fonts.add(ff);preview();
}
