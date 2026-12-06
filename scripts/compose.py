"""Compose a campus or city linework wallpaper locally."""
import argparse
import unicodedata
import city_lettering
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps, PngImagePlugin

LZ = Image.Resampling.LANCZOS
W, H = 3840, 2160


def flattened(path):
    with Image.open(path) as src:
        im = ImageOps.exif_transpose(src).convert("RGBA")
    bg = Image.new("RGBA", im.size, "white")
    bg.alpha_composite(im)
    return bg.convert("RGB")


def contain(im, size, bg):
    fitted = ImageOps.contain(im, size, method=LZ)
    canvas = Image.new(im.mode, size, bg)
    canvas.paste(fitted, ((size[0]-fitted.width)//2, (size[1]-fitted.height)//2))
    return canvas


def verified_mark(path):
    with Image.open(path) as src:
        img = src.convert("RGBA")
    alpha = img.getchannel("A")
    box = alpha.getbbox()
    if box is None or alpha.getextrema()[0] == 255:
        raise ValueError(f"{path}: supply a tightly bounded, transparent PNG from the verified master")
    return img.crop(box)


def resize_fit(im, bound):
    k = min(bound[0]/im.width, bound[1]/im.height)
    return im.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),LZ)


def sky_mask(scene, supplied, original_size):
    g = np.asarray(scene)
    if supplied:
        with Image.open(supplied) as raw:
            if raw.size != original_size:
                raise ValueError("Sky mask and unscaled line artwork must have identical dimensions")
            return np.array(contain(raw.convert("L"),(W,H),255))
    ink = g < 182
    first = np.where(ink.any(axis=0),ink.argmax(axis=0),H)
    active = np.flatnonzero(first < H*.88)
    if active.size:
        l,r = int(active[0]),int(active[-1])
        first[:l]=np.minimum(first[:l],first[l]+(.33*np.arange(l,0,-1)).astype(int))
        first[r+1:]=np.minimum(first[r+1:],first[r]+(.33*np.arange(1,W-r)).astype(int))
    return ((np.arange(H)[:,None] < (first[None,:]-2))*255).astype("uint8")


def bold_font(path):
    import os
    cand = [path] if path else [str(Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"/"arialbd.ttf"),
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf","DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
    for item in cand:
        try:
            return ImageFont.truetype(str(item),400)
        except OSError:
            pass
    raise ValueError("Cannot load bold font; pass --font /path/to/verified-font.ttf")


def background(scene,sky,a):
    city = a.city_en is not None
    title = unicodedata.normalize("NFC", a.city_en.strip().upper()) if city else a.abbr
    if not title:
        return scene.convert("RGB")
    if not city and len(title)>32:
        raise ValueError("Provide a verified short form, or omit --abbr")
    # Render the lettering on an intermediate canvas, preserving character proportions.
    mw,mh = 1600,900
    glyphs=[]
    font=bold_font(a.font)
    for ch in title:
        if ch.isspace():
            glyphs.append(None)
            continue
        box=font.getbbox(ch)
        if box is None or min(box[2]-box[0],box[3]-box[1])<=0:
            raise ValueError(f"Font cannot render {ch!r}")
        glyphs.append(box)
    vis=[b for b in glyphs if b]
    if not vis:
        raise ValueError("Empty abbreviation")
    low,high=min(b[1] for b in vis),max(b[3] for b in vis)
    cap=high-low
    widths=[b[2]-b[0] if b else cap*.37 for b in glyphs]
    n=len(glyphs)-1
    span=mw*a.abbr_width
    k=min(mh*(.235 if city else .397)/cap,span/(sum(widths)+n*cap*.025))
    space=min(cap*k*(.72 if city else .30),max(0,(span-sum(widths)*k)/max(1,n)))
    x=(mw-(sum(widths)*k+space*n))/2
    y=mh*a.abbr_top
    if y+cap*k+15>=mh:
        raise ValueError("Abbreviation would be clipped vertically")
    mask=Image.new("L",(mw,mh))
    for ch,b,width in zip(title,glyphs,widths):
        if b:
            t=Image.new("L",(b[2]-b[0],b[3]-b[1]))
            ImageDraw.Draw(t).text((-b[0],-b[1]),ch,font=font,fill=255)
            glyph=t.resize((max(1,round(width*k)),max(1,round(t.height*k))),LZ)
            mask.paste(glyph,(round(x),round(y+(b[1]-low)*k)))
        x+=width*k+space
    r1=np.asarray(mask.filter(ImageFilter.GaussianBlur(1.7 if city else 3.2)),dtype=np.float32)
    r2=np.asarray(mask.filter(ImageFilter.GaussianBlur(3.8 if city else 6.5)),dtype=np.float32)
    yy,xx=np.ogrid[:mh,:mw]
    d=np.clip((yy-y)/max(cap*k,1),0,1)
    quiet=1-.44*np.exp(-.5*(((xx/mw-.5)/.115)**2+((yy/mh-.46)/.105)**2))
    density=(r1*(1-d)+r2*d)*a.strength*(1-.43*d)*quiet
    fog=Image.fromarray(np.uint8(np.clip(np.rint(density),0,255))).resize((W,H),LZ)
    eligible=ImageChops.multiply(Image.fromarray(sky),scene.point(lambda p: 255 if p>=246 else 0))
    return ImageChops.subtract(scene,ImageChops.multiply(fog,eligible)).convert("RGB")


def place(out,img,box,top,sky):
    mark=resize_fit(img,box)
    x,y=(W-mark.width)//2,round(top)
    if y<0 or x<0 or y+mark.height>H:
        raise ValueError("Identity outside the frame")
    a=np.asarray(mark.getchannel("A"))>96
    under=sky[y:y+mark.height,x:x+mark.width]<128
    if a.any() and np.mean(under[a])>.08:
        raise ValueError("Identity intersects the foreground; move --brand-y or prepare a larger central opening")
    out.paste(mark,(x,y),mark.getchannel("A"))
    pad=round(.012*H)
    sky[max(0,y-pad):min(H,y+mark.height+pad),max(0,x-pad):min(W,x+mark.width+pad)]=0
    return y+mark.height


def run(a):
    city = a.city_en is not None
    if city and (not a.city_en.strip() or a.abbr or a.identity or a.crest or a.names or a.school or a.campus):
        raise ValueError("For a city, supply its full English name with --city-en and omit campus identity and abbreviation options")
    if not city and (bool(a.identity)==bool(a.crest) or bool(a.crest)!=bool(a.names)):
        raise ValueError("Use either --identity, or both --crest and --names")
    if a.abbr_top is None:
        a.abbr_top = .135 if city else .168
    if a.strength is None:
        a.strength = (.17 if a.city_signature=="off" else .115) if city else .153
    if not (.1<=a.brand_width<=.55 and 0<=a.brand_y<=.82 and .06<=a.crest_height<=.35
            and .2<=a.abbr_width<=.97 and 0<=a.abbr_top<=.65 and 0<=a.strength<=.60):
        raise ValueError("Layout parameter is outside the supported range")
    outdir=Path(a.out)
    files=[outdir/n for n in ("wallpaper-4k.png","wallpaper-trim.png","preview.png")]
    if any(p.exists() for p in files):
        raise FileExistsError("Choose a new output directory; existing exports are never replaced")
    raw=flattened(a.scene)
    if abs(raw.width/raw.height/(16/9)-1)>.065:
        raise ValueError("Prepare a 16:9 scene; do not stretch a cropped wallpaper as the scene")
    lut=[int(np.clip(round((v-4)*255/241),0,255)) for v in range(256)]
    scene=contain(raw.convert("L").point(lut),(W,H),255)
    if scene.getextrema()[0]>150:
        raise ValueError("No substantial dark line artwork found")
    sky=sky_mask(scene,a.sky,raw.size).copy()
    out=background(scene,sky,a)
    if a.identity:
        place(out,verified_mark(a.identity),(W*a.brand_width,H*.32),H*a.brand_y,sky)
    elif a.crest:
        bottom=place(out,verified_mark(a.crest),(W*.20,H*a.crest_height),H*a.brand_y,sky)
        place(out,verified_mark(a.names),(W*a.brand_width,H*.16),bottom+H*.021,sky)
    city_lettering.apply(out,sky,a)
    channel=Image.fromarray(np.asarray(out).min(axis=2))
    bbox=channel.point(lambda v:255 if v<253 else 0).getbbox()
    if bbox is None:
        raise ValueError("Empty result")
    outdir.mkdir(parents=True,exist_ok=True)
    meta=PngImagePlugin.PngInfo()
    if city:
        meta.add_itxt("City",a.city_en.strip())
    if a.school:
        meta.add_itxt("School",a.school)
    if a.campus:
        meta.add_itxt("Campus",a.campus)
    out.save(files[0],pnginfo=meta)
    trim=out.crop(bbox)
    trim.save(files[1],pnginfo=meta)
    out.resize((1440,810),LZ).save(files[2])
    print(f"4K {out.size}; original scene {raw.size}; exact crop {trim.size} at {bbox}")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scene",required=True,help="16:9 unlettered black line panorama on white")
    ap.add_argument("--city-en",help="City mode: full verified English city name, e.g. 'New York City'. No crest required.")
    ap.add_argument("--city-zh",help="Verified Chinese city name for the central brush lettering.")
    ap.add_argument("--signature","--city-signature",dest="city_signature",choices=["both","en","zh","off"],default="both",help="Central art lettering for either mode. Bilingual by default. Only disable or change language on explicit request.")
    ap.add_argument("--city-palette",choices=city_lettering.PALETTES,default="ink")
    ap.add_argument("--script-font",help="Optional handwriting TTF/OTF in place of the bundled Allura.")
    ap.add_argument("--brush-font",help="Optional Chinese calligraphy TTF/OTF/TTC with complete glyphs.")
    ap.add_argument("--identity",help="Transparent official crest + bilingual name PNG, original layout")
    ap.add_argument("--crest",help="Transparent crest PNG when separate placement is permitted")
    ap.add_argument("--names",help="Transparent bilingual name block PNG paired with --crest")
    ap.add_argument("--abbr",default="",help="Verified short form; omit when unavailable")
    ap.add_argument("--out",required=True,help="Fresh output directory")
    ap.add_argument("--school",help="Verified school name for PNG metadata")
    ap.add_argument("--school-en",help="Verified English university name for central script lettering")
    ap.add_argument("--campus",help="Verified campus name for PNG metadata")
    ap.add_argument("--font",help="Bold TTF/OTF for distant lettering")
    ap.add_argument("--sky",help="Optional source-size mask, white = sky, black = protect")
    ap.add_argument("--brand-width",type=float,default=.24,help="Width cap as a fraction of the 4K canvas")
    ap.add_argument("--brand-y",type=float,default=.135,help="Top of the official brand above the central artwork")
    ap.add_argument("--crest-height",type=float,default=.147,help="Separate crest height cap")
    ap.add_argument("--abbr-width",type=float,default=.888,help="Maximum abbreviation width fraction")
    ap.add_argument("--abbr-top",type=float,help="Backdrop text top as a fraction of height (city .135, campus .168)")
    ap.add_argument("--strength",type=float,help="Maximum distant ink opacity (city with signature .115, campus .153)")
    try:
        run(ap.parse_args())
    except (ValueError,OSError) as e:
        ap.exit(2,f"compose: {e}\n")


if __name__=="__main__":
    main()
