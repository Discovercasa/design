"""WebP copies of the final 360° photos, which pagina_navegacao.py embeds instead of the JPEGs (about half the bytes:
the page carries everything as base64 and the hub's storage takes files up to 50 MB).

    python ferramentas/apartamentos/para_webp.py <projeto> [--qualidade 82] [--so t2_sala,...]

Blender writes them (no other dependency); the photo's own pixels are copied, no colour management on the way.
"""
import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from fotos_360 import blender  # noqa: E402

SCRIPT = r'''
import bpy, os, sys
a = sys.argv[sys.argv.index("--") + 1:]
q = int(a[0])
for f in a[1:]:
    im = bpy.data.images.load(f)
    out = os.path.splitext(f)[0] + ".webp"
    im.file_format = "WEBP"
    try:
        im.save(filepath=out, quality=q)
    except TypeError:
        im.filepath_raw = out
        im.save()
    bpy.data.images.remove(im)
    print("WEBP", os.path.basename(out), os.path.getsize(out), flush=True)
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projeto")
    ap.add_argument("--qualidade", type=int, default=82)
    ap.add_argument("--so", default=None)
    a = ap.parse_args()
    pasta = Path(a.projeto).resolve() / "modelos" / "navegacao" / "360"
    so = set(a.so.split(",")) if a.so else None
    fich = [f for f in sorted(pasta.glob("*.jpg")) if not f.stem.endswith("_2048") and (not so or f.stem in so)]
    if not fich:
        sys.exit(f"nenhuma foto em {pasta}")
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as t:
        t.write(SCRIPT)
    try:
        r = subprocess.run([blender(), "-b", "--factory-startup", "-P", t.name, "--", str(a.qualidade),
                            *map(str, fich)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    finally:
        os.unlink(t.name)
    antes = depois = 0
    for f in fich:
        w = f.with_suffix(".webp")
        if w.exists():
            antes += f.stat().st_size
            depois += w.stat().st_size
            print(f"{f.stem}: {f.stat().st_size / 2**20:.2f} -> {w.stat().st_size / 2**20:.2f} MiB")
        else:
            print(f"{f.stem}: falhou")
    if r.returncode:
        print(r.stdout[-1500:], r.stderr[-1500:])
    print(f"{len(fich)} fotos: {antes / 2**20:.1f} -> {depois / 2**20:.1f} MiB")


if __name__ == "__main__":
    main()
