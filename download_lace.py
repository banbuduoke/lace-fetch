#!/usr/bin/env python3
"""Download the Aeroptera Lace II "Aero" Google Drive release package.

Usage: python download_lace.py
Uses HTTPS_PROXY/HTTP_PROXY from the environment if set.
Resumes partially downloaded files and verifies expected sizes.
"""

import os
import sys
import urllib.request
import urllib.error

DEST = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
os.makedirs(DEST, exist_ok=True)

# (filename, google_drive_file_id, expected_size_bytes)
# File sizes as shown in Google Drive: MB treated as 1024*1024 bytes (approximate).
FILES = [
    ("AE01_Frontal_Frame.stl", "1iZvN0KfpeaBvZL7YKRnyyDyQGIb3F4FN", 8.6),
    ("AE02_Rear_Frame.stl", "1pO4KTqJYsmeSMv7ecXIB6wBorDZThlXZ", 6.3),
    ("AE03_Shield_Frame.stl", "11Mzs5PVXHQR3kMD8rC0ZyWgnP3-vg72y", 12.7),
    ("AE4A_VT_Bracket.stl", "1ymALt5Se4wEcGAKvg9J1LwEk-Kdd3xBw", 15.8),
    ("AE4B_VT_Plate.stl", "1BzwQgVYZo-KsRvyti2Mj8AtKL1Al_6lt", 5.2),
    ("AE4C_VT_Cover.stl", "1Z9YSs4cVBPYNwGGZ3zsPhzhRObGH0qzA", 10.0),
    ("AE05A_Central_Skeleton.stl", "1EQAVtvCtVaI-VJR2SA0Tbrj91kmeUdb2", 0.935),
    ("AE5B_Sliding_Lid.stl", "1LJpaKLACgDO9zoFcEmCqjnUgOWB-hNOP", 10.2),
    ("AE06_Battery_Rails.stl", "1ynbeSX0HBjmR8bIGHGf_JJxp7Rcrpsgq", 9.1),
    ("AE7A_Battery_Case.stl", "1RbfUDtK04ZBH2pntInYix0UJUGg_blPC", 6.2),
    ("AE7B_Battery_Case.stl", "1ZDdC7qFMhsAIsn-AqWBq8c1GQor6DrDQ", 9.8),
    ("AE08_Mounting_Plate.stl", "1jHBR7c-CW9CQ1FVkU79pTzlXn3Qk8V1w", 5.7),
    ("AE09_Core_Plate.stl", "1pL_rIUC0N-e7OR9QHepedLIHKahrNw-9", 19.9),
    ("AE10_Backplate.stl", "1xTCrrSDb5DB-lChrU8hO7dH521rhCidC", 3.1),
    ("AE11_Superclamp_L.stl", "18f1buOKVO3BbCrC3OSsaab3hEIDwpKXG", 29.3),
    ("AE12_Superclamp_R.stl", "1QKBTWqHs9NgjPGoLDVlJmqENT5gyMpnQ", 26.4),
    ("AE13_Motor_Mounting_UP.stl", "16epaDrmMBfhoHKP8mRg89mLk24hiYgkj", 15.1),
    ("AE14_Motor_Mounting_DOWN.stl", "1vpE69kA5EWV1lycuXIUaQLilcO_PM5Cl", 8.9),
    ("AE15_Landing_Gear_Adapter.stl", "1fOSmIU0Gd6Y0otn5_Y8WVNO5jRKuSe4f", 1.5),
    ("AE16_Landing_Gear_Long.stl", "1k2T0vRp8mBFGPix1d2whIVnDXaR5KjBp", 8.0),
    ("AE17_Landing_Gear_Short.stl", "1kFhs1WYL6gFOjzC3jkS8bo3qUBEIZLG6", 8.3),
    ("Aeroptera License.pdf", "1EwdnTzNWfnsbYucqVbMHzyEtxaXLEm3E", 0.097),
    ("Lace II \"Aero\" User Manual.pdf", "1tOxmMcpEjnwixdiVsBNsXsbG8DD2gSys", 21.0),
    ("XE6C_Flight_Control_Bridge_Pixhawk_6C.stl", "1kG5BJ3P21natOCF0ebGYt_cKruKdk-sF", 4.1),
    ("XE6C_PM07_Plate.stl", "1_JdgaJyf3XW_LcoP2PIiQnu5rsHwa8tw", 2.9),
    ("XE13-C_Canted_Motor_Mounting_A(1,2) V2.stl", "1gOATv71IaAzavnUebGfATkWhMTuGMkDi", 15.1),
    ("XE13-C_Canted_Motor_Mounting_B(3,4) V2.stl", "1-a7Y5ogH9laZjemycvFd81ftWRHw02Be", 15.2),
    ("XE14-C_Canted_Motor_Mounting_A(1,2) V2.stl", "1FjBbbibkpHlALkJlzxjwN3SWRnoGT2X2", 9.1),
    ("XE14-C_Canted_Motor_Mounting_B(3,4) V2.stl", "1NzY9VgghVA6KqjrmmQ9EbA1CtSr8nJGd", 9.2),
    ("XEGP_Gimbal_Protector.stl", "1V2jCEsa2UlYJWcbk_Bqeho3TJOp5W7iv", 13.0),
]


def download_one(name, file_id, expected_mb):
    path = os.path.join(DEST, name)
    expected = int(expected_mb * 1024 * 1024)
    if os.path.exists(path) and os.path.getsize(path) >= expected * 0.95:
        print(f"SKIP  {name} ({os.path.getsize(path)} bytes)")
        return True
    url = (
        "https://drive.usercontent.google.com/download?id="
        + file_id
        + "&export=download&confirm=t"
    )
    start = os.path.getsize(path) if os.path.exists(path) else 0
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    if start:
        req.add_header("Range", f"bytes={start}-")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            if resp.status == 200 and start:
                start = 0  # server ignored Range, restart
            mode = "ab" if start else "wb"
            with open(path, mode) as f:
                while True:
                    chunk = resp.read(1024 * 256)
                    if not chunk:
                        break
                    f.write(chunk)
        size = os.path.getsize(path)
        ok = size >= expected * 0.95
        print(f"{'OK  ' if ok else 'WARN'} {name} ({size} bytes, expected ~{expected})")
        return ok
    except Exception as e:
        print(f"FAIL {name}: {e}")
        return False


def main():
    ok_count = 0
    for name, fid, mb in FILES:
        if download_one(name, fid, mb):
            ok_count += 1
    print(f"Done: {ok_count}/{len(FILES)} files in {DEST}")
    return 0 if ok_count == len(FILES) else 1


if __name__ == "__main__":
    sys.exit(main())
