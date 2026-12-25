# Decisions

Status: design phase. These are commitments and plans, not shipped features.

Last updated: 2026-12-25

Each decision keeps its ID permanently. A decision that is replaced is marked "Superseded" with a "Superseded by" line, and its original text stays. Later additions that do not replace a decision are marked with their date.

Technical choices that appear in the specification draft (for example algorithms and record fields) are proposals until they are recorded here.

## D-001: Self-hosted and zero-data (2026-12-21)

Status: Accepted (not implemented)

- AVAIN-X is designed to run inside the operator's own infrastructure.
- No telemetry or automatic crash reports. The software sends nothing to AVAIN-X.
- It may send optional log anchors to a witness chosen by the operator (see D-004).
- Bug reports and diagnostics are shared only when a person chooses to send them. That person must first remove keys, customer data, and agent data by hand. No redaction tool exists.
- Verification needs no connection to AVAIN-X. Revocation, replay protection, and cumulative limits use state in the operator's infrastructure.
- Added 2026-12-25: cumulative limits, and sharing replay state between several enforcement points, are out of scope for specification v0.1.
- Open question: how one organization learns that another has revoked a permission.
- This is a design goal until code proves it.

Why: sensitive data stays under the operator's control. Trade-off: operators run their own state stores, and support is harder.

## D-002: Apache 2.0 core (2026-12-21)

Status: Accepted

- Always open, under the Apache License 2.0: the specification, threat model, SDKs, enforcement and verification code, and audit format.
- Security-critical means anything needed to enforce authority, protect keys, revoke access, or detect forged or altered records.
- Every security-critical capability and security fix, current and future, is released in the open code and will not be put behind a paywall.
- This includes any key-management (KMS or HSM) connectors that AVAIN-X builds.
- A security fix is released in the open code no later than in any paid build. This includes security fixes backported to older versions.

Why: others should be able to inspect and verify the security design. Trade-off: anyone can use, fork, or sell the open code without paying AVAIN-X.

## D-003: Paid support for long-term-support builds (2026-12-21)

Status: Accepted

- The code stays under Apache 2.0. Customers would pay for maintenance and support, not for the right to use the code or for security features.
- Planned offer: signed long-term-support (LTS) builds from the open code, with backported fixes (see D-002) and a Software Bill of Materials (SBOM); compliance evidence templates; support with a service-level agreement (SLA).
- Response times and support scope are not yet defined.
- None of these offers exist yet.
- Compliance evidence templates do not certify compliance with any regulation.

Why: regulated organizations may pay for this. It is not yet tested. Trade-off: AVAIN-X is at an early stage, so service levels must stay realistic.

## D-004: Log anchoring to an independent witness (2026-12-21)

Status: Accepted (not implemented)

- A hash chain alone cannot detect deleted last records or a chain rewritten by someone who holds the signing key.
- Planned mitigation: anchoring, which means periodically sending a hash of the latest log state to a witness. A witness is an independent party, chosen by the operator and not AVAIN-X, that keeps a timestamped copy the operator cannot change.
- Only the hash and the minimum data needed to check it would be sent, never the log records.
- Records created after the last anchor remain exposed. No witness has been selected or tested.
- Anchoring is optional. Without it, removal of the last records, or a rewrite of the chain by someone who holds the signing key, may go undetected.

Why: it lets others detect removal or rewriting of records that were already anchored. Trade-off: the witness can see when and how often anchoring happens, and network metadata such as the sender's IP address.

## D-005: Deny when a check cannot be completed (2026-12-25)

Status: Accepted (not implemented)

- If the enforcement point cannot complete a required check, it denies the call. This is called "fail closed".
- Required checks include signatures, the delegation chain, scope and expiry, revocation status, replay protection, and local policy. The specification will define the full list.
- If the decision record cannot be written, an allowed call is not forwarded.
- Anchoring is not a required check. A witness outage alone does not cause a denial.

Why: an unchecked or unrecorded action must not go ahead. Trade-off: an outage or a broken component can stop legitimate work.

## D-006: Delegation never broadens authority (2026-12-25)

Status: Accepted (not implemented)

- A delegated permission can be equal to or narrower than its parent, never broader. This applies to actions, resources, limits, and validity time.
- The remaining delegation depth must be lower at each step.

Why: a sub-agent must not gain authority that the human never gave. Trade-off: new authority needs a new delegation from someone who is allowed to grant it.
