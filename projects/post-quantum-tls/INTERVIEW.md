# Explain the lab in an interview

Start with the problem. A fictional payments API needed hybrid TLS while one client still supported only X25519. Refer to your own results as you explain each decision.

| Question | Points to explain |
| --- | --- |
| What did you migrate? | The TLS 1.3 key-establishment group. Hybrid X25519 plus ML-KEM-768 establishes shared key material. The test CA and RSA server certificate still authenticate the server. |
| How did you prove it worked? | Look at the negotiated group in the hybrid row. Compare it with X25519 in the baseline and fallback rows. Verify the trusted certificate, TLS version, HTTPS status, and expected rejection separately. |
| How did you find RSA or ECC? | Start with file and line references from the source inventory. An RSA certificate can authenticate a server. An ECC reference may mean a TLS group like X25519 or a signing algorithm like ECDSA. Check its purpose and owner, then confirm what runs. |
| What made you stop or roll back? | A required classical-only client would fail under a hybrid-only profile. Restore the last validated profile, verify service and the actual negotiated group, and document where fallback returned. |
| What did Open Quantum Safe add? | A library exercise that established equal shared secrets with ML-KEM and verified an artifact with ML-DSA. A changed artifact failed signature verification. The TLS exercise used OpenSSL’s built-in protocol support. |
| What would you test in a real cloud deployment? | Check the public load balancer, any CDN or reverse proxy, and the origin link separately. Confirm vendor support, TLS and certificate policies, ownership, and telemetry on each hop. Check KMS or key wrapping separately from the AES cipher protecting stored data. |

## Know the terms and dates

| Term | What to say |
| --- | --- |
| Symmetric encryption | AES uses a shared secret key to protect data. NIST standardized it in 2001. [NIST history](https://csrc.nist.gov/nist-cyber-history?area=6081a7b8-6351-48a3-a7bf-33608ef5dd84&type=Standards) |
| Asymmetric cryptography | A public/private key pair can support functions such as signing or key establishment. RSA and elliptic-curve cryptography both predate 2019. [RSA specification](https://www.rfc-editor.org/info/rfc8017/) · [TLS 1.3 specification](https://www.rfc-editor.org/info/rfc8446/) |
| Hashing and digital signatures | SHA-256 produces a digest. A signature uses a private key to sign and a public key to verify authenticity and integrity. SHA-2 and RSA signatures predate 2019. [NIST cryptography history](https://csrc.nist.gov/nist-cyber-history/cryptography/chapter) · [RSA specification](https://www.rfc-editor.org/info/rfc8017/) |
| HTTPS and TLS | HTTPS is HTTP carried over TLS. HTTP over TLS was documented in 2000 and TLS 1.3 was published in 2018. [HTTP over TLS](https://www.rfc-editor.org/info/rfc2818/) · [TLS 1.3](https://www.rfc-editor.org/info/rfc8446/) |
| NIST post-quantum algorithms | NIST selected CRYSTALS-Kyber in July 2022. The final ML-KEM standard, FIPS 203, was published August 13, 2024. FIPS 204 and 205 standardized ML-DSA and SLH-DSA for signatures. Leela’s Cyber Castrum experience ended in June 2024. [2022 selection](https://www.nist.gov/news-events/news/2022/07/nist-announces-first-four-quantum-resistant-cryptographic-algorithms) · [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final) · [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) · [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final) |

## Resume use

Cyber Castrum evidence supports encryption and data-protection validation, HTTP/TLS log review and troubleshooting, and cloud security review involving Azure Key Vault and AWS KMS. Leela’s separately confirmed paid PKI, public CA and OpenSSL experience can stay in the summary and skills. Role-specific details such as configuring HTTPS, managing signing keys, or using named algorithms need a concrete work example before adding an employer claim.

Once Leela runs the lab and explains the results, use it as independent project evidence for PQC, PKI, infrastructure security, or security engineering roles. For cloud roles, lead with the JD’s AWS, Azure, IAM, cloud posture, cloud logging, and key management requirements. For SOC and application security roles, lead with the existing investigations, vulnerability work, API testing, and secure SDLC. Measure alignment against the full job description before choosing whether the lab earns space.
