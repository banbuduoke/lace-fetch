#!/usr/bin/env python3
"""Download extra Aeroptera Lace files referenced by QR codes in the manual."""
import os
import sys
import urllib.request

DEST = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
os.makedirs(DEST, exist_ok=True)

FILES = [
    ("AE01 Sliced.3mf", "1bWuDQ2wVKOy1fJTttruRIAlUlH6AT307", 1.5),
    ("AE02 Sliced.3mf", "1UOLc8SsR_oTJ9S35YgWqqeuPS3x1uNqR", 1.2),
    ("AE03 Sliced.3mf", "192lRIqghyDEt_8LKeDLmrwjCRdeQ2dIo", 2.2),
    ("Lace Manual.pdf", "1Xn2ilC_QlaOV6qiUZdwy9IXp-0Tu20pT", 0.1),
]


def download_one(name, file_id, expected_mb):
    path = os.path.join(DEST, name)
    expected = int(expected_mb * 1024 * 1024)
    if os.path.exists(path) and os.path.getsize(path) >= expected:
        print(f"SKIP  {name} ({os.path.getsize(path)} bytes)")
        return True
    url = "https://drive.usercontent.google.com/download?id=" + file_id + "&export=download&confirm=t"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            with open(path, "wb") as f:
                while True:
                    chunk = resp.read(1024 * 256)
                    if not chunk:
                        break
                    f.write(chunk)
        size = os.path.getsize(path)
        ok = size >= expected
        print(f"{'OK  ' if ok else 'WARN'} {name} ({size} bytes, expected ~{expected})")
        return ok
    except Exception as e:
        print(f"FAIL {name}: {e}")
        return False


if __name__ == "__main__":
    ok = sum(download_one(*x) for x in FILES)
    print(f"Done: {ok}/{len(FILES)} files in {DEST}")
    sys.exit(0 if ok == len(FILES) else 1)
