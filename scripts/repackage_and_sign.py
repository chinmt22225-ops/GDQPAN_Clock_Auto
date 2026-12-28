import os
import shutil
import subprocess
import sys
import zipfile
import hashlib

def main():
    root = r"d:\GDQPAN\Web Báo thức"
    apk_in = os.path.join(root, "GDQPAN-1.4.17-K471-Official.apk")
    apk_backup = os.path.join(root, "GDQPAN-1.4.17-K471-Official.apk.backup_render")
    temp_unsigned = r"C:\Users\ADMIN\temp_unsigned.apk"
    temp_signed = r"C:\Users\ADMIN\temp_signed.apk"
    www_dir = os.path.join(root, "mobile", "www")

    if not os.path.exists(apk_in):
        print(f"Error: APK not found at {apk_in}")
        sys.exit(1)

    if not os.path.exists(apk_backup):
        print(f"Backing up original APK to {apk_backup}...")
        shutil.copyfile(apk_in, apk_backup)
        print("Backup created.")
    else:
        print(f"Backup already exists at {apk_backup}")

    replacements = {
        'assets/public/assets/server-config.js': os.path.join(www_dir, 'assets', 'server-config.js'),
        'assets/public/assets/account.js': os.path.join(www_dir, 'assets', 'account.js'),
        'assets/public/assets/account.css': os.path.join(www_dir, 'assets', 'account.css'),
        'assets/public/assets/banner.css': os.path.join(www_dir, 'assets', 'banner.css'),
        'assets/public/assets/hls.min.js': os.path.join(www_dir, 'assets', 'hls.min.js'),
        'assets/public/assets/music-catalog.js': os.path.join(www_dir, 'assets', 'music-catalog.js'),
        'assets/public/assets/runtime.js': os.path.join(www_dir, 'assets', 'runtime.js'),
        'assets/public/assets/fixed-music.js': os.path.join(www_dir, 'assets', 'fixed-music.js'),
        'assets/public/config/settings.json': os.path.join(www_dir, 'config', 'settings.json'),
        'assets/public/config/vtv-stream.json': os.path.join(www_dir, 'config', 'vtv-stream.json'),
        'assets/public/index.html': os.path.join(www_dir, 'index.html'),
        'assets/public/manifest.json': os.path.join(www_dir, 'manifest.json'),
        'assets/public/mobile-library.js': os.path.join(www_dir, 'mobile-library.js'),
        'assets/public/mobile-music-timer.js': os.path.join(www_dir, 'mobile-music-timer.js'),
        'assets/public/mobile-player.js': os.path.join(www_dir, 'mobile-player.js'),
        'assets/public/mobile-reference.css': os.path.join(www_dir, 'mobile-reference.css'),
        'assets/public/mobile-schedule.js': os.path.join(www_dir, 'mobile-schedule.js'),
        'assets/public/mobile-speech.js': os.path.join(www_dir, 'mobile-speech.js'),
        'assets/public/mobile-ui.css': os.path.join(www_dir, 'mobile-ui.css'),
        'assets/public/mobile-ui.js': os.path.join(www_dir, 'mobile-ui.js'),
        'assets/public/temporary-schedules.js': os.path.join(www_dir, 'temporary-schedules.js'),
        'assets/public/vtv_player.html': os.path.join(www_dir, 'vtv_player.html'),
        'assets/public/capacitor.js': os.path.join(www_dir, 'capacitor.js'),
        'assets/public/capacitor-runtime.js': os.path.join(www_dir, 'capacitor-runtime.js'),
    }

    # Prepare data for replacement files
    rep_data = {}
    for apk_path, disk_path in replacements.items():
        with open(disk_path, 'rb') as f:
            content = f.read()
        if apk_path == 'assets/public/assets/account.js':
            text = content.decode('utf-8', errors='ignore')
            # Ensure version is 1.4.17
            import re
            text = re.sub(r"version:'1\.[\d.]+(?:-test)?'", "version:'1.4.17'", text)
            content = text.encode('utf-8')
        rep_data[apk_path] = content

    print(f"Loaded {len(rep_data)} updated web files from mobile/www.")

    # Remove temp files if they exist
    for p in [temp_unsigned, temp_signed]:
        if os.path.exists(p):
            os.remove(p)

    print("Building un-signed aligned APK...")
    with zipfile.ZipFile(apk_in, 'r') as zin, zipfile.ZipFile(temp_unsigned, 'w') as zout:
        infolist = zin.infolist()
        total = len(infolist)
        updated_count = 0
        skipped_sig_count = 0

        for i, info in enumerate(infolist):
            filename = info.filename

            # Skip existing signature files in META-INF
            if filename.startswith("META-INF/") and (
                filename.endswith(".SF") or filename.endswith(".RSA") or filename.endswith(".DSA") or filename == "META-INF/MANIFEST.MF"
            ):
                skipped_sig_count += 1
                continue

            # Fix CP437-mangled Vietnamese filenames
            clean_filename = filename
            if any(ord(c) > 127 for c in filename):
                try:
                    clean_filename = filename.encode('cp437').decode('utf-8')
                except Exception:
                    clean_filename = filename

            # Determine content and compression
            if clean_filename in rep_data:
                data = rep_data[clean_filename]
                compress_type = zipfile.ZIP_DEFLATED
                updated_count += 1
            elif filename in rep_data:
                data = rep_data[filename]
                compress_type = zipfile.ZIP_DEFLATED
                updated_count += 1
            else:
                data = zin.read(filename)
                compress_type = info.compress_type

            # Create clean ZipInfo
            new_info = zipfile.ZipInfo(clean_filename, info.date_time)
            new_info.compress_type = compress_type
            new_info.flag_bits = info.flag_bits
            if any(ord(c) > 127 for c in clean_filename):
                new_info.flag_bits |= 0x800  # Set UTF-8 bit for proper Android AssetManager resolution
            new_info.external_attr = info.external_attr
            new_info.extra = b""

            # Apply 4-byte alignment for uncompressed entries
            if compress_type == zipfile.ZIP_STORED:
                header_offset = zout.fp.tell()
                # Local header: 30 bytes + len(encoded filename) + len(extra)
                encoded_name = clean_filename.encode('utf-8')
                data_start = header_offset + 30 + len(encoded_name)
                pad = (4 - (data_start % 4)) % 4
                if pad > 0:
                    new_info.extra = b'\x00' * pad

            zout.writestr(new_info, data)

    print(f"Wrote {total - skipped_sig_count} entries ({updated_count} updated, {skipped_sig_count} signature entries stripped).")

    # Verify zipalign in temp_unsigned
    print("Verifying 4-byte alignment on uncompressed entries...")
    misaligned = 0
    with zipfile.ZipFile(temp_unsigned, 'r') as z:
        with open(temp_unsigned, 'rb') as f:
            for info in z.infolist():
                if info.compress_type == zipfile.ZIP_STORED:
                    f.seek(info.header_offset + 26)
                    n_len = int.from_bytes(f.read(2), 'little')
                    e_len = int.from_bytes(f.read(2), 'little')
                    data_pos = info.header_offset + 30 + n_len + e_len
                    if data_pos % 4 != 0:
                        print(f"Misaligned entry: {info.filename} at offset {data_pos}")
                        misaligned += 1
    if misaligned == 0:
        print("All stored entries are perfectly 4-byte aligned!")
    else:
        print(f"ERROR: {misaligned} misaligned entries!")
        sys.exit(2)

    # Sign using ApkSignerTool
    print("Signing APK with Android debug.keystore (v1 + v2 + v3 scheme)...")
    apksig_jar = r"C:\Users\ADMIN\.gradle\caches\modules-2\files-2.1\com.android.tools.build\apksig\8.13.0\f005788487574c7d6ba23dea63bf8cb3a4f164a6\apksig-8.13.0.jar"
    java_exe = r"C:\Program Files\Java\jdk-25\bin\java.exe"
    signer_java = r"C:\Users\ADMIN\ApkSignerTool.java"

    cmd = [
        java_exe,
        "-cp", f"{apksig_jar};C:\\Users\\ADMIN",
        "ApkSignerTool",
        temp_unsigned,
        temp_signed,
        r"C:\Users\ADMIN\.android\debug.keystore",
        "androiddebugkey",
        "android"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    print(res.stdout)
    if res.returncode != 0:
        print("STDERR:", res.stderr)
        print("Signing failed with return code:", res.returncode)
        sys.exit(3)

    # Verify updated content inside signed APK
    print("Verifying updated files in signed APK...")
    with zipfile.ZipFile(temp_signed, 'r') as z:
        sc = z.read('assets/public/assets/server-config.js').decode('utf-8')
        acc = z.read('assets/public/assets/account.js').decode('utf-8')

    print("--- server-config.js in signed APK ---")
    print(sc.strip())
    assert "alarm.161.118.248.203.sslip.io" in sc, "server-config.js must contain Oracle URL!"
    assert "onrender" not in sc, "server-config.js must not contain Render!"

    print("--- account.js checks in signed APK ---")
    assert "hasValidLocalSession" in acc, "account.js must contain hasValidLocalSession!"
    assert "applyLocalSession" in acc, "account.js must contain applyLocalSession!"
    assert "temporaryScheduleOwner" in acc, "account.js must contain temporaryScheduleOwner!"
    print("server-config.js and account.js verified 100% correct!")

    print("--- Verifying sound assets in signed APK ---")
    sound_files_to_check = [
        'assets/public/Sound/báo thức.mp3',
        'assets/public/Sound/báo đi ngủ.mp3',
        'assets/public/Sound/báo đi ăn.mp3',
        'assets/public/Sound/báo động.mp3',
        'assets/public/Sound/tập hợp.mp3',
        'assets/public/Sound/điểm danh.mp3',
        'assets/public/Sound/Duyệt đội ngũ.mp3',
        'assets/public/Sound/NHẠC TRUYỀN THỐNG TRUNG TÂM.m4a',
        'assets/public/Sound/QUỐC CA VIỆT NAM (không lời) bản chính thức không dính bản quyền.mp3'
    ]
    with zipfile.ZipFile(temp_signed, 'r') as z:
        apk_names = set(z.namelist())
        for sf in sound_files_to_check:
            assert sf in apk_names, f"Sound file missing: {sf}"
            b = z.read(sf)
            assert len(b) > 0, f"Sound file empty: {sf}"
        # Also check index.html does not have the disabling return
        idx = z.read('assets/public/index.html').decode('utf-8')
        assert "if (!editingScheduleId || !StorageManager.getSchedules().some(s => s.id === editingScheduleId)) return;" not in idx, "index.html still has handleAddSchedule block!"
    print(f"All {len(sound_files_to_check)} Vietnamese sound files verified present and index.html schedule fixes verified!")

    # Replace original APK with newly signed APK
    print(f"Replacing original APK at {apk_in} with newly signed APK...")
    shutil.copyfile(temp_signed, apk_in)

    # Clean up temp files
    os.remove(temp_unsigned)
    os.remove(temp_signed)

    # Compute final SHA-256 and size
    size = os.path.getsize(apk_in)
    sha256 = hashlib.sha256()
    with open(apk_in, 'rb') as f:
        while chunk := f.read(65536):
            sha256.update(chunk)
    digest = sha256.hexdigest()

    print("=" * 60)
    print(f"SUCCESSFULLY PACKAGED & SIGNED OFFICIAL APK!")
    print(f"Path: {apk_in}")
    print(f"Size: {size:,} bytes")
    print(f"SHA-256: {digest}")
    print("=" * 60)

if __name__ == "__main__":
    main()
