"""Render the bundled example, verify tight cropping, and guard against overwrites."""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image


def main():
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [
            sys.executable, "scripts/compose.py", "--scene", "examples/scene.jpg",
            "--identity", "examples/demo-identity.png", "--sky", "examples/sky.png",
            "--abbr", "EXU", "--brand-width", ".27", "--out", tmp,
        ]
        subprocess.run(cmd, cwd=root, check=True)
        out = Path(tmp)
        with Image.open(out / "wallpaper-4k.png") as im:
            assert im.size == (3840, 2160)
            full = np.asarray(im.convert("RGB"))
        with Image.open(out / "wallpaper-trim.png") as im:
            trim = np.asarray(im.convert("RGB"))
        mask = full.min(axis=2) < 253
        rows = np.where(mask.any(axis=1))[0]
        cols = np.where(mask.any(axis=0))[0]
        assert np.array_equal(trim, full[rows[0]:rows[-1]+1, cols[0]:cols[-1]+1])
        with Image.open(out / "preview.png") as im:
            assert im.size == (1440, 810)
        second = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
        assert second.returncode != 0 and "never replaced" in second.stderr
        # A controlled skyline exposes clipping and lettering leaking into buildings.
        strip = np.full((450,800), 255, dtype="uint8")
        strip[240, :] = 0
        strip[80:240, 435] = 0
        Image.fromarray(strip).save(out / "city-scene.png")
        sky = np.full_like(strip,255)
        sky[240:, :] = 0
        sky[80:,400:470] = 0
        Image.fromarray(sky).save(out / "sky.png")
        city = [sys.executable, "scripts/compose.py", "--scene", str(out/"city-scene.png"),
                "--sky", str(out/"sky.png"), "--city-en", "San Cristóbal de las Casas", "--city-signature","off",
                "--out", str(out/"city")]
        subprocess.run(city, cwd=root, check=True)
        with Image.open(out/"city"/"wallpaper-4k.png") as im:
            assert im.info["City"] == "San Cristóbal de las Casas" and im.size == (3840,2160)
            gray = np.asarray(im.getchannel("R"))
            text = (gray[:380] < 252).any(axis=0)
            left,right = np.flatnonzero(text)[[0,-1]]
            assert 60 < left < 450 and 3390 < right < 3780
            assert gray[430:730,1950:2040].min() == 255
        before = subprocess.run(city + ["--abbr", "SCLC"], cwd=root, capture_output=True)
        assert before.returncode != 0 and b"full English name" in before.stderr
        art=out/"signature"
        subprocess.run([sys.executable,"scripts/compose.py","--scene","examples/paris-scene.jpg",
                        "--city-en","Paris","--city-palette","indigo","--out",str(art)],cwd=root,check=True)
        with Image.open(art/"wallpaper-4k.png") as im:
            pix=np.asarray(im).astype("int16"); ys,xs=np.where(pix.max(2)-pix.min(2)>28)
            assert abs((xs.min()+xs.max())/2/3840-.5)<.015
            assert .62 < ys.max()/2160 < .67 and .27 < (xs.max()-xs.min())/3840 < .3334
        # A city with a real skyline must keep both towers, Fuji and the foreground intact.
        base = [sys.executable,"scripts/compose.py","--scene","examples/tokyo-scene.jpg",
                "--city-en","Tokyo","--city-palette","indigo","--strength",".115"]
        for mode in ("en","off"):
            subprocess.run(base+["--city-signature",mode,"--out",str(out/mode)],cwd=root,check=True)
        with Image.open(out/"en"/"wallpaper-4k.png") as ink, Image.open(out/"off"/"wallpaper-4k.png") as plain:
            changed=np.any(np.asarray(ink)!=np.asarray(plain),axis=2)
            assert changed.sum()>1000
            assert not changed[:, :int(.20*3840)].any()  # Tokyo Tower and gate
            assert not changed[int(.49*2160):int(.63*2160),int(.20*3840):int(.39*3840)].any()  # Fuji
            assert not changed[:, int(.72*3840):].any()  # Skytree and bridge
            assert not changed[int(.52*2160):].any()  # skyline, station, gate, waterfront
        # Even if the whole canvas is protected, no signature may erase or overprint it.
        with Image.open(root/"examples/tokyo-scene.jpg") as source:
            Image.new("L",source.size,0).save(out/"blocked.png")
        for mode in ("en","off"):
            res=subprocess.run(base+["--city-signature",mode,"--sky",str(out/"blocked.png"),
                               "--out",str(out/("blocked-"+mode))],cwd=root,check=True,capture_output=True)
            if mode=="en":assert b"signature omitted" in res.stderr
        with Image.open(out/"blocked-en"/"wallpaper-4k.png") as a, Image.open(out/"blocked-off"/"wallpaper-4k.png") as b:
            assert np.array_equal(np.asarray(a),np.asarray(b))
    print("OK: campus and city, full-size exports, protected Tokyo landmarks, optional signature and exact trim")


if __name__ == "__main__":
    main()
