# Payments API rollout and rollback

The five checks exercise one synthetic HTTPS endpoint. Use the rest of the inventory to explain the work an actual deployment would require.

| Phase | Action and evidence |
| --- | --- |
| Inventory and baseline | Payments platform owns the API. Map the edge, its connection to the backend, client cohorts, and the signing service. Record current certificate keys, signature algorithms, negotiated groups, runtime versions, and data retention. Verify proxy-to-backend TLS separately from browser-to-proxy TLS. |
| Prioritize | Start with the public payments API because sensitive records are assumed to remain valuable for seven years. Track the legacy client as a dependency. Give artifact signing its own workstream because TLS key establishment leaves the signing service untouched. |
| Pilot | Record the current configuration. Offer `X25519MLKEM768:X25519` on a small path or client cohort. Verify HTTP success, certificate trust, negotiated groups, handshake errors, classical fallback rate, and latency against the baseline. Assign each fallback cohort an owner. |
| Enforce | Require the hybrid group on a pilot cohort after the owners verify every required client can connect. Any unresolved required classical-only client keeps enforcement on hold for its path. Increase exposure after expected group and service checks pass. |
| Roll back | Trigger rollback if a required client can no longer connect, certificate verification fails, or the change breaks the agreed availability or latency threshold. Restore the last validated profile, redeploy it using the normal change procedure, and rerun client and negotiated-group checks. Record the affected traffic, reason, and follow-up. |

In the lab the rollback target is `X25519`, which restores connectivity and removes hybrid key establishment there. In a real rollout, the last validated profile could be the dual-group pilot. That permits classical-only clients to connect and can still give compatible clients hybrid protection. The rollback test should match whichever profile the team actually plans to restore.

Source references are leads. A configured RSA certificate and an ECDSA signing library are separate inventory items with different owners and uses. Confirm certificates, key-establishment groups, dependencies and algorithms with owners and runtime evidence before changing them. [NIST migration project](https://www.nccoe.nist.gov/applied-cryptography/migration-to-pqc)
