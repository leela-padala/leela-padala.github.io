# Post-quantum TLS migration lab

Run five HTTPS checks for a fictional payments service. Use the results to explain certificate trust, the group negotiated by TLS, why a client falls back, and how to roll back a change.

## Run it on Windows

1. Start Docker Desktop in Linux-container mode.
2. Open Run-Lab.cmd from the extracted folder to run all five tests and the OQS demo. The launcher finds its script even if your terminal is in a different folder.

To run the five TLS tests alone, use the PowerShell script from this folder.

~~~powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Run-Lab.ps1
~~~

Use `pwsh` in place of `powershell.exe` if you are running PowerShell 7 on another platform. The initial image build downloads Debian packages. The tests themselves run in an isolated container and use only its loopback interface. Each run writes to a new folder under `results`. Temporary test keys stay inside the container and are discarded with it.

| Case | What the test proves |
| --- | --- |
| Baseline | A classical client establishes TLS 1.3 with X25519 and receives HTTP 200 from the trusted server. |
| Hybrid | A compatible client negotiates X25519MLKEM768 and receives HTTP 200 with the same trusted server certificate. |
| Fallback | A classical-only client still receives HTTP 200 while the pilot profile allows both groups. |
| Hybrid required | The classical-only client is rejected because there is no shared key-establishment group. A pass here means the expected failure occurred. |
| Rollback | Restoring the classical profile gives a compatible client HTTP 200 with X25519. Hybrid protection is absent on that restored connection. |

~~~mermaid
flowchart LR
    A[HTTPS client] -->|TLS 1.3 handshake| B[Loopback test server]
    B --> C[Server authentication from RSA certificate]
    B --> D[Key establishment through X25519 or X25519MLKEM768]
    C --> E[HTTPS response after both checks]
    D --> E
~~~

## Review and save your results

- Open `TLS_REPORT.md` in your new results folder for the five verdicts. Use `tls-results.csv` to compare protocol, certificate verification, signature scheme, and negotiated group. `run.json` has the same evidence with the OpenSSL version, timestamp and certificate fingerprint.
- Open `crypto-findings.csv` beside `inventory.csv`. Work through one RSA result and one elliptic-curve result and record their purpose and source in `OBSERVATIONS.md`. Use [the runbook](ROLLOUT.md) for rollout and rollback decisions, then practice with [the interview guide](INTERVIEW.md).
- For the portfolio, save your own results and answers. If a case fails, keep that run and explain your correction in the next run’s notes.

The runner exits with an error if any expected result fails. An HTTP 200 alone is insufficient for a hybrid pass. The key-establishment group, trusted certificate, TLS version, signature field, and HTTP status are checked together.

## Open Quantum Safe demo

Run the same five tests and add the separate library demo:

~~~powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Run-Lab.ps1 -IncludeOqs
~~~

The first optional build compiles the pinned liboqs 0.17.0 release. Open `oqs-results.txt` to see ML-KEM-768 derive the same shared secret at both ends and ML-DSA-65 verify the original artifact and reject an altered copy. This is a library exercise. The HTTPS tests use OpenSSL 3.5’s native hybrid group. The OQS OpenSSL provider defers to native OpenSSL implementations for algorithm and hybrid combinations that OpenSSL 3.5 already supplies. [OpenSSL groups](https://docs.openssl.org/3.5/man3/SSL_CONF_cmd/) · [Open Quantum Safe provider](https://github.com/open-quantum-safe/oqs-provider) · [liboqs release](https://github.com/open-quantum-safe/liboqs/releases/tag/0.17.0)

## Inventory another local source folder

The default exercise uses [the fictional sample code](sample-code/). To inspect another source folder you are allowed to review, run:

~~~powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Run-Lab.ps1 -SourcePath 'C:\path\to\your\source'
~~~

The scanner mounts the source read-only and records candidate tokens with relative paths and line numbers. It skips private-key file types, hidden paths, vendor and build folders, and files larger than 1 MiB. It can miss library defaults, runtime configuration, external services, and indirect calls. Review the candidates before calling anything active use. The bundled `inventory.csv` stays a fictional scenario when you supply your own source. [NIST NCCoE discovery and inventory guidance](https://pages.nist.gov/nccoe-migration-post-quantum-cryptography/)
