"""Build a Problem A-only archive with input data and executable Unix launcher."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

FILES = ['README.md', 'SETUP.md', 'run.sh', 'matcher.py', 'prepare.py', 'model.json',
         'matches.csv', 'claims.json', 'train.py', 'evaluate.py', 'check_format.py',
         'test_prepare.py', 'test_matcher.py', 'training_report.json', 'evaluation_report.json',
         'benchmark_linux.json', 'benchmark_linux_time.txt', 'prompt_history.md',
         'package_submission.py']


def main():
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-dir', type=Path, default=root if (root/'register_a.csv').exists() else root.parent)
    parser.add_argument('--output', type=Path, default=root.parent / 'problem_a_submission.zip')
    args = parser.parse_args()
    sources = {name: root / name for name in FILES}
    sources.update({name: args.input_dir / name for name in ['register_a.csv', 'register_b.csv', 'sample_key.csv']})
    payload = {name: path.read_bytes() for name, path in sources.items()}
    manifest = {'scope': 'Problem A only; combine with Problem B for the final assessment submission.',
                'sha256': {name: hashlib.sha256(data).hexdigest() for name, data in payload.items()}}
    payload['MANIFEST.json'] = (json.dumps(manifest, indent=2) + '\n').encode('utf-8')
    with zipfile.ZipFile(args.output, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(payload.items()):
            info = zipfile.ZipInfo('problem_a/' + name)
            info.create_system = 3
            info.external_attr = (0o100755 if name == 'run.sh' else 0o100644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, data)
    with zipfile.ZipFile(args.output) as archive:
        if archive.testzip() is not None:
            raise RuntimeError('Archive failed CRC verification')
        for name, expected in manifest['sha256'].items():
            if hashlib.sha256(archive.read('problem_a/' + name)).hexdigest() != expected:
                raise RuntimeError('Archive hash mismatch: ' + name)
        if not (archive.getinfo('problem_a/run.sh').external_attr >> 16) & 0o111:
            raise RuntimeError('Launcher executable permission missing')
    print(json.dumps({'archive': str(args.output), 'files': len(payload),
                      'bytes': args.output.stat().st_size, 'integrity': 'passed'}, indent=2))


if __name__ == '__main__':
    main()
