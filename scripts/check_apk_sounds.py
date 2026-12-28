import json
import re
import zipfile
import os

def check():
    catalog_path = r"d:\GDQPAN\Web Báo thức\assets\music-catalog.js"
    apk_path = r"d:\GDQPAN\Web Báo thức\GDQPAN-1.4.17-K471-Official.apk"

    with open(catalog_path, 'r', encoding='utf-8') as f:
        text = f.read()

    m = re.search(r'window\.GdqMusicCatalog\s*=\s*(\{.*?\});', text, re.DOTALL)
    if not m:
        print("Could not find window.GdqMusicCatalog in file.")
        return

    catalog = json.loads(m.group(1))
    songs = catalog.get('songs', [])

    with zipfile.ZipFile(apk_path, 'r') as z:
        apk_files = set(z.namelist())
        apk_sizes = {info.filename: info.file_size for info in z.infolist()}

    print(f"Total songs in catalog: {len(songs)}")
    print(f"Total files in APK: {len(apk_files)}")

    missing = []
    found = []
    zero_size = []

    for s in songs:
        url = s.get('url', '')
        apk_key = 'assets/public/' + url
        if apk_key in apk_files:
            size = apk_sizes[apk_key]
            if size == 0:
                zero_size.append((s, apk_key))
            else:
                found.append((s, apk_key, size))
        else:
            missing.append((s, apk_key))

    print(f"Found in APK with valid size: {len(found)}")
    print(f"Found with 0 bytes: {len(zero_size)}")
    print(f"Missing in APK: {len(missing)}")

    if missing:
        print("\n--- MISSING SONGS IN APK ---")
        for s, apk_key in missing:
            print(f"[{s.get('category')}] {s.get('name')} -> {s.get('url')} (Expected: {apk_key})")

    if zero_size:
        print("\n--- ZERO SIZE SONGS IN APK ---")
        for s, apk_key in zero_size:
            print(f"[{s.get('category')}] {s.get('name')} -> {apk_key}")

    # Also check what files are actually in Sound/bundled-music/ in the APK
    bundled_in_apk = [f for f in apk_files if 'Sound/bundled-music/' in f]
    print(f"\nTotal bundled-music files in APK: {len(bundled_in_apk)}")

    # Check if there are other songs defined elsewhere: e.g. DEFAULT_PRESET_SONGS in index.html
    # Let's extract DEFAULT_PRESET_SONGS from index.html inside APK
    with zipfile.ZipFile(apk_path, 'r') as z:
        html = z.read('assets/public/index.html').decode('utf-8', errors='ignore')

    m2 = re.search(r'const DEFAULT_PRESET_SONGS\s*=\s*(\[.*?\]);', html, re.DOTALL)
    if m2:
        preset_songs = json.loads(m2.group(1))
        print(f"\nDEFAULT_PRESET_SONGS in index.html: {len(preset_songs)}")
        preset_missing = []
        for ps in preset_songs:
            url = ps.get('url', '')
            apk_key = 'assets/public/' + url
            if apk_key not in apk_files:
                preset_missing.append((ps, apk_key))
        print(f"Missing preset songs in APK: {len(preset_missing)}")
        for ps, apk_key in preset_missing:
            print(f"  Missing preset: {ps.get('name')} -> url: {ps.get('url')}")

if __name__ == '__main__':
    check()
