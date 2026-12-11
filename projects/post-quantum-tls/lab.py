"""Run five local HTTPS checks and write evidence for a TLS migration pilot."""

import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

from discover import discover, write_findings


ROOT = Path(__file__).resolve().parent
CLASSICAL = 'X25519'
HYBRID = 'X25519MLKEM768'
PILOT = f'{HYBRID}:{CLASSICAL}'
GROUP_LINE = re.compile(r'^(?:Negotiated TLS1\.3 group|Peer Temp Key|Server Temp Key):\s*([\w-]+)', re.M | re.I)
REQUEST = 'GET / HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n'


@dataclass(frozen=True)
class Case:
    name: str
    server_groups: str
    client_groups: str
    expected_group: str


CASES = (
    Case('baseline', CLASSICAL, CLASSICAL, CLASSICAL),
    Case('hybrid', PILOT, PILOT, HYBRID),
    Case('fallback', PILOT, CLASSICAL, CLASSICAL),
    Case('hybrid-required', HYBRID, CLASSICAL, ''),
    Case('rollback', CLASSICAL, PILOT, CLASSICAL),
)


@dataclass(frozen=True)
class Observation:
    negotiated_group: str = ''
    tls_version: str = ''
    cert_verified: bool = False
    tls_signature: str = ''
    http_status: str = ''
    client_exit: int | None = None
    finding: str = ''
    passed: bool = False


def evaluate_handshake(case, code, response, client_log, server_log):
    group = GROUP_LINE.search(client_log)
    protocol = re.search(r'^Protocol version: (\S+)', client_log, re.M)
    signature = re.search(r'^Signature type: (\S+)', client_log, re.M)
    status = re.match(r'^HTTP/\d(?:\.\d)?\s+(\d{3})\b', response)
    group = group.group(1).upper() if group else ''
    protocol = protocol.group(1) if protocol else ''
    signature = signature.group(1) if signature else ''
    status = status.group(1) if status else ''
    verified = 'Verification: OK' in client_log.splitlines()
    if case.expected_group:
        passed = (code == 0 and group == case.expected_group and protocol == 'TLSv1.3'
                  and verified and bool(signature) and status == '200')
        finding = 'Verified HTTPS response' if passed else 'HTTPS evidence did not match the expected profile'
    else:
        passed = (code == 1 and not group and not status and 'no suitable key share' in server_log.lower())
        finding = 'No shared key exchange group' if passed else 'Expected a no-shared-group rejection'
    return Observation(group, protocol, verified, signature, status, code, finding, passed)


def openssl(*arguments, cwd=None):
    return subprocess.run(['openssl', *arguments], cwd=cwd, capture_output=True, text=True,
                          check=True, timeout=15).stdout.strip()


def create_certificates(folder):
    openssl('req', '-x509', '-newkey', 'rsa:2048', '-noenc', '-keyout', 'ca.key', '-out', 'ca.pem',
            '-days', '1', '-subj', '/CN=PQC-Lab-CA', '-addext', 'basicConstraints=critical,CA:TRUE',
            '-addext', 'keyUsage=critical,keyCertSign,cRLSign', cwd=folder)
    openssl('req', '-new', '-newkey', 'rsa:2048', '-noenc', '-keyout', 'server.key',
            '-out', 'server.csr', '-subj', '/CN=localhost', cwd=folder)
    (folder / 'extensions.cnf').write_text(
        'basicConstraints=critical,CA:FALSE\nsubjectAltName=DNS:localhost\n'
        'keyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\n', encoding='utf-8')
    openssl('x509', '-req', '-in', 'server.csr', '-CA', 'ca.pem', '-CAkey', 'ca.key',
            '-CAcreateserial', '-days', '1', '-out', 'server.pem', '-extfile', 'extensions.cnf', cwd=folder)
    openssl('verify', '-CAfile', 'ca.pem', '-verify_hostname', 'localhost', 'server.pem', cwd=folder)
    return openssl('x509', '-in', 'server.pem', '-noout', '-fingerprint', '-sha256', cwd=folder).partition('=')[2]


def run_case(case, folder):
    server_log = folder / 'server.log'
    server_args = ['openssl', 's_server', '-accept', '127.0.0.1:8443', '-naccept', '1', '-www', '-tls1_3',
                   '-cert', 'server.pem', '-key', 'server.key', '-groups', case.server_groups]
    client_args = ['openssl', 's_client', '-connect', '127.0.0.1:8443', '-servername', 'localhost',
                   '-tls1_3', '-CAfile', 'ca.pem', '-verify_hostname', 'localhost', '-verify_return_error',
                   '-brief', '-ign_eof', '-groups', case.client_groups]
    with server_log.open('wb') as log, subprocess.Popen(
        server_args, cwd=folder, stdout=log, stderr=subprocess.STDOUT,
    ) as server:
        try:
            deadline = time.monotonic() + 5
            while server.poll() is None and time.monotonic() < deadline:
                if 'ACCEPT' in server_log.read_text(encoding='utf-8', errors='replace').splitlines():
                    break
                time.sleep(0.05)
            else:
                return Observation(finding='Local HTTPS server did not start')
            client = subprocess.run(client_args, cwd=folder, input=REQUEST, capture_output=True,
                                    text=True, timeout=8)
            server.wait(timeout=3)
        except subprocess.TimeoutExpired:
            return Observation(finding='Local HTTPS test timed out')
        finally:
            if server.poll() is None:
                server.kill()
    return evaluate_handshake(case, client.returncode, client.stdout, client.stderr,
                              server_log.read_text(encoding='utf-8', errors='replace'))


def save_results(output, version, fingerprint, rows):
    with (output / 'tls-results.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    passed = sum(row['passed'] for row in rows)
    record = {'run_at_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
              'runtime': version, 'certificate_key': 'RSA-2048', 'certificate_sha256': fingerprint,
              'passed': passed, 'total': len(rows), 'results': rows}
    (output / 'run.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    report = [
        '# Hybrid TLS migration run', '',
        f'{passed} of {len(rows)} cases passed. Run time {record["run_at_utc"]}.', '',
        version, '',
        'The same synthetic RSA-2048 certificate was used for each case.', '',
        f'SHA-256 certificate fingerprint {fingerprint}', '',
        '| Case | Expected group | Observed group | Certificate verified | HTTP | Finding | Result |',
        '| --- | --- | --- | --- | --- | --- | --- |',
    ]
    for row in rows:
        expected = row['expected_group'] or 'No shared group'
        result = 'PASS' if row['passed'] else 'FAIL'
        verified = 'Yes' if row['cert_verified'] else 'Unavailable'
        report.append(f'| {row["name"]} | {expected} | {row["negotiated_group"] or "-"} | '
                      f'{verified} | {row["http_status"] or "-"} | {row["finding"]} | {result} |')
    report.extend(['', 'Use the CSV or JSON to compare TLS signature schemes and client and server profiles.', ''])
    (output / 'TLS_REPORT.md').write_text('\n'.join(report), encoding='utf-8')
    return passed == len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--source', type=Path, default=ROOT / 'sample-code')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if any(args.output.iterdir()):
        parser.error('Use an empty output directory to keep each run separate.')

    version = openssl('version')
    if HYBRID not in openssl('list', '-tls1_3', '-tls-groups').upper():
        parser.error('The installed OpenSSL must support TLS 1.3 with X25519MLKEM768.')
    rows = []
    with tempfile.TemporaryDirectory(prefix='pqc-tls-') as temporary:
        folder = Path(temporary)
        fingerprint = create_certificates(folder)
        for case in CASES:
            observation = run_case(case, folder)
            rows.append(asdict(case) | asdict(observation))
            result = 'PASS' if observation.passed else 'FAIL'
            print(f'{result} {case.name} | {observation.finding}', flush=True)
    passed = save_results(args.output, version, fingerprint, rows)
    findings = discover(args.source)
    write_findings(findings, args.output / 'crypto-findings.csv')
    shutil.copyfile(ROOT / 'inventory.csv', args.output / 'inventory.csv')
    shutil.copyfile(ROOT / 'OBSERVATIONS_TEMPLATE.md', args.output / 'OBSERVATIONS.md')
    print(f'Saved the TLS results and {len(findings)} candidate crypto references.', flush=True)
    return 0 if passed else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f'Lab error: {error}', file=sys.stderr)
        sys.exit(2)
