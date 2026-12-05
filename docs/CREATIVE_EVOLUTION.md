# Creative content evolution — v0.3

## Scope and product contract

The engine iterates on an individual fictional story or a shot's visual asset, not on the AI system that generates them. Fixed evaluator code, model IDs, tool access, network destinations and release policies never change in a refinement run. No training, self-modification, continuous background execution or automatic publishing. This is a production-oriented reference, not a certified service.

![Story and media planes](graphics/creative-evolution.svg)

## Story evolution architecture

A creator provides an immutable world/character canon: protagonist, world, goal, obstacle, ending and named facts. The fictional draft consists of three to six identified scenes. Each scene carries a beat, prose, goal, conflict, outcome and fact references. Exact schemas and bounds reject unknown fields and references. The fixed critic records global and scene-level checks for setup/conflict/resolution, canon anchors, fact references, narrative structure and distinct scene text. These are structural/lexical proxies, not an understanding of plot semantics or proof of artistic quality.

![Story lineage](graphics/story-lineage.svg)

Offline mode repairs missing structural fields and inserts canon-grounded template prose; this is not an LLM. Live mode requests a JSON prose revision from the fixed Muse Spark 1.3 endpoint, using only canon, draft and structural weaknesses. A candidate cannot change scene identities or their order. Each accepted candidate must improve the fixed score without regressing any previously passing check. Maximum two candidates per invocation; stop on rejection or complete checks. A model failure aborts without publishing a partial bundle. The result contains every candidate including rejected drafts, content hashes, parent hashes, score vectors and selected draft. Canon hash is recorded independently. Semantic contradictions and artistic quality still need human review.

The graph export stores story versions, scenes and named canon facts, with revises, contains and references edges. It is an explicit local creative DNA/lineage graph, not vector GraphRAG or cross-user learning. The selected draft produces an editable cinematic manifest with shared world and character anchors. Ending is fixed by the author; changing the canon requires a separate input and run. The existing five experience domains can consume the resulting story/manifest as an independent CLI integration; the HTTP routes are unchanged.

## Visual refinement architecture

![Visual evaluation](graphics/visual-refinement.svg)

Each Muse Image shot produces an inline PNG. FFmpeg decodes the image to a 64x64 gray raster and computes fixed exposure, contrast, clipping and horizontal edge-signal checks. These are simplistic technical heuristics; they may penalize intentional low-key lighting or minimal artwork. With explicit --vision-review, the fixed Muse Spark chat endpoint receives the actual candidate image and previous accepted image as inline data URLs; it returns four 0–5 ratings (composition, lighting, prompt alignment, visible continuity) and a note. This is model judgment, not verified human preference, identity recognition, or rights clearance. The first frame has no preceding frame. No critique prose is inserted into generation instructions.

For each failing shot, at most one candidate image is generated using an allowlisted rubric-key suffix while preserving the original prompt. Evaluate the candidate under the same rubric and original brief; select it only if at least one metric improves, no passing technical check regresses and no enabled vision score decreases. Otherwise retain the original. The next shot's continuity reference is the selected previous image. No model is asked to design a new evaluator, new tools, or new generation policies. The resulting selected frames pass through the existing FFmpeg/FFprobe private H.264 pipeline. The report contains per-shot scores and candidate hashes; rejected image bytes are not retained. Offline procedural rendering is available but has no image regeneration or vision critic.

## Call budgets and failure handling

| Operation | Maximum paid requests per run |
| --- | --- |
| Story revision | 2 text calls |
| Media generation | 12 image calls (6 initial + 6 repairs) |
| Optional vision evaluation | 12 multimodal text calls |
| Combined media maximum | 24 calls |

Network consent is explicit per command; credentials come from MODEL_API_KEY. Requests do not retry automatically. A failed call can still incur provider charges. Provider responses are bounded and validated. No arbitrary URLs, tool calls, file paths or executable instructions from the model are accepted. Each local run stages a private directory and only exposes it at the requested destination when complete; the destination must not exist. This assumes a trusted local operator and parent directory. No cross-process resume or distributed scheduling; use an isolated worker and external limits for deployment.

![Review and evidence](graphics/creative-review.svg)

## CLI

Run from repository root with Python 3.11+.

    python -m cineverse.creative story --input examples/evolving-story.json --output output/story

The offline fixture intentionally starts with weak prose. Inspect story-report.json, selected-story.json, creative-graph.json and manifest.json.

After configuring MODEL_API_KEY, explicitly request live story revision:

    python -m cineverse.creative story --input examples/evolving-story.json --output output/live-story --muse --allow-network

Review the story and manifest, and only then render. For actual image-based evaluation, install FFmpeg/ffprobe and use:

    python -m cineverse.creative media --manifest output/live-story/manifest.json --output output/refined-film --muse --vision-review --allow-network

The output includes movie/film.mp4, retained frames, movie/manifest.json and media-report.json. The MP4 is an animatic, not native neural video. The --vision-review switch sends generated images to Meta; check provider retention and rights first. No live API test is implied by implementation. Meta documentation: https://dev.meta.ai/docs/media-understanding and https://dev.meta.ai/docs/cookbook/quickstart-chat-completions.

## Audience evidence

A creator can submit a human rating against a story version via a local JSON file with version, story, visual, continuity, originality (integers 1–5) and note. Run:

    python -m cineverse.creative feedback --report output/story/story-report.json --input review.json --output output/review

This records the rating and report hash in a new private bundle. It does not change model parameters, evaluation thresholds or generation behavior. A future audience study can aggregate consented ratings externally. No simulated audience or validated engagement prediction is implemented.

## Security, reliability and deployment

Run the CLI as a non-root process, with restricted writable storage, no privileged mounts, CPU/memory/time limits and egress restricted to the verified Meta API. Use patched FFmpeg. The model's response is untrusted text, never executed. Bounds are not a substitute for rate limits or quotas. There is no live streaming, background job queue, tenant integration or social release path in this CLI. SQLite tenant purge does not delete local bundles; enforce a separate retention/deletion procedure. Review actual media and rights before external release.

## Verification

Tests cover story score gain, no-regression, canon reference rejection, fixed revision budget, network consent, technical raster checks, mocked candidate acceptance and rejection, mocked image-understanding payload, graph integrity and write-once output. Existing studio tests cover actual local MP4 rendering where FFmpeg is installed. These do not verify artistic quality, factual continuity or live Meta responses. CI results must be checked in Actions. Human testing, independent benchmarks, security assessment and load validation remain required for production.
