"""Find cryptographic references in a local source tree for human review."""

import argparse
import csv
import os
import re
from pathlib import Path


PATTERNS = {
    'RSA': re.compile(r'\b(?:RSA(?:Encryption|[-_]?PSS|PublicKey|PrivateKey)?|RS(?:256|384|512)|PS(?:256|384|512)|SHA(?:256|384|512)withRSA)\b', re.I),
    'ECC': re.compile(r'\b(?:ECC|ECDH(?:E)?|ECDSA|ES(?:256|384|512)|P[-_](?:256|384|521)|secp(?:256r1|256k1|384r1|521r1)|prime256v1|X25519(?!MLKEM)|X448|Ed25519|Ed448)\b', re.I),
    'AES': re.compile(r'\b(?:AES(?:[-_]?(?:128|192|256))?(?:[-_](?:GCM|CBC|CTR|CCM))?|AESGCM)\b', re.I),
    'SHA-2': re.compile(r'\bSHA[-_]?(?:224|256|384|512)\b', re.I),
    'PQC': re.compile(r'\b(?:X25519MLKEM768|ML[-_]?KEM(?:[-_](?:512|768|1024))?|ML[-_]?DSA(?:[-_](?:44|65|87))?|SLH[-_]?DSA)\b', re.I),
}
EXTENSIONS = {'.py', '.js', '.ts', '.java', '.cs', '.go', '.c', '.h', '.rs', '.json', '.yaml', '.yml', '.toml', '.ini', '.conf', '.xml', '.properties'}
SKIP_DIRECTORIES = {'vendor', 'node_modules', 'results', 'build', 'dist', '__pycache__', 'venv'}
MAX_BYTES = 1024 * 1024
FIELDS = ('path', 'line', 'family', 'reference', 'status')


def discover(root):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError(f'Expected a source directory: {root}')
    rows = []
    for folder, directories, files in os.walk(root):
        parent = Path(folder)
        directories[:] = sorted(name for name in directories if not name.startswith('.')
                                and name.lower() not in SKIP_DIRECTORIES and not (parent / name).is_symlink())
        for name in sorted(files):
            path = parent / name
            if (name.startswith('.') or path.suffix.lower() not in EXTENSIONS
                    or path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES):
                continue
            try:
                contents = path.read_text(encoding='utf-8')
            except UnicodeDecodeError:
                continue
            for number, line in enumerate(contents.splitlines(), 1):
                if line.lstrip().startswith(('#', '//', '/*', '*', '<!--')):
                    continue
                for family, pattern in PATTERNS.items():
                    references = dict.fromkeys(match.group() for match in pattern.finditer(line))
                    for reference in references:
                        rows.append({'path': f'./{path.relative_to(root).as_posix()}', 'line': number,
                                     'family': family, 'reference': reference, 'status': 'Needs review'})
    return rows


def write_findings(rows, output):
    with output.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    findings = discover(args.source)
    write_findings(findings, args.output)
    print(f'Saved {len(findings)} candidate references to {args.output}.')
