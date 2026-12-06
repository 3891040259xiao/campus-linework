"""Self-contained assets: test central bilingual lettering and landmark protection."""
from pathlib import Path
import tempfile,sys,subprocess
import numpy as np
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
def render(folder,argv,ok=True):
    r=subprocess.run([sys.executable,str(ROOT/'scripts/compose.py'),*map(str,argv),'--out',str(folder)],capture_output=True,text=True)
    assert (r.returncode==0)==ok,(r.returncode,r.stderr)
    if ok:
        with Image.open(folder/'wallpaper-4k.png') as im:
            assert im.size==(3840,2160)
            return np.asarray(im.convert('RGB'))
    return r.stderr
def main():
    with tempfile.TemporaryDirectory() as t:
        p=Path(t); scene=Image.new('L',(800,450),255);g=ImageDraw.Draw(scene)
        g.polygon([(0,370),(119,190),(196,348),(269,322),(420,360),(640,314),(728,211),(800,330),(800,450),(0,450)],fill=48)
        g.line([(120,110),(120,300)],fill=0,width=2)
        scene.save(p/'scene.png');scene.point(lambda a:255 if a>200 else 0).save(p/'sky.png')
        mark=Image.new('RGBA',(110,90));ImageDraw.Draw(mark).ellipse((14,3,96,85),fill='#1454ad');mark.save(p/'mark.png')
        common=['--scene',p/'scene.png','--sky',p/'sky.png','--city-palette','duotone']
        for mode,args in [('city',['--city-zh','上海','--city-en','Shanghai']),
                          ('campus',['--identity',p/'mark.png','--school','北京大学','--school-en','Peking University','--abbr','PKU'])]:
            baseline=render(p/(mode+'-plain'),common+args+['--signature','off'])
            dst=p/mode; final=render(dst,common+args)
            reg=np.any(final!=baseline,axis=2);y,x=np.where(reg)
            assert len(x)>24000 and .46<(x.min()+x.max())/(2*3840)<.54 and .57<y.max()/2160<.669
            delta=final.astype('i2')
            for color in [(delta[:,:,0]-delta[:,:,2]>36),(delta[:,:,2]-delta[:,:,0]>33)]:
                assert np.sum(color & reg)>1800,mode+' missing lettering'
            protected=np.array(scene.resize((3840,2160),Image.Resampling.NEAREST))<200
            assert not (reg&protected).any()
            if mode=='campus':
                blue=(baseline[:,:,2].astype('i2')-baseline[:,:,0]>94)
                assert blue.sum()>16000 and np.array_equal(final[blue],baseline[blue])
            with Image.open(dst/'wallpaper-trim.png') as tr:
                yy,xx=np.where(final.min(2)<253)
                assert np.array_equal(np.asarray(tr),final[yy.min():yy.max()+1,xx.min():xx.max()+1])
            assert 'never replaced' in render(dst,common+args,False)
        bad=p/'blocked';Image.new('L',(800,450),0).save(p/'mask.png')
        err=render(bad,['--scene',p/'scene.png','--sky',p/'mask.png','--city-en','Kyoto','--city-zh','京都'],False)
        assert 'No safe central lettering space' in err and not bad.exists()
        err=render(p/'missing',common+['--city-en','Paris'],False)
        assert 'Chinese name' in err and not (p/'missing').exists()
    print('PASS: both scripts, both modes, exact crest, protected skyline, crop, overwrite and blocked export')
if __name__=='__main__':main()
