#!/usr/bin/env python3
"""
Sadupyog release helper.

Usage:
    python3 release.py path/to/app-debug.apk --notes "Faster loading; New PDF tests"
    python3 release.py path/to/app-debug.apk --version 52 --notes "..."   # show a different version name

What it does (no extra packages needed):
  1. Reads versionName / versionCode from the APK itself.
  2. Copies the APK to Sadupyog.apk (the file the website downloads).
  3. Updates version.json  -> the website shows version, size, date and "What's new" from it.
  4. Updates the fallback values inside index.html.

If the version name and versionCode are the same as the latest release, that release is refreshed in place.
Otherwise a new entry is added to the version history.
Notes are separated with ";".
"""
import argparse, json, os, re, shutil, struct, sys, zipfile
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))


def read_manifest(apk):
    z = zipfile.ZipFile(apk)
    if z.testzip() is not None or "AndroidManifest.xml" not in z.namelist():
        sys.exit("This does not look like a valid APK.")
    d = z.read("AndroidManifest.xml")
    u16 = lambda o: struct.unpack_from("<H", d, o)[0]
    u32 = lambda o: struct.unpack_from("<I", d, o)[0]

    def string_pool(b):
        cnt, flags, start = u32(b + 8), u32(b + 16), u32(b + 20)
        out = []
        for i in range(cnt):
            o = b + start + u32(b + 28 + 4 * i)
            if flags & 0x100:  # UTF-8
                o += 1 if not d[o] & 0x80 else 2
                n = d[o]; o += 1
                if n & 0x80:
                    n = ((n & 0x7F) << 8) | d[o]; o += 1
                out.append(d[o:o + n].decode("utf8", "replace"))
            else:  # UTF-16
                n = u16(o); o += 2
                out.append(d[o:o + n * 2].decode("utf-16le", "replace"))
        return out

    pos, strings = 8, []
    while pos < len(d):
        kind, size = u16(pos), u32(pos + 4)
        if kind == 1:
            strings = string_pool(pos)
        elif kind == 0x102 and strings[u32(pos + 20)] == "manifest":
            count, first = u16(pos + 28), pos + 16 + u16(pos + 24)
            res = {}
            for i in range(count):
                o = first + 20 * i
                raw = u32(o + 8)
                res[strings[u32(o + 4)]] = strings[raw] if raw != 0xFFFFFFFF else u32(o + 16)
            return res
        pos += size
    sys.exit("Could not read the APK manifest.")


def main():
    ap = argparse.ArgumentParser(description="Publish a new Sadupyog APK to the website folder.")
    ap.add_argument("apk")
    ap.add_argument("--version", default="", help="Show this version name instead of the one inside the APK")
    ap.add_argument("--notes", default="", help='What\'s new, separated with ";"')
    a = ap.parse_args()

    m = read_manifest(a.apk)
    name = a.version.strip() or str(m.get("versionName", "1.0"))
    code = int(m.get("versionCode", 1))
    size = f"{os.path.getsize(a.apk) / 1048576:.1f} MB"
    ist = timezone(timedelta(hours=5, minutes=30))
    today = datetime.now(ist).strftime("%Y-%m-%d")
    notes = [n.strip() for n in a.notes.split(";") if n.strip()]

    shutil.copyfile(a.apk, os.path.join(HERE, "Sadupyog.apk"))

    vp = os.path.join(HERE, "version.json")
    data = json.load(open(vp, encoding="utf-8")) if os.path.exists(vp) else {"history": []}
    hist = data.get("history", [])
    if hist and hist[0].get("versionCode") == code and hist[0].get("version") == name:
        entry = hist[0]
        entry.update(version=name, date=today, size=size)
        if notes:
            entry["notes"] = notes
        action = "refreshed existing release"
    else:
        entry = {"version": name, "versionCode": code, "date": today, "size": size,
                 "notes": notes or ["New build."]}
        hist.insert(0, entry)
        action = "added new release"
    data.update(version=entry["version"], versionCode=code, size=size, date=today,
                file="Sadupyog.apk", notes=entry["notes"], history=hist)
    json.dump(data, open(vp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    open(vp, "a").write("\n")

    ip = os.path.join(HERE, "index.html")
    html = open(ip, encoding="utf-8").read()
    html = re.sub(r'APP_VERSION: "[^"]*"', f'APP_VERSION: "{name}"', html, count=1)
    html = re.sub(r'APP_SIZE: "[^"]*"', f'APP_SIZE: "{size}"', html, count=1)
    open(ip, "w", encoding="utf-8").write(html)

    print(f"{action}: v{name} (code {code}), {size}, {today}")
    print("Notes:", "; ".join(entry["notes"]))


if __name__ == "__main__":
    main()
