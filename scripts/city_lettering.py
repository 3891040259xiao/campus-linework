"""Typeset the city signature at final pixel size and keep landmark silhouettes clear."""
from pathlib import Path
import os
import numpy as np
from PIL import Image, ImageFont, ImageDraw

PALETTES={"ink":("#292B30","#292B30"),"indigo":("#25496A","#25496A"),
          "jade":("#27645C","#27645C"),"vermilion":("#963F33","#963F33"),
          "duotone":("#284B65","#A34F3C")}

def lettering_font(text, override, zh):
    win=Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"
    default=([win/"STXINGKA.TTF",win/"simkai.ttf","/System/Library/Fonts/Supplemental/Kaiti.ttc",
              "/usr/share/fonts/truetype/arphic/ukai.ttc"] if zh else
             [Path(__file__).resolve().parents[1]/"assets/Allura-Regular.ttf",win/"FREESCPT.TTF"])
    for path in ([override] if override else default):
        try: font=ImageFont.truetype(str(path),240)
        except OSError: continue
        missing=font.getmask(chr(0x0378))
        if all(c.isspace() or (font.getmask(c).size,bytes(font.getmask(c)))!=(missing.size,bytes(missing)) for c in set(text)):
            return font
    raise ValueError("Supply a font containing the full city name with "+("--brush-font" if zh else "--script-font"))

def glyphs(text,font,color,max_w,max_h):
    x,y,r,b=font.getbbox(text)
    layer=Image.new("RGBA",(max(1,r-x+12),max(1,b-y+12)))
    ImageDraw.Draw(layer).text((6-x,6-y),text,font=font,fill=color,stroke_width=0)
    layer=layer.crop(layer.getchannel("A").getbbox())
    s=min(max_w/layer.width,max_h/layer.height)
    return layer.resize((max(1,round(layer.width*s)),max(1,round(layer.height*s))),Image.Resampling.LANCZOS)

def apply(out,sky,a):
    mode=a.city_signature
    if mode=="off": return
    zh=(a.city_zh or "").strip()
    if mode=="zh" and not zh: raise ValueError("--city-signature zh requires --city-zh")
    en,cn=PALETTES[a.city_palette]; w,h=out.size
    lines=[]
    if zh and mode in ("both","zh"):
        lines.append(glyphs(zh,lettering_font(zh,a.brush_font,True),cn,w*.235,h*(.067 if mode=="both" else .105)))
    if mode in ("both","en"):
        t=a.city_en.strip()
        lines.append(glyphs(t,lettering_font(t,a.script_font,False),en,w*.27,h*(.088 if lines else .117)))
    gap=round(h*.009); W=max(i.width for i in lines); H=sum(i.height for i in lines)+gap*(len(lines)-1)
    signature=Image.new("RGBA",(W,H)); y=0
    for im in lines:
        signature.alpha_composite(im,((W-im.width)//2,y)); y+=im.height+gap
    safe=np.array(Image.fromarray(sky).resize((320,180),Image.Resampling.BILINEAR))
    for size in (1,.88,.74,.60):
        im=signature.resize((max(1,round(W*size)),max(1,round(H*size))),Image.Resampling.LANCZOS)
        best=None
        for cy in (.435,.405,.465,.375,.495,.345,.525,.31,.28,.24,.20,.16):
            for cx in (.5,.475,.525,.45,.55):
                x,y=round(w*cx-im.width/2),round(h*cy-im.height/2)
                x1,y1=int(x/w*320)-1,int(y/h*180)-1
                x2,y2=int((x+im.width)/w*320)+2,int((y+im.height)/h*180)+2
                if not (0<=x1<x2<=320 and 0<=y1<y2<=180): continue
                if safe[y1:y2,x1:x2].min()<200: continue
                score=abs(cy-.465)+1.8*abs(cx-.5)
                if best is None or score<best[0]:best=(score,x,y)
        if best is not None:
            out.paste(im,best[1:],im.getchannel("A"));return
    raise ValueError("No clear sky for city signature. Adjust the scene/sky mask or use --city-signature off.")
