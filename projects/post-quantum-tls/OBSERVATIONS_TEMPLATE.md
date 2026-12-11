# My lab observations

- Run folder and date
- My role in running and reviewing the lab
- TLS library version

## Explain the evidence

1. Compare the baseline, hybrid, and fallback rows. Which value proves the hybrid group was negotiated?
2. All successful cases verified the same certificate. What did the RSA signature do, and what did X25519 or ML-KEM do?
3. Which client was blocked under the hybrid-only profile, and how did the report identify the cause?
4. Which profile restored HTTPS in the rollback case? What happened to PQ protection for that client?

## Review the inventory

- Choose one RSA and one ECC finding. Record the file, line, owner, and purpose for each.
- Give one example of a source reference that needs runtime confirmation. Explain how you would verify it.
- Describe which asset you would migrate first, what would block a wider rollout, and what signal would trigger rollback.

## Write the result in your own words

Describe the test you ran, what you observed, and what you would do next for a real environment. Record any limits of your own run. If you ran the OQS demo, explain why an ML-KEM shared secret and an ML-DSA signature support different security goals.
