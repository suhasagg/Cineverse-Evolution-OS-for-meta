# Operations runbook

Start with Python 3.11+ and distinct random creator/reviewer tokens of at least 32 ASCII characters. CINEVERSE_DB defaults to cineverse.db; use an absolute path in a protected writable directory. CINEVERSE_HOST defaults to 127.0.0.1, CINEVERSE_PORT to 8080.

Build the reference container with docker build -t cineverse-evolution . . Run with a writable /data mount owned by uid 10001, two secrets provided through the deployment platform, and a loopback host port. Never publish the internal HTTP service directly.

Readiness: GET /health confirms liveness only; authenticated GET /status exercises SQLite. On repeated lock contention reduce traffic, inspect disk health and transaction duration. Back up via SQLite's online backup facility rather than copying a live database without its WAL. Verify restoration with the functional tests and a separate database. For rollback, use the reviewer endpoint or restore a verified backup during a maintenance window.

Configure CINEVERSE_CRITIQUE_URL, CINEVERSE_CRITIQUE_MODEL and CINEVERSE_CRITIQUE_KEY only for a verified compatible HTTPS provider. Keep the adapter disabled otherwise. Establish egress rules, rate budgets and provider data retention agreements.

Before production: review threat model, test concurrency and load, provision identity federation, gateway, TLS, monitoring, quotas, encrypted backups, incident response, retention and rights review. CI configuration is not evidence of a successful run; inspect Actions.

## Studio v0.2

Install FFmpeg/ffprobe, or use the updated non-root Docker image. See [STUDIO.md](STUDIO.md) for CLI, output ownership, media isolation, provider quotas and acceptance testing. The HTTP service does not expose the paid studio routes. Local artifact deletion is separate from SQLite tenant purge.
