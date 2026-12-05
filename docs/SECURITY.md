# Security and trust model

Assets: tenant creative briefs, graph records, strategy registry, provider credentials and review evidence. Threats include tenant crossover, credential theft, prompt injection in untrusted text, denial of service, stale review, data retention and accidental sharing.

- Distinct configured creator and reviewer tokens; compare bearer secrets with constant-time comparison. Tokens are not returned or stored in SQLite. The local launcher configures a single tenant. Production must use a real identity provider, rotation and revocation.
- Consent is explicit and scoped to the operation. It is not legal verification. Never upload unauthorized private material.
- No arbitrary code, tool execution or writable model policy. Strategies are validated declarative values; their digest is verified on read. Fixed evaluator cannot be replaced through API.
- SQL parameters isolate tenants, including graph endpoints and feedback references. All review writes are transactional. Audit records are not cryptographically signed.
- Optional HTTPS critique provider is operator-configured; redirects are blocked, response size and request time bounded. Operators must enforce egress allowlists and verify endpoint ownership. Untrusted model text is returned for human review only.
- Loopback default; TLS, gateway request limits, secure secrets, dependency scanning, filesystem permissions, backup encryption, deletion verification and monitoring are deployment obligations.
- DELETE /tenant removes live rows; backups and SQLite WAL retention require operator procedures. No raw personal data is used for the synthetic benchmark.

Residual risks: bearer replay, operator misconfiguration, limited quotas, unvalidated artistic quality, unverified copyright/likeness claims and absence of formal security assessment.
