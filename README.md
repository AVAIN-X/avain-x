# AVAIN-X

**The open trust layer for autonomous AI agents: identity, authority, proof.**

> **Status: design phase.** Nothing described here is implemented yet. A component's status changes only when its code, tests and verification results are in this repository. Last reviewed: 2026-12-21.

## The problem

AI agents increasingly pay invoices, modify records and access sensitive systems. Access control usually answers *"Is this agent allowed to do this?"* but not *"Which human authorized it, through which chain, and can we prove it?"*

When agents delegate to other agents, permissions become hard to trace and audit logs hard to trust.

## Who it is for

Developers and security teams who run multi-agent workflows that can move money or change data, and who need to show afterwards who authorized each action.

## How it works

*Conceptual flow, not yet implemented.*

```text
Human (maria@example.com)
  -> delegates "read and pay invoices, up to $5,000 per invoice" to billing-agent-7
    -> billing-agent-7 delegates "read invoices only" to invoice-reader
      -> invoice-reader calls pay_invoice(#1042, $48,200)
        -> enforcement point verifies chain and policy
            -> DENIED: no payment permission;
               amount exceeds $5,000 per-invoice limit
              -> signed decision record appended to audit log
```

**Core principle: delegation can only narrow authority, never expand it.**

## Architecture

| Layer | Responsibility |
| --- | --- |
| Identity | A cryptographic identity for every agent, rooted in an authorized human |
| Delegation | Signed authority chains with scope, depth and expiry limits |
| Enforcement | Verifies the chain and policy before every tool call |
| Audit | Signed, hash-chained record of every authorization decision |

## Why not just use Biscuit or UCAN?

They already handle attenuable, offline-verifiable delegation well, and AVAIN-X may build on one of them. The intended addition is the surrounding system: binding a delegation to an organizational login, enforcing it before tool calls, and recording signed decisions.

## Open design questions

Each question below names a candidate approach and, where one exists, the closest existing work. None is settled.

### Human-to-key binding

The whole chain depends on knowing that a key really belongs to `maria@example.com`. One candidate approach: the user signs in through the organization's existing identity provider (OpenID Connect), and a trusted issuer signs a short-lived credential linking that login to the user's public key. This is similar in spirit to how Sigstore's Fulcio issues short-lived certificates from an OIDC login. The issuer then becomes a trust root and must be protected.

### Human intent and approval

A signed delegation proves that a key signed it, not that the human understood and intended it. A hijacked browser session or a misleading consent screen could produce a valid but unintended delegation. Candidate approaches: step-up authentication for high-risk scopes, hardware-bound keys (WebAuthn/FIDO2), and approval screens that show the exact scope, limits and expiry that will be signed. Which scopes count as high-risk is undecided.

### Enforcement coverage

The design only protects actions that pass through the enforcement point. Agents that hold standing API keys, shared service accounts or direct network egress can bypass it, and this is a common real-world gap. Candidate approach: tools and resources verify the proof themselves or sit behind the enforcement point, agents hold no ambient credentials, and network egress is restricted to the enforcement point. Coverage should be measurable: an action that appears in a system's own logs but not in the AVAIN-X log is a finding.

### Key custody and rotation

Agent keys and issuer keys need a defined home and lifecycle: custody (KMS, HSM or short-lived in-memory keys), rotation, and incident response when a key leaks (revoke, rotate, re-issue, and review the log since the suspected compromise). Short-lived credentials limit the damage, but the issuer key is the highest-value target.

### Replay protection

One candidate approach: each tool call carries a proof signed by the calling agent that covers the action, its parameters, the intended enforcement point, a timestamp and a unique nonce. The enforcement point rejects expired proofs and nonces it has already seen. This is similar in spirit to OAuth DPoP (RFC 9449). Multiple enforcement instances would need to share that state.

### Cumulative limits

A per-invoice limit does not stop many small payments. Total budgets require shared, up-to-date state, which offline verification alone cannot provide.

### Revocation

Offline verification cannot learn about a revocation that happened after the verifier's last update. The planned approach is short-lived credentials plus signed revocation lists, with a documented maximum staleness window.

### Audit integrity

A hash chain alone does not stop whoever holds the log and signing key from rewriting or truncating it. The design will therefore need periodic anchoring of the latest log hash with an independent witness, as transparency logs such as Certificate Transparency (RFC 6962) and Sigstore Rekor do. Records created after the last anchor remain exposed.

### Personal data in the audit log

Audit records should be immutable, while data protection laws such as the GDPR and the Turkish KVKK may require minimizing or deleting personal data. Candidate approach: keep personal data out of the chain. Records hold pseudonymous identifiers and keyed hashes or commitments of parameters, and the plaintext lives in a separate store where it can be deleted without breaking the chain. Plain hashes of low-entropy values such as email addresses can be guessed, so keyed or salted constructions are needed. This is a design question, not legal advice.

## What works offline and what does not

"Offline" here means no connection to any central AVAIN-X service. Some checks still need state inside the operator's own infrastructure.

| Check | Needs operator-side shared state | Verifiable afterwards from the records alone |
| --- | --- | --- |
| Signature and delegation chain validity | No | Yes |
| Scope, depth and expiry limits | No, but needs a trusted clock | Yes, using the recorded decision time |
| Revocation | A revocation list, refreshed periodically | Only against the last known list |
| Replay protection (nonces) | Yes, a seen-nonce store shared across instances | Yes, assuming log completeness |
| Cumulative limits | Yes, shared counters | Yes, assuming log completeness |
| Audit chain integrity | No | Yes for tampering inside the log; not for truncation |
| Anchoring to a witness | Periodic contact with the witness | Yes, against the witness's published record |

**Log completeness is an assumption, not a result.** A truncated log, or a log that is missing some calls, can pass every check above. Completeness is established only by anchoring the latest log hash with an independent witness, and by reconciling the log with the target systems' own records.

## Relation to existing work

| Approach | What it provides | What AVAIN-X aims to add |
| --- | --- | --- |
| OAuth 2.0 scopes | Delegated access to resources | A verifiable multi-hop chain across agents |
| OAuth Token Exchange (RFC 8693) | Token exchange that can record a chain of actors, issued by an authorization server | Delegation that each holder signs and that can be verified offline |
| OAuth DPoP (RFC 9449) | Proof-of-possession for tokens, which limits replay of stolen tokens | Per-call proofs that also bind the action and the enforcement point |
| SPIFFE / SPIRE | Attested identity for workloads | Binding an agent to the human who authorized it and to a scoped delegation |
| Macaroons | Attenuable tokens using chained HMACs | Public-key verification and per-agent identity |
| Biscuit | Attenuable public-key tokens, offline verification, policy language | Human-to-agent identity binding and signed decision records |
| UCAN | Public-key delegation chains with attenuation, offline verification | Organizational identity binding, enforcement before tool calls and signed decision records |
| Transparency logs (Certificate Transparency, Sigstore Rekor) | Append-only public logs with independent witnesses | A self-hosted audit log for authorization decisions that can anchor to such a witness |

## Design principles

- **Self-hosted:** runs within the operator's own infrastructure.
- **No telemetry:** keys, data and logs stay under the operator's control.
- **Offline verification:** delegation chains and audit records can be verified without a central AVAIN-X service. Some enforcement checks use state inside the operator's infrastructure, as the table above shows.
- **Open specification:** interoperable, not a closed agent platform.

*These are goals, not verified guarantees.*

## What AVAIN-X does not do

- Detect prompt injections. It only limits what an injected instruction can make an agent do.
- Judge whether model output is correct or safe.
- Replace identity providers, cloud infrastructure or agent frameworks.
- Guarantee that an authorized action is harmless.
- Provide legal advice or certify compliance with any regulation.

## Threat model (initial focus)

- Privilege escalation through delegation
- Forged or modified delegation records
- Replay of earlier authorization proofs
- Compromised agent or issuer keys
- Bypass of the enforcement point through ambient credentials or direct network paths
- A hijacked or misled human approval
- Audit log tampering or truncation
- Personal data exposed through the audit log

## Roadmap

- [ ] Specification v0.1 (`SPEC.md`)
- [ ] Threat model (`THREAT_MODEL.md`)
- [ ] Demo: reject the $48,200 payment above
- [ ] Demo: reject a replayed proof (same nonce)
- [ ] Demo: reject a direct tool call that carries no valid proof
- [ ] Hash-chained log prototype
- [ ] Offline verifier
- [ ] Coverage check: flag actions in a target system's own log that are missing from the AVAIN-X log
- [ ] Signed releases and SBOM

## Contributing

Criticism of the design and security assumptions is especially welcome. Please open an Issue. The most useful feedback right now:

1. Prior work or standards this design overlaps with and does not mention.
2. Holes in the open design questions above.
3. Attacks missing from the threat model.
4. Whether you run multi-agent workflows, and what you would need to prove about them.

## Security

Do not report vulnerabilities in public Issues. Use **Report a vulnerability** under this repository's Security tab, or email `theavainx@gmail.com` with `SECURITY` in the subject line.

## License

[Apache License 2.0](LICENSE)

## Contact

`theavainx@gmail.com`
