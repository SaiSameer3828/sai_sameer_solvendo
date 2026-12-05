"""Create the combined ZIP and integrity manifests without external dependencies."""
import hashlib
import json
from pathlib import Path
import zipfile


def main():
    root = Path(__file__).resolve().parent
    archive_path = root.parent/'sai_sameer.zip'
    files = [p for p in root.rglob('*') if p.is_file()
             and not any(part in {'.git', '__pycache__'} for part in p.relative_to(root).parts)
             and p.suffix not in {'.zip','.pyc','.tmp'} and p.name != 'MANIFEST.json']
    files.sort(key=lambda p: p.relative_to(root).as_posix())
    hashes = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    manifest = {'sha256': hashes, 'scope': 'Both final assessment problems; excludes Git metadata and caches.'}
    (root/'MANIFEST.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
    # Refresh the older standalone A manifest after documentation-only integration.
    a_hashes = {name.removeprefix('problem_a/'): digest for name,digest in hashes.items() if name.startswith('problem_a/')}
    (root/'problem_a/MANIFEST.json').write_text(json.dumps({'sha256':a_hashes}, indent=2)+'\n', encoding='utf-8')
    files.extend([root/'MANIFEST.json',root/'problem_a/MANIFEST.json'])
    with zipfile.ZipFile(archive_path,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            name = path.relative_to(root).as_posix()
            info = zipfile.ZipInfo('sai_sameer/'+name)
            info.create_system = 3
            info.external_attr = (0o100755 if name.endswith('.sh') else 0o100644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info,path.read_bytes())
    with zipfile.ZipFile(archive_path) as archive:
        assert archive.testzip() is None
        for name,digest in hashes.items():
            assert hashlib.sha256(archive.read('sai_sameer/'+name)).hexdigest() == digest
    print(json.dumps({'zip':str(archive_path),'files':len(files),'bytes':archive_path.stat().st_size,
                      'sha256':hashlib.sha256(archive_path.read_bytes()).hexdigest(),'integrity':'passed'},indent=2))


if __name__ == '__main__':
    main()
