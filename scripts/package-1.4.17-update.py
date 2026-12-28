"""Apply only the reviewed web fixes to the user's original 1.4.17 APK."""
from pathlib import Path
import hashlib, json, struct, subprocess, zipfile, os

root = Path(__file__).resolve().parents[1]
os.chdir(root)
base = root / 'GDQPAN-1.4.17-K471-Official.apk'
output = root / 'GDQPAN-1.4.17-K471-Updated-R2.apk'
work = root / 'qa/apk-1.4.17-update'
unsigned = work / 'unsigned.apk'
names = ['index.html', 'mobile-player.js', 'mobile-schedule.js',
         'temporary-schedules.js', 'mobile-schedule-recordings.js', 'mobile-icons.js']
replacements = {'assets/public/' + name: (root/'mobile/www'/name).read_bytes() for name in names}
java = Path('C:/Program Files/Java/jdk-25/bin/java.exe')
jar = next(Path('C:/Users/ADMIN/.gradle/caches/modules-2/files-2.1/com.android.tools.build/apksig').rglob('*.jar'))
key = 'C:/Users/ADMIN/.android/debug.keystore'
subprocess.run([str(java), '-cp', str(jar), 'scripts/VerifyApkUpdate.java', base.name, key], check=True)

def signature(name):
    return name.startswith('META-INF/') and (name.endswith(('.SF','.RSA','.DSA','.EC')) or name == 'META-INF/MANIFEST.MF')

with zipfile.ZipFile(base) as source, zipfile.ZipFile(unsigned, 'w') as target:
    written = set()
    for old in source.infolist():
        if signature(old.filename):
            continue
        data = replacements.get(old.filename)
        if data is None:
            data = source.read(old)
        info = zipfile.ZipInfo(old.filename, old.date_time)
        info.compress_type = old.compress_type
        info.external_attr = old.external_attr
        if info.compress_type == zipfile.ZIP_STORED:
            alignment = 16384 if info.filename.endswith('.so') else 4
            offset = target.fp.tell() + 30 + len(info.filename.encode('utf8'))
            padding = (-offset - 4) % alignment
            info.extra = struct.pack('<HH', 0xd935, padding) + bytes(padding)
        target.writestr(info, data)
        written.add(info.filename)
    for name, data in replacements.items():
        if name not in written:
            target.writestr(name, data, compress_type=zipfile.ZIP_DEFLATED)

subprocess.run([str(java), '-cp', str(jar), 'scripts/ApkSignerTool.java', str(unsigned.relative_to(root)), output.name, key, 'androiddebugkey', 'android'], check=True)
subprocess.run([str(java), '-cp', str(jar), 'scripts/VerifyApkUpdate.java', base.name, '--updated', output.name], check=True)
with zipfile.ZipFile(base) as source, zipfile.ZipFile(output) as target:
    unchanged = 0
    for name in source.namelist():
        if signature(name):
            continue
        expected = replacements.get(name)
        if expected is None:
            expected = source.read(name)
            unchanged += 1
        assert target.read(name) == expected, name
    for name,data in replacements.items():
        assert target.read(name) == data, name
    with output.open('rb') as stream:
        for info in target.infolist():
            if info.compress_type == zipfile.ZIP_STORED:
                stream.seek(info.header_offset+26)
                n,e=struct.unpack('<HH',stream.read(4))
                alignment=16384 if info.filename.endswith('.so') else 4
                assert (info.header_offset+30+n+e)%alignment == 0, info.filename
report = {'base':base.name,'output':output.name,'bytes':output.stat().st_size,
          'sha256':hashlib.file_digest(output.open('rb'),'sha256').hexdigest(),
          'updated':list(replacements),'unchanged_entries_verified':unchanged,
          'original_certificate_preserved':True,'zip_alignment_verified':True}
(work/'package-results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(report,ensure_ascii=True))
