import tempfile
import unittest
from pathlib import Path

from discover import discover
from lab import CASES, evaluate_handshake


class InventoryTests(unittest.TestCase):
    def test_finds_classical_and_symmetric_usage_without_copying_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'server.conf').write_text(
                '# RSA in a comment\nkey = rsaEncryption\ncurve = prime256v1\n', encoding='utf-8'
            )
            (root / 'sign.py').write_text(
                'SIGNING = "RS256"\nAT_REST = "AES-256-GCM"\n', encoding='utf-8'
            )
            (root / 'private.key').write_text('RSA', encoding='utf-8')
            (root / 'vendor').mkdir()
            (root / 'vendor' / 'ignored.py').write_text('RSA', encoding='utf-8')
            rows = discover(root)
        observed = {(row['path'], row['line'], row['family']) for row in rows}
        self.assertEqual(observed, {
            ('./server.conf', 2, 'RSA'), ('./server.conf', 3, 'ECC'),
            ('./sign.py', 1, 'RSA'), ('./sign.py', 2, 'AES'),
        })
        self.assertTrue(all(row['status'] == 'Needs review' and 'source_text' not in row for row in rows))


class HandshakeTests(unittest.TestCase):
    def test_hybrid_case_requires_exact_hybrid_group_and_verified_https(self):
        case = next(case for case in CASES if case.name == 'hybrid')
        diagnostic = ('Protocol version: TLSv1.3\nVerification: OK\n'
                      'Signature type: rsa_pss_rsae_sha256\n'
                      'Negotiated TLS1.3 group: X25519MLKEM768\n')
        response = 'HTTP/1.0 200 ok\r\n\r\n'
        self.assertTrue(evaluate_handshake(case, 0, response, diagnostic, '').passed)
        self.assertFalse(evaluate_handshake(case, 0, response, diagnostic.replace('X25519MLKEM768', 'X25519'), '').passed)
        self.assertFalse(evaluate_handshake(case, 0, '', diagnostic, '').passed)

    def test_classical_case_cannot_pass_with_hybrid_and_untrusted_cert_fails(self):
        case = next(case for case in CASES if case.name == 'rollback')
        diagnostic = ('Protocol version: TLSv1.3\nVerification: OK\n'
                      'Signature type: rsa_pss_rsae_sha256\nPeer Temp Key: X25519, 253 bits\n')
        response = 'HTTP/1.0 200 ok\n\n'
        self.assertTrue(evaluate_handshake(case, 0, response, diagnostic, '').passed)
        self.assertFalse(evaluate_handshake(case, 0, response, diagnostic.replace('X25519', 'X25519MLKEM768'), '').passed)
        self.assertFalse(evaluate_handshake(case, 0, response, diagnostic.replace('Verification: OK', 'Verification error: untrusted'), '').passed)

    def test_incompatible_case_distinguishes_no_shared_group_from_other_failures(self):
        case = next(case for case in CASES if case.name == 'hybrid-required')
        self.assertTrue(evaluate_handshake(case, 1, '', 'alert handshake failure', 'no suitable key share').passed)
        self.assertFalse(evaluate_handshake(case, 1, '', 'connection refused', '').passed)
        self.assertFalse(evaluate_handshake(case, 124, '', '', 'no suitable key share').passed)


if __name__ == '__main__':
    unittest.main()
