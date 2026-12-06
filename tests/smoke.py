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
    print("OK: 4K dimensions, preview, pixel-exact trim, and overwrite protection")


if __name__ == "__main__":
    main()
