"""Typeset the city signature at final pixel size and keep landmark silhouettes clear."""
from pathlib import Path
import os
import sys
import numpy as np
from PIL import Image, ImageFont, ImageDraw

PALETTES={"ink":("#292B30","#292B30"),"indigo":("#25496A","#25496A"),
          "jade":("#27645C","#27645C"),"vermilion":("#963F33","#963F33"),
          "duotone":("#284B65","#A34F3C")}

def lettering_font(text, override, zh):
    win=Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"
    default=([Path(__file__).resolve().parents[1]/"assets/MaShanZheng-Regular.ttf",win/"STXINGKA.TTF",win/"simkai.ttf","/System/Library/Fonts/Supplemental/Kaiti.ttc",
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
    city=a.city_en is not None
    zh=((a.city_zh if city else a.school) or "").strip()
    name=((a.city_en if city else a.school_en) or "").strip()
    if mode in ("both","zh") and not zh: raise ValueError("Supply the verified Chinese name, or explicitly select English-only lettering.")
    if mode in ("both","en") and not name: raise ValueError("Supply the verified English name for the handwritten title.")
    en,cn=PALETTES[a.city_palette]; w,h=out.size
    lines=[]
    if zh and mode in ("both","zh"):
        lines.append(glyphs(zh,lettering_font(zh,a.brush_font,True),cn,w*.316,h*(.102 if mode=="both" else .275)))
    if mode in ("both","en"):
        lines.append(glyphs(name,lettering_font(name,a.script_font,False),en,w*.318,h*(.187 if lines else .278)))
    gap=round(h*.007); W=max(i.width for i in lines); H=sum(i.height for i in lines)+gap*(len(lines)-1)
    signature=Image.new("RGBA",(W,H)); y=0
    for im in lines:
        signature.alpha_composite(im,((W-im.width)//2,y)); y+=im.height+gap
    # Minimum pooling keeps even a single protected antenna or cable pixel.
    gh,gw=min(180,h),min(320,w)
    safe=np.minimum.reduceat(np.minimum.reduceat(sky,np.arange(gh)*h//gh,axis=0),
                             np.arange(gw)*w//gw,axis=1)
    # Try the user's preferred centre first. Only the lettering moves or scales.
    attempts=[
        (1,(.660,.650,.640,.628),(.5,)),(.96,(.660,.650,.640,.628),(.5,)),
        (.91,(.660,.650,.640,.628),(.5,)),
    ]
    for size in (.88,.82,.76,.70):
        attempts.append((size,(.66,.64,.62,.60,.58,.56,.54),(.5,.485,.515,.47,.53)))
    for size,bottoms,centres in attempts:
        im=signature.resize((max(1,round(W*size)),max(1,round(H*size))),Image.Resampling.LANCZOS)
        best=None
        for bottom in bottoms:
            cy=bottom-im.height/(2*h)
            for cx in centres:
                x,y=round(w*cx-im.width/2),round(h*cy-im.height/2)
                x1,y1=int(x/w*gw)-1,int(y/h*gh)-1
                x2,y2=int((x+im.width)/w*gw)+2,int((y+im.height)/h*gh)+2
                if not (0<=x1<x2<=gw and 0<=y1<y2<=gh): continue
                if safe[y1:y2,x1:x2].min()<225: continue
                score=abs(bottom-.660)+1.65*abs(cx-.5)
                if best is None or score<best[0]:best=(score,x,y)
        if best is not None:
            out.paste(im,best[1:],im.getchannel("A"));return
    raise ValueError("No safe central lettering space. Recompose the scene around the landmark silhouettes or supply an accurate sky mask. No unsigned wallpaper was exported.")
