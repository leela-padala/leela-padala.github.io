# Verified reference results

An AI assistant prepared and ran this lab for Leela Padala using synthetic data on December 10, 2026. This report documents that reference run.

| Case | TLS key establishment | Outcome |
| --- | --- | --- |
| Baseline | X25519 | HTTPS 200, test CA verified |
| Hybrid | X25519MLKEM768 | HTTPS 200, same RSA server certificate verified |
| Fallback | X25519 | Classical-only client connected during the dual-group pilot |
| Hybrid required | No shared group | Expected rejection of the classical-only client |
| Rollback | X25519 | HTTPS 200 after restoring the classical profile |

OpenSSL 3.5.10 passed all five cases. The separate liboqs 0.17.0 demo matched the shared secret using ML-KEM-768, verified a synthetic artifact using ML-DSA-65, and rejected an altered artifact. The static inventory found eight candidate references in the supplied sample files.
