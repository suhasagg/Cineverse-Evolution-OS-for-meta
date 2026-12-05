# Cinematic universe and audience evidence — v0.4

## Scope
This release adds an independent private SQLite workspace for operator-triggered sequel drafting and descriptive audience preference aggregation. It extends creative artifacts, not AI capabilities. No self-modification, training, recursive AI improvement, autonomous expansion loop, automatic promotion, or public distribution. No external provider calls in this module. Existing creative and studio commands can render the approved manifest.

![Audience evidence](graphics/audience-evidence.svg)

## Audience preferences and cross-film evidence
A trusted operator registers films with title and declared pacing. A consenting participant receives a random 128-bit opaque voter ID generated outside the registry. The input contains explicit 1–5 ratings for story, visuals, continuity, originality and a chosen preferred pacing. The composite film/voter key deduplicates submissions; resubmission replaces a previous rating. There are no raw names, emails, behavioral surveillance, implicit engagement targets or free-text audience instructions. This is pseudonymous, not anonymous or a public identity/anti-fraud service. A trusted operator must verify consent and distribute unique IDs. The sample ID is a placeholder; never reuse it for real participants.

The report suppresses per-film summaries with fewer than three distinct voters. With at least two eligible films, it averages each film's observed preference shares with equal weight, not pooled viewer counts. A recommendation is issued only when the leading share exceeds the runner-up by at least ten percentage points. No recommendation on ties or insufficient evidence. Thresholds are fixed, not optimized by a model. The optional draft flag applies this single content pacing preference to the new private draft; otherwise it uses the author's declared pacing. Numeric quality scores are descriptive, not optimization targets. No proof of improved creativity, causal effects or cross-film model learning. Small counts, self-selection and duplicate people across films can bias results.

![Cross-film comparison](graphics/cross-film.svg)

Withdrawal deletes matching live rating rows within a universe. The next report recalculates from current rows. Historical episode drafts may retain aggregate evidence snapshots, not voter IDs. Backup retention and historical aggregate retention must be addressed operationally; the CLI does not implement global account erasure, anonymization or consent verification. Use only with consent and approved local storage.

## Universe lifecycle
Immutable canon includes world, protagonist, named facts, starting event and rights assertion. Each draft requires an author-supplied title, goal, obstacle, intended outcome and default pacing. A fixed renderer creates a three-beat fictional episode and references the last approved outcome and canon facts. Audience pacing can adjust shot durations, not the canon or narrative outcome. Drafts are not automatically approved or released. Each invocation produces one private draft. This is bounded, operator-triggered episode expansion, not autonomous world-building or creative model improvement.

![Universe lineage](graphics/universe-lineage.svg)

Approval requires exact draft hash, current parent pointer and explicit decision. A partial unique index enforces one approved episode per ordinal. Concurrent competing drafts become stale after one is approved; regenerate from the new head. Rejected and approved decisions are final. The timeline exposes approved episodes only. Manifest export requires an approved episode; the manifest can be passed to the v0.3 creative media command after separate creator review.

## Data model and consistency
- universe: immutable JSON and SHA-256 content hash.
- film: universe-scoped ID, title and declared pacing.
- rating: one row per film and opaque voter ID; fixed rating bounds.
- episode: parent, ordinal, immutable JSON, hash and review status.

SQLite WAL and BEGIN IMMEDIATE serialize operations. Foreign keys, universe predicates and an approved ordinal constraint protect lineage. Quotas: 1,000 films per universe, 1,000 ratings per film, 100 episode records per universe. Database integrity hashes detect accidental body changes, not a malicious administrator; the SQLite operator is the trust boundary. The CLI has no separate reviewer identity or network service. Do not expose it to untrusted remote callers. Use one private database per operator, strong filesystem permissions, encrypted storage, backups, restoration drills and a retention plan. Large workloads require a real service design, authenticated roles, quota enforcement, observability and independent testing. The module is not a deployed production service.

## Quick start

    python -m cineverse.universe --db universe.db create --input examples/universe-canon.json

Copy the returned universe ID. Register films and collect ratings:

    python -m cineverse.universe --db universe.db film --universe UNIVERSE_ID --title "Film One" --pace balanced
    python -m cineverse.universe --db universe.db rate --film FILM_ID --input examples/audience-rating.json
    python -m cineverse.universe --db universe.db insights --universe UNIVERSE_ID

Use a distinct random ID for each consenting person. Register a second film and gather sufficient ratings before expecting a recommendation.

    python -m cineverse.universe --db universe.db draft --universe UNIVERSE_ID --input examples/episode-seed.json --use-audience-preferences

Inspect the returned body and hash. Only if accepted:

    python -m cineverse.universe --db universe.db review --universe UNIVERSE_ID --episode EPISODE_ID --hash DRAFT_HASH --decision approved
    python -m cineverse.universe --db universe.db timeline --universe UNIVERSE_ID
    python -m cineverse.universe --db universe.db manifest --universe UNIVERSE_ID --episode EPISODE_ID > episode-manifest.json
    python -m cineverse.creative media --manifest episode-manifest.json --output output/episode

Offline rendering produces procedural animatics. Opt-in Muse rendering uses the existing paid provider adapter. No native neural motion synthesis is added.

## Validation and remaining gaps
Unit tests cover consent, deduplication, equal-film weighting, cold start, withdrawal, cross-universe isolation, persistence, stale approval, rejection and manifest generation. Check GitHub Actions for actual results. Live Muse integration, independent human preference studies, production security and load tests remain required. No autonomous recursive AI self-improvement is implemented.
