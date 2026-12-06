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
    print("OK: campus and city, 4K, exact trim, margins, protected skyline and overwrite guard")


if __name__ == "__main__":
    main()
