# CineVerse Evolution OS for Meta Muse

**Creative intelligence • governed creative experiments • graph-grounded storytelling • independent Meta ecosystem reference**

![Platform overview](docs/graphics/platform.svg)

CineVerse Evolution OS extends the five entertainment domains of [CineVerse for Meta](https://github.com/suhasagg/Agentic-Entertainment-and-Creator-Intelligence-OS-for-Meta) using the evidence registry and human-controlled evaluation patterns of [RecursiveAI OS](https://github.com/suhasagg/RecursiveAI-OS) and [MuseEvolution OS](https://github.com/suhasagg/MuseEvolution-OS-Personal-Superintelligence-Evolution-Platform-for-Meta). These are architectural references, not imported dependencies. This standalone service is unaffiliated with Meta.

> Scope: a production-oriented reference for creative planning and controlled, human-authored strategy experiments. It is not a deployed or certified production service, a media generation model, or an autonomous recursively self-improving AI. No source rewriting, model-weight updates, autonomous strategy generation or automatic promotion. Native Meta text and image API adapters are included in v0.2; live calls require credentials. No native Muse Video, Vibes or Reels publishing access.




## Visual architecture atlas

Twelve additional repository-hosted SVG diagrams explain the implemented v0.4 design at platform, workflow, data and deployment levels. They are conceptual system diagrams, not product screenshots. The original 22 graphics remain below. All figures use relative paths and are stored in `docs/graphics/`.

### 01 — CineVerse Evolution OS

![CineVerse Evolution OS](docs/graphics/atlas-full-platform.svg)

**System landscape.** Shows the creative runtime, private universe registry, story and media refinement, Meta Muse adapters, cinematic rendering and feedback. The arrows express conceptual integration; the CLI and HTTP surfaces are not a single automated workflow.

### 02 — Story refinement: critique → revise → compare

![Story refinement: critique → revise → compare](docs/graphics/atlas-story-refinement-loop.svg)

**Story refinement.** A fixed canon and evaluator constrain a maximum of two content-revision attempts. Only non-regressing improvements are selected; creative judgment remains with the creator.

### 03 — Creative DNA: versioned narrative knowledge

![Creative DNA: versioned narrative knowledge](docs/graphics/atlas-creative-dna-network.svg)

**Creative DNA graph.** Version, scene and canon references preserve traceable fictional continuity. The current graph export is explicit JSON, not an embedding index.

### 04 — Multimodal image refinement and quality gate

![Multimodal image refinement and quality gate](docs/graphics/atlas-film-quality-gate.svg)

**Image refinement.** Actual-frame pixel checks and optional Muse Spark vision scores compare a baseline and at most one repair candidate. The selected asset is used for cinematic composition.

### 05 — Audience feedback: from consent to pacing

![Audience feedback: from consent to pacing](docs/graphics/atlas-audience-preference-funnel.svg)

**Audience feedback.** Explicit ratings are deduplicated and screened for minimum evidence; pacing recommendations are optional and do not alter model parameters.

### 06 — Universe expansion: persistent approved timeline

![Universe expansion: persistent approved timeline](docs/graphics/atlas-universe-timeline.svg)

**Universe expansion.** Author-defined plot seeds use the last approved episode outcome. Draft review checks the current parent and hash before timeline activation.

### 07 — Cross-film preference evidence

![Cross-film preference evidence](docs/graphics/atlas-cross-film-example.svg)

**Cross-film example.** The illustrative chart makes equal-film weighting concrete. A tie produces no recommendation even when one film has many more voters.

### 08 — Native Meta Muse provider contracts

![Native Meta Muse provider contracts](docs/graphics/atlas-muse-routing.svg)

**Meta Muse gateway.** Fixed official API origin, explicit network consent and separate text, image and vision contracts. Live acceptance testing is still required.

### 09 — Cinematic media pipeline: frames to MP4

![Cinematic media pipeline: frames to MP4](docs/graphics/atlas-render-sequence.svg)

**Cinematic composition.** Approved manifests become normalized still-image segments, concatenated H.264 video and a verified private bundle.

### 10 — Persistent universe and rating data model

![Persistent universe and rating data model](docs/graphics/atlas-workspace-er.svg)

**Data model.** The universe registry uses relational constraints for ratings, film ownership and episode lineage. Its local database is distinct from the HTTP service.

### 11 — Operational trust and deployment boundaries

![Operational trust and deployment boundaries](docs/graphics/atlas-deployment-isolation.svg)

**Operational isolation.** Shows private CLI storage, tenant service storage, optional egress and external deployment responsibilities. The reference has not been production-certified.

### 12 — Capability boundaries and verification status

![Capability boundaries and verification status](docs/graphics/atlas-capability-map.svg)

**Capability status.** Separates committed implementation, limited or unverified capabilities, and deliberately unimplemented functionality.

## v0.4 — Audience-informed cinematic universe

![Audience evidence](docs/graphics/audience-evidence.svg)

A private SQLite registry now accumulates explicit consented ratings for multiple films, computes fixed descriptive audience preference summaries, and supports operator-triggered sequel drafting from a persistent fictional canon. It is not an autonomous AI self-improvement system. No model, source code, evaluator or security policy is modified.

| Feature | Actual scope |
| --- | --- |
| Audience feedback | Deduplicated consented ratings; withdrawal and recalculation |
| Audience-informed content | Optional application of explicit pacing preference to a private episode draft |
| Cross-film evidence | Equal-film weighting, per-film rating summaries, minimum evidence thresholds |
| Universe expansion | One template-generated sequel per author seed, based on last approved event |
| Canon and lineage | Immutable canon, parent-linked drafts, stale-parent prevention |
| Release control | Explicit hash-bound local review; no automatic publishing |
| Continuous improvement of AI capabilities | Not implemented or demonstrated |
| Autonomous recursive AI self-improvement | Not implemented |

![Cross-film evidence](docs/graphics/cross-film.svg)

The fixed preference report uses at least three ratings per film and two eligible films, with an additional ten-percentage-point margin between the leading and second pacing preference. Ratings are descriptive, not a measure of causal improvement. The author chooses whether to apply the preference to the next draft. No behavioral targeting or model training.

![Universe lineage](docs/graphics/universe-lineage.svg)

### Universe episode lifecycle

```text
flowchart LR
  C[Immutable canon] --> D[Private episode draft]
  P[Last approved outcome] --> D
  S[Author plot seed] --> D
  A[Optional explicit audience preference] --> D
  D --> R{Creator review}
  R -->|Approve current parent and hash| T[Approved timeline]
  R -->|Reject| X[Retain rejected draft]
  T --> M[Editable cinematic manifest]
```

```bash
python -m cineverse.universe --db universe.db create --input examples/universe-canon.json
python -m cineverse.universe --db universe.db insights --universe UNIVERSE_ID
python -m cineverse.universe --db universe.db draft --universe UNIVERSE_ID --input examples/episode-seed.json --use-audience-preferences
```

Each new episode is private and requires an author-defined goal, obstacle and outcome. A fixed template references the last approved event and canon facts. An explicit reviewer operation promotes it to the approved timeline, after which a manifest can be exported for the existing rendering pipeline. The CLI is a trusted-operator local workspace, not a multi-tenant public service. Historical evidence snapshots contain aggregates, not audience identifiers; retention requires operator procedures.

See [Cinematic universe architecture, data model, preference calculation, API and runbook](docs/UNIVERSE.md) for the full lifecycle, limitations and validation plan.

## v0.3 — Self-evolving stories and creative media drafts

![Creative content evolution](docs/graphics/creative-evolution.svg)

CineVerse now supports bounded, per-artifact refinement of fictional story drafts and generated cinematic stills. It keeps the world and character canon fixed, records all story revisions, compares candidate content under fixed criteria, and creates a private animatic from selected frames. The AI runtime, models, policies and evaluators do not modify themselves.

| Component | Implementation |
| --- | --- |
| Story evolution | Fixed canon, scene identities, bounded candidate revisions, lineage |
| Narrative critic | Fixed structural and lexical rubric; semantic review remains human |
| Screenplay repair | Offline template repair or opt-in native Muse Spark prose revision |
| World continuity | Canon fact references and shared scene anchors |
| Creative DNA graph | Export of version, scene and canon relationships |
| Visual critic | FFmpeg pixel checks plus optional actual-image Muse Spark evaluation |
| Scene refinement | One repair candidate per failing shot, strict non-regression selection |
| Cinematic output | Selected stills rendered to verified private H.264 animatic |
| Audience evaluation | Human version-specific ratings and notes |
| Autonomous AI self-modification | Not implemented; content revisions only |

![Story evolution](docs/graphics/story-lineage.svg)

### Story design

The creator supplies a fictional canon: protagonist, world, goal, obstacle, resolution and named facts. Scene identity and order remain stable across revisions. A deterministic evaluator records individual checks and weaknesses. Up to two candidate drafts may be produced using template repair or a live Muse call. Only strict, non-regressing structural gains select a candidate. The output includes all drafts, hashes, parent relationships, selected story, creative graph and editable shot manifest. A creator must review meaning and rights; higher structural scores do not establish better artistic prose.

```text
flowchart TD
  C[Fixed canon and initial draft] --> E[Fixed story critic]
  E --> R[Bounded content revision]
  R --> V[Validate schema and scene identities]
  V --> G{Strict gain without regression?}
  G -->|Yes| P[Select improved private draft]
  G -->|No| B[Keep previous draft]
  P --> L[Version and canon graph]
  B --> L
  L --> H[Human review and manifest]
```

```bash
python -m cineverse.creative story --input examples/evolving-story.json --output output/story
# With MODEL_API_KEY configured:
python -m cineverse.creative story --input examples/evolving-story.json --output output/live-story --muse --allow-network
```

![Visual refinement](docs/graphics/visual-refinement.svg)

### Media refinement and multimodal feedback

Muse Image produces a baseline frame per shot. Fixed pixel metrics detect exposure, clipping, contrast and horizontal edge signal. Optionally, Muse Spark receives the actual PNG and previous selected frame, scoring composition, lighting, alignment and visible continuity. One repair candidate per failing shot is evaluated against the original brief, and only selected if the measured quality improves without regressing enabled checks. The fixed repair instruction uses rubric keys only, not arbitrary model-generated instructions. Selected frames become an MP4 through the existing FFmpeg pipeline. Native neural motion synthesis is not included.

```bash
# Review the generated manifest first; the next command makes paid calls.
python -m cineverse.creative media --manifest output/live-story/manifest.json --output output/refined-film --muse --vision-review --allow-network
```

Network call limits: 2 story revisions; for media at most 12 image calls plus 12 optional visual critiques. No background loops, automatic retries or publication. The CLI works locally; it does not expose a new HTTP endpoint.

![Creative review](docs/graphics/creative-review.svg)

### Human preference and creative evidence

A human can rate a specific story version on story quality, visual quality, continuity and originality. Ratings and notes are stored in a separate local evidence bundle with a report hash. They do not automatically alter the model, evaluator or strategy. The graph records version and scene relationships, not learned embeddings. The story critic is a structural proxy; image ratings are subjective and require creator verification.

Read the detailed [Creative Evolution system design and runbook](docs/CREATIVE_EVOLUTION.md) for the fixed contracts, budgets, data model, review workflow, security and test plan. Live Meta integration still requires authorized credentials. The CI run and real media acceptance must be verified before production claims.

## v0.2 — Native Muse and cinematic studio

![Native Muse architecture](docs/graphics/native-muse.svg)

The new standalone studio CLI implements documented Meta Model API text completion and image generation at the official HTTPS origin. Muse Spark 1.3, Wonder 1.0 (preview) and Ember 1.0 support creative direction; Muse Image 1.0 produces still frames. No credentials have been supplied for live testing, so native protocol implementation is not an assertion of successful account access. See [Meta Model API documentation](https://dev.meta.ai/docs/overview).

| Capability | Scope |
|---|---|
| Native text endpoint | Explicit operator request, fixed official URL |
| Native image endpoint | One generated image per approved shot, inline PNG |
| Offline media rendering | Procedural frames, cinematic camera motion, real H.264 MP4 |
| Muse-assisted rendering | Generated stills animated and assembled locally; requires API key |
| Native neural video generation | Not implemented; no documented video generation endpoint verified |
| Creative experiments | Human-authored strategy comparison and independent approval |
| Autonomous recursive self-improvement | Not implemented; no autonomous model or system modification |

![Cinematic rendering](docs/graphics/cinema-render.svg)

```text
sequenceDiagram
  participant H as Human creator
  participant S as Studio CLI
  participant M as Meta Model API
  participant F as FFmpeg
  participant V as FFprobe
  H->>S: Reviewed shot manifest
  opt Explicit paid provider consent
    S->>M: One image request per shot
    M-->>S: Inline PNG
  end
  S->>F: Local image files and fixed filter
  F-->>S: H.264 MP4
  S->>V: Validate dimensions, codec and duration
  V-->>S: Verification metadata
  S-->>H: Private MP4 and hashed manifest
```

Local run (install FFmpeg with libx264 and ffprobe):

```bash
python -m cineverse.studio render --manifest examples/lunar-garden.json --output ./output/lunar
```

After configuring MODEL_API_KEY, explicitly opt in:

```bash
python -m cineverse.studio direct --model muse-spark-1.3 --brief "Original fictional lunar garden" --allow-network
python -m cineverse.studio render --manifest examples/lunar-garden.json --output ./output/muse-lunar --muse --allow-network
```

A director response is untrusted text for human review, not an executable workflow. The creator authors a manifest before rendering. The renderer produces silent animatics with fixed camera motion, not full motion synthesis. It validates duration, dimensions and codec, and saves hashes and frames to a private output bundle.

![Media trust boundaries](docs/graphics/media-security.svg)
![Evolution scope](docs/graphics/evolution-boundary.svg)

The research plane remains fixed and human-controlled: the existing strategy comparison, evidence registry and reviewer gate remain independent of media generation. No autonomous modification of source, evaluators, model weights or security controls. See [studio system design, API contract and runbook](docs/STUDIO.md) for request limits, provider verification, failure modes and deployment obligations.

## Contents
- [Experience architecture](#experience-architecture)
- [Runtime and creative specialists](#runtime-and-creative-specialists)
- [Graph memory](#graph-memory)
- [Creative experiment laboratory](#creative-experiment-laboratory)
- [Evaluation and governance](#evaluation-and-governance)
- [Storage and reliability](#storage-and-reliability)
- [Meta adaptation](#meta-adaptation)
- [API and deployment](#api-and-deployment)
- [Verification and limitations](#verification-and-limitations)

## Experience architecture

![Five experiences](docs/graphics/domains.svg)

| Domain | Creative specialists | Output |
|---|---|---|
| Personalized cinema | Story, casting, personalization, world, camera | Original character-led cinematic plan |
| Film studio | Writer, production design, camera, sound, editor | Shot and audio direction |
| Social cinema | Ensemble, collaboration, branches, premiere, consent | Private collaborative story plan |
| Reels universe | Hook, episode, continuity, vertical editor, caption | Portrait-oriented short-form plan |
| Nostalgia | Curator, era design, story, archive rights, montage | Fictionalized memory-inspired plan |

These are deterministic specialist roles in a fixed Python orchestrator, not separate autonomous LLM agents. All domain HTTP routes return structured text plans. The separate v0.2 studio CLI can render an approved shot manifest to an actual MP4 animatic. Reference clients can integrate the JSON contract into the earlier CineVerse experience UI.

## Runtime and creative specialists

![Creative runtime](docs/graphics/runtime.svg)

A bearer credential maps to a configured tenant and role. The API validates bounded inputs, enforces consent, retrieves scoped evidence, reads an approved creative strategy and runs the selected domain. The fixed director builds a scene list, camera direction, narrative and sources. No model or user content can invoke shell commands or modify the runtime. The response carries the strategy version and source IDs. A separate optional network adapter can request a human-reviewed critique from an operator-configured HTTPS text model; it is not part of the release evaluator.

```text
sequenceDiagram
  participant U as Creator
  participant A as API
  participant G as Graph
  participant R as Registry
  participant D as Director
  U->>A: POST /plans (brief, domain, consent)
  A->>R: Read active strategy
  A->>G: Retrieve tenant evidence
  A->>D: Fixed specialist pipeline
  D-->>U: Structured plan and provenance
```

## Graph memory

![Creative knowledge graph](docs/graphics/graph.svg)

Memory nodes store consented creator facts, fictional-world rules, character descriptions and creative preferences. Typed relationships connect nodes within a tenant. The retrieval engine ranks lexical matches, expands neighbors at most two hops, and emits a bounded source list. This is a lexical GraphRAG baseline, not semantic vector retrieval. In deterministic mode retrieved texts inform the plan's continuity notes; the optional critique endpoint does not send stored personal memory. Never treat stored text as instructions. Tenant purge deletes all tenant content including registry and evidence; external backups require separate retention policies.

## Creative experiment laboratory

![Experiment lifecycle](docs/graphics/experiments.svg)

The creator explicitly authors a declarative strategy: scene count, visual pacing, source limit, and aspect ratio behavior. Candidates are immutable and evaluated against a frozen synthetic corpus spanning all five domains. The evaluator records baseline and candidate per-case checks, aggregated scores and baseline version. No production creator data enters the benchmark. No automated optimization or self-modification takes place.

A separate reviewer explicitly approves an eligible candidate. Promotion uses a transaction and compares the current baseline to the recorded evaluation; stale evidence cannot activate a strategy. Rollback only selects previously approved versions. Creator feedback is recorded as descriptive evidence, not automatically used to tune the system.

## Evaluation and governance

![Evaluation gates](docs/graphics/gates.svg)

The fixed benchmark scores structural validity, required domain scene count, format, consent and source bounds. This is functional testing rather than a validated measure of narrative artistry or engagement. Independent held-out datasets, diverse human ratings, copyright and likeness verification, red-teaming and statistical uncertainty are necessary before deployment. A candidate must strictly improve aggregate score and must not regress on any benchmark case. Human approval remains necessary even when all checks pass.

Consent is an explicit user assertion, not proof of legal rights. Do not use unauthorized likenesses, copyrighted material or private social histories. No publishing, external social actions, account access or background data collection are implemented. Review actual content and rights before rendering or sharing.

## Storage and reliability

![Data model](docs/graphics/storage.svg)

SQLite WAL with per-request connections, foreign keys, parameterized SQL, bounded queries and explicit write transactions. Tenant IDs are server-derived. An immutable strategy version stores a content hash. Experiment evidence includes baseline, candidate and fixed benchmark identifier. Audit rows capture actor role, event and target. Audit is operational, not tamper-proof. Feedback is private to the tenant. The single-node reference is not load-tested; PostgreSQL, queueing, object storage and distributed tracing are proposed production extensions, not deployed capabilities.

| Entity | Invariant |
|---|---|
| memory | tenant + node ID; consent required |
| edges | both endpoints belong to tenant |
| strategies | immutable version + content hash |
| active | one strategy pointer per tenant |
| experiments | immutable baseline/candidate evidence |
| approvals | explicit reviewer release/rollback |
| feedback | references a stored plan |
| audit | timestamped role and action |

## Meta adaptation

![Meta integration boundary](docs/graphics/meta.svg)

The runtime has no dependency on private Meta APIs. The v0.2 studio additionally calls documented public Meta Model API text and image endpoints with an operator key. A configurable text critique adapter accepts a fixed operator-configured HTTPS chat-completions URL and model ID. Only explicit consent permits network requests. Actual Muse API compatibility, access, schemas, authentication and quotas must be verified against official provider documentation before use. Muse Image is now available through the studio adapter; Muse Video, Vibes, Instagram Reels, Facebook and wearable contexts remain integration targets; no publishing is implemented. An authorized integration should use scoped tokens, per-asset rights metadata, human release approval, idempotent callbacks and deletion contracts.

## API and deployment

Python 3.11+, standard library for the service; studio rendering additionally requires FFmpeg and ffprobe. Start locally:

```bash
export CINEVERSE_CREATOR_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
export CINEVERSE_REVIEWER_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
python -m cineverse
# separate terminal with the same environment
curl -H "Authorization: Bearer $CINEVERSE_CREATOR_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"domain":"reels","brief":"An original lunar garden story","consent":true}' \
  http://127.0.0.1:8080/plans
python -m unittest discover -s tests -v
```

| Method | Path | Role |
|---|---|---|
| GET | /health | public, liveness only |
| GET | /status | authenticated |
| POST | /memory | creator |
| POST | /edges | creator |
| POST | /plans | creator |
| POST | /feedback | creator |
| POST | /strategies | creator |
| POST | /evaluate | creator |
| POST | /approve | reviewer |
| POST | /rollback | reviewer |
| POST | /critique | creator, explicit network consent |
| DELETE | /tenant | reviewer |

See [API examples](docs/API.md), [system design](docs/SYSTEM_DESIGN.md), [threat model](docs/SECURITY.md), and [operations](docs/OPERATIONS.md).

## Verification and limitations

CI executes standard-library unit and HTTP integration tests. See the Actions tab for actual results. The container runs as a non-root user; mount writable storage and set strong, distinct credentials. Default listening address is loopback. A real deployment requires TLS, identity federation, tenant provisioning, admission controls, monitoring, backup verification, independent security review and load tests. This repository deliberately does not claim official Meta integration, autonomous recursive intelligence improvement, neural video generation or production certification. Local MP4 animatic rendering is provided by the studio.

## Architecture gallery

![Deployment](docs/graphics/deployment.svg)
![Feedback boundary](docs/graphics/feedback.svg)
![Trust boundaries](docs/graphics/security.svg)

## Repository layout

```text
cineverse/          fixed runtime, database, HTTP API, provider adapter
tests/              functional and HTTP tests
docs/graphics/      original SVG architecture diagrams
docs/               API, system design, security and operations
.github/workflows/  CI
Dockerfile          non-root reference container
```

## Commercial, studio and celebrity video intelligence — system design

**Focus:** Cross-film evidence, bounded narrative evolution and creative review.

The existing fictional-world canon, story and image revision, fixed evaluators, consented audience preferences, persistent private universe registry and bounded strategy experiments remain the foundation. Audience-informed video reports may be reviewed alongside those records, but there is no automatic join to the universe database, autonomous strategy promotion, source rewriting, model-weight update or recursive intelligence improvement. The shared creator commerce and studio acquisition modules are not installed in this repository; authorized releases and royalty workflows belong to the other CineVerse repositories.

![Repository-specific rights and production workflow](docs/graphics/readme-rights-workflow.svg)

### Commercial scope

This repository does not contain the actor licensing catalogue, public upload, revenue/royalty or acquisition modules. Use the independent [creator commerce repository](https://github.com/suhasagg/CineVerse-Agentic-Entertainment-OS) or [studio acquisition repository](https://github.com/suhasagg/Agentic-Entertainment-and-Creator-Intelligence-OS-for-Netflix) for those separate workflows. Existing fictional-world canon, bounded creative critique and consented cross-film audience preferences are not celebrity licence grants. No automatic external release or settlement is supplied.

### Video intelligence and celebrity creative analytics

![Video intelligence feedback architecture](docs/graphics/video-intelligence.svg)

See [baseline implementation](video_intelligence.py), [video intelligence architecture](docs/VIDEO_INTELLIGENCE.md), [advanced implementation](video_intelligence_advanced.py) and [advanced runbook](docs/ADVANCED_VIDEO_INTELLIGENCE.md).

![Revision-bound video intelligence workflow](docs/graphics/readme-intelligence-workflow.svg)

The modules operate on an explicitly authorized performer/creator/project/revision and exact local video hash. They use a private SQLite evidence ledger. Imported reports are tied to platform, channel, remote video ID, date window and evidence hash. Report periods cannot overlap for the same remote video; a remote ID cannot be attached to a different video revision. The operator must validate report semantics, permissions and source authenticity.

#### Video, scene and audience intelligence

| Capability | Implementation and interpretation |
|---|---|
| Video understanding | FFprobe stream, duration and resolution metadata; FFmpeg sampled grayscale frames; optional configured vision model analyzes up to ten scenes, three sampled frames per scene. This is not continuous video/audio understanding. |
| Scene segmentation | Operator-provided contiguous timestamp manifest plus sampled hard-cut candidates. Not exact automated shot boundary detection. |
| Cinematic quality | Dark/bright frame fractions, frame differences, sampled audio levels and missing-audio checks. Annotated continuity, visual artifact and sound findings are reviewed by a human. |
| Audience retention | Timestamp samples mapped to scene starts/ends with bounded tolerance. Large observed drop-offs produce draft recommendations; not causal attribution or unique-viewer survival. Repeated viewing can exceed 100%. |
| Engagement and watch duration | Actions per view and average watch seconds; completion rate only if supplied with compatible definition. No invented or cross-platform-equivalent metrics. |
| Audience sentiment | Aggregate English lexical positive/negative/unknown proxy; raw feedback is not persisted. No validated multilingual or emotion model. |
| Celebrity brand intelligence | Authorized performer ID, genre and scene tags plus reviewed brand safety annotations. No biometric recognition, sensitive inference or automatic reputation scoring. |
| Narrative intelligence | Scene-tagged outcomes, dialogue/action/hook/ending comparisons and evidence-backed edit suggestions. |
| Trailer, product placement and sport | Tagged scene and review evidence for editorial assessment; no automatic sports action recognition, ad conversion attribution or endorsement verification. |
| Multilingual and digital-actor quality | Reviewed subtitle, dubbing and consistency notes. No automatic translation, likeness matching or audio semantic quality model. |
| Safety and copyright | Reviewed human/model annotations; a hold blocks draft refinement. No automatic copyright matching or safety certification. |
| Commercial performance | Imported revenue, per-thousand-view rate and creator dashboard. Use the separate commercial ledger for finalized payable receipts where installed. |
| Historical trends | Descriptive completion baselines across at least five distinct videos. Not an expected future revenue estimate. |

#### Semantic creative memory and retrieval

The lexical graph links performer, franchise, genre, scenes and metric IDs. The advanced layer sends explicitly approved sampled frames to a configured vision endpoint; structured observations remain unreviewed until operator approval. Reviewed scene descriptions are embedded using a configured embedding API. Normalized cosine search retrieves up to ten distinct scene hits with their report IDs and contextual evidence. This is actual dense-vector retrieval plus evidence links, not a distributed GraphRAG database, automatic LLM legal reasoning or fully autonomous creative learning.

#### Predictive intelligence

The training path estimates the probability of reaching a specified views threshold within a fixed 1–90 day horizon, using only pre-release metadata features (duration, scene count, exposure, cut candidates and audio presence). It requires at least 100 distinct videos with authorized reports covering a consistent horizon; the chronological 60/20/20 train, calibration and test split must contain both target classes. A regularized logistic model is calibrated on the middle split and evaluated on held-out Brier score and reliability bins against a training-prevalence baseline. Inference is held when the candidate does not beat that baseline. No trained celebrity model, demonstrated commercial accuracy, prospective validation, causal predictor or revenue forecast is supplied.

#### Creative refinement and experimentation

1. Register a rights-cleared rendered version and import authorized metrics.
2. Examine scene-level retention, aggregate feedback, quality checks and reviewed safety annotations.
3. Approve a draft direction and preserve a hash of the evidence report.
4. Explicitly authorize a new FFmpeg clip variant; recheck the input hash and rights, block unresolved holds, write a new private MP4 without overwriting the source.
5. Register the revised video as a distinct revision. New generated scenes can be produced separately using existing authorized creative workflows; the intelligence module does not automatically invoke generation providers.
6. Run a private controlled experiment with consented participants, stable pseudonymous randomized assignment, participant cap and one verified binary completion outcome per assignment. Delivery of the assigned video is manual.
7. Compare completion differences and an approximate unadjusted 95% interval only when sample/completeness checks pass. No automatic rollout or claims of causal improvement from observational data.
8. Review and approve the next brief, then repeat with new measured outcomes.

The refinement path edits actual video bytes for a trimmed variant. It does not generate replacement scenes, rewrite models, autonomously optimize the runtime or publish externally.

#### Platform reporting and portal

- YouTube Analytics adapter: desktop OAuth read-only scope, raw aggregate and retention reports for an authorized video. Operator maps response columns and converts units; live channel access required.
- Meta Graph adapter: configured Graph API version, authorized token, verified media ID and metric field list; raw response requires explicit normalization. No native Meta A/B traffic control.
- Studio reporting: authorized aggregate import only; no Netflix private audience data or streaming telemetry connection.
- Read-only authenticated local portal: loopback-bound HTTP, token-to-creator mapping, HTML dashboard and JSON report endpoints; ownership checks and no state-changing routes. No public multi-tenant celebrity SaaS, browser login or production identity service.

### System design and data boundaries

| Layer | Responsibility |
|---|---|
| Existing creative studio | Planning, specialist agents, media generation adapters, assembly, existing approvals and manual handoff. |
| Rights/consent boundary | Verify permission and provenance outside the app; scope actor, asset, project, revision and external processing. |
| Evidence storage | SQLite transactions and immutable IDs for registered videos, reports, annotations, semantic observations, embeddings, models, edits, trials, assignments and outcomes. |
| Media inspection | Bounded local FFprobe/FFmpeg operations, optional external vision/embedding calls with explicit consent. Untrusted media requires sandboxing. |
| Analysis | Deterministic statistics, reviewed annotation holds, graph retrieval and descriptive/predictive evaluation. |
| Human-controlled actions | Review model observations, explicitly authorize private edits and experiments, independently approve distribution. |
| Presentation | JSON reports, private HTML summaries, read-only local portal and linked architecture gallery. |

### Run and validate

From the repository root, use Python 3.10+ for these independent modules (the existing creative runtime may require a newer Python version), FFmpeg and FFprobe for local media analysis. Keep the ledger, tokens, client secrets, real videos and private data outside the checkout.

```sh
python video_intelligence.py --help
python video_intelligence_advanced.py --help
python video_intelligence.py --db /private/creative.db report --video VIDEO_ID --metric REPORT_ID
python video_intelligence.py --db /private/creative.db dashboard-html --creator CREATOR_ID > /private/dashboard.html
python video_intelligence_advanced.py --db /private/creative.db serve --port 8787
python -m unittest discover -s tests -p 'test_video_intelligence*.py'
```

For the portal configure VIDEO_PORTAL_TOKENS as a map of strong tokens to creator IDs. Configure VIDEO_OPENAI_API_KEY, VIDEO_VISION_MODEL and VIDEO_EMBED_MODEL only after confirming external processing permission and provider access; configure VIDEO_META_TOKEN and VIDEO_META_GRAPH_VERSION for authorized Meta reporting. Complete JSON fixture schemas, example commands, scope, limitations and review steps are in the linked runbooks and tests.

### Verification and production readiness

The committed baseline and advanced modules include regression tests for retention, feedback, duplicate periods, rights holds, experiment comparison, ownership scope, private trial assignment, model fitting and semantic evidence search. These use synthetic data and mocked media/provider paths where applicable. A committed test is not proof of a passing test run. Check GitHub Actions and run local tests before relying on the implementation.

**Still required:** full video/audio semantic models, automatic rights-reviewed replacement-scene generation, native platform A/B traffic allocation, validated production forecasting, live provider acceptance tests, signed rights verification and revocation/deletion workflows, secure production identity and tenant isolation, media sandboxing, scaling and privacy controls. No independent production certification, actual celebrity agreement, direct Netflix integration, guaranteed monetization or automated payment is claimed.


## Copyright and Monetization Compliance Engine

![Copyright and monetization compliance control plane](docs/graphics/compliance-workflow.svg)

[Compliance runbook and authoritative policy references](docs/COMPLIANCE.md) · [Implementation](compliance.py) · [Regression fixtures](tests/test_compliance.py)

A separate trusted-operator compliance ledger binds a current, independently reviewed policy snapshot and asset permissions to an exact final video and release manifest. All applicable checks must pass; missing evidence, expired or superseded snapshots, revoked rights, unresolved claims, wrong scope or changed media hold release. This is a conservative internal workflow, not a legal determination or platform approval.

| Policy / control | Current implementation |
|---|---|
| YouTube Partner Program | Review current account eligibility and monetization access using official evidence; no threshold-only approval. |
| Reused and inauthentic content | Evidence-backed originality and channel review distinct from copyright; local reference candidate screening. |
| Meta Partner and Content Monetization | Account/program standing, originality, IP, brand and native labeling review. |
| Runway commercial usage and terms | Review generation/provider terms, usage restrictions and applicable branding; third-party rights remain separate. |
| Copyright infringement detection | Local SHA-256 and sampled visual average-hash matching against authorized references; candidates, not infringement determinations. |
| Celebrity digital replica and voice | Separate scoped likeness and voice grants with reviewer, expiry, territory and evidence. |
| Music and soundtrack | Composition/synchronization and master-recording grants both required when music is declared. |
| Trademark and publicity | Explicit brand-use grant when declared; no deceptive endorsement; territorial legal review. |
| Advertising suitability and eligibility | Independent review of final content and platform suitability, not guaranteed ad revenue. |
| AI disclosure and sponsorship | Explicit declarations; native label/readiness required when applicable; public YouTube adapter sends supported fields. |
| C2PA and provenance | Exact video hash, reviewed external verifier report and manifest digest; failed verification blocks release. Not native C2PA cryptographic validation. |
| DMCA notice, takedown and counter-notice | Local case state machine and verified legal closure; unresolved copyright, voice, trademark or other claims hold affected assets. No automated legal notices or statutory deadline calculation. |
| Revenue disputes | Claim and resolution ledger with verified evidence; no payment escrow or automatic reversal. |
| Policy version tracking | Immutable operator-reviewed sources, version/retrieval date, expiry and evidence hash; newer applicable snapshot requires fresh review. No web crawler. |
| Jurisdiction and territorial compliance | Explicit reviewed jurisdiction checks and scope; worldwide rights required for public social publishing without geofencing. |
| Invalid advertising traffic | Authorized daily aggregate view and click-ratio anomaly triage; review required, not verified bot detection. |

### Repository integration

The compliance ledger and gate are available for independent operator review of exports and subsequent creative releases. This repository still has no public publishing, actor transaction marketplace or royalty settlement engine; it does not automatically invoke the commercial release paths in the other repositories.

Set `CINEVERSE_COMPLIANCE_DB` for the integrated release paths. Use a separate private database from the commercial ledger. Run `python compliance.py --help` and `python -m unittest discover -s tests -p test_compliance.py`. Real policy reviews, signed licences, permissioned references, channel evidence, provider credentials and external legal/technical validation are required. No automatic Content ID, legal service, platform-approved monetization, C2PA signing, real royalty payment, or production certification is claimed. All existing README graphics and detailed creative intelligence documentation remain intact.
