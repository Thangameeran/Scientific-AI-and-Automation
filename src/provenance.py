"""Local file-integrity manifests and metadata-only evidence indexes."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath


def safe_file(root, relative):
    p = PurePosixPath(relative)
    if not relative or p.is_absolute() or '..' in p.parts or '\\' in relative or str(p) != relative:
        raise ValueError(f'Invalid relative path: {relative!r}')
    current = Path(root).resolve(strict=True)
    for part in p.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError(f'Symlink excluded: {relative}')
    if not current.is_file():
        raise ValueError(f'Not a regular file: {relative}')
    return current


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def build_manifest(root, entries):
    if not isinstance(entries, list) or not entries:
        raise ValueError('Expected a nonempty list of entries')
    records = []
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {'path', 'role', 'description'}:
            raise ValueError('Each entry requires path, role and description')
        name = entry['path']
        if not isinstance(name, str) or name in seen:
            raise ValueError('Invalid or duplicate path')
        if entry['role'] not in {'input', 'output', 'documentation'}:
            raise ValueError('Unknown file role')
        if not isinstance(entry['description'], str) or not entry['description'].strip():
            raise ValueError('Description required')
        path = safe_file(root, name)
        records.append({**entry, 'bytes': path.stat().st_size, 'sha256': digest(path)})
        seen.add(name)
    return {'schema_version': 1, 'files': sorted(records, key=lambda x: x['path'])}


def verify(root, manifest):
    if manifest.get('schema_version') != 1 or not isinstance(manifest.get('files'), list):
        raise ValueError('Invalid manifest schema')
    expected = manifest['files']
    entries = [{k: item[k] for k in ('path', 'role', 'description')} for item in expected]
    try:
        actual = build_manifest(root, entries)
    except (ValueError, OSError) as exc:
        return {'verified': False, 'issues': [str(exc)]}
    if len(expected) != len(actual['files']):
        return {'verified': False, 'issues': ['File count mismatch']}
    by_name = {item['path']: item for item in expected}
    issues = [item['path'] for item in actual['files'] if item != by_name[item['path']]]
    return {'verified': not issues, 'issues': issues, 'files_checked': len(expected)}


def evidence_index(manifest):
    return {'schema_version': 1, 'purpose': 'Metadata-only evidence inventory; not scientific claim validation',
            'records': [{'evidence_id': f'E{i:03d}', 'path': row['path'], 'role': row['role'],
                         'description': row['description'], 'sha256': row['sha256']}
                        for i, row in enumerate(manifest['files'], 1)]}


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    make = sub.add_parser('build')
    make.add_argument('--root', type=Path, required=True)
    make.add_argument('--entries', type=Path, required=True)
    make.add_argument('--out', type=Path, required=True)
    check = sub.add_parser('verify')
    check.add_argument('--root', type=Path, required=True)
    check.add_argument('--manifest', type=Path, required=True)
    args = parser.parse_args()
    if args.command == 'build':
        manifest = build_manifest(args.root, json.loads(args.entries.read_text(encoding='utf-8')))
        args.out.mkdir(parents=True, exist_ok=True)
        write_json(args.out / 'manifest.json', manifest)
        write_json(args.out / 'evidence_index.json', evidence_index(manifest))
        result = verify(args.root, manifest)
        write_json(args.out / 'validation.json', result)
    else:
        result = verify(args.root, json.loads(args.manifest.read_text(encoding='utf-8')))
    print(json.dumps(result, indent=2))
    return 0 if result['verified'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
