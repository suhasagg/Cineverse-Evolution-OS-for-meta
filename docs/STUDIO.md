# CineVerse Studio — v0.2 design and runbook

## Native provider contract

Official Meta documentation:
- https://dev.meta.ai/docs/overview
- https://dev.meta.ai/docs/cookbook/quickstart-chat-completions
- https://dev.meta.ai/docs/image-generation

The studio uses the official fixed HTTPS origin api.meta.ai, bearer MODEL_API_KEY and two documented paths. Muse Spark 1.3, Muse Wonder 1.0 (preview) and Muse Ember 1.0 are explicitly selectable text models. Muse Image 1.0 provides PNG frames. Actual availability depends on account and region. No native video generation endpoint is assumed. The adapter does not support consumer Muse sessions, Vibes, private APIs or social posting.

![Native provider](graphics/native-muse.svg)

Network access is an explicit operator decision per command. No fallback to third-party servers. Redirects and environment proxies are disabled; image responses are bounded and must be inline base64 PNG with bounded declared dimensions. The adapter sends no tools with text requests and explicitly disables image search, web search and shell in image requests. No automatic retries on paid operations; a timeout may have incurred provider cost. No credentials in source or logs. Provider output is untrusted.

## Private film rendering

![Media pipeline](graphics/cinema-render.svg)

The author approves a JSON manifest of up to six original or licensed shot prompts, each two to ten seconds. A single run generates either procedural stills locally or one Muse image per shot. FFmpeg creates 24fps H.264 video with fixed slow camera zoom, normalized aspect ratio, and concatenated cuts. FFprobe checks codec, dimensions and duration. The bundle contains film.mp4, still frames and manifest.json with SHA-256 hashes. There is no audio, character motion synthesis, lip sync, shot-to-shot identity guarantee or neural video generation. This is a real playable cinematic animatic rather than a text storyboard.

The render process is invoked only by a trusted operator, not by HTTP users. Run it in an isolated non-root container with CPU, memory, filesystem and egress limits. FFmpeg is an input parser and must be patched. The destination must be private and not already exist; use a trusted parent directory. Failed work is removed from the temporary workspace. In-flight paid requests cannot be undone. The local filesystem bundle does not automatically follow tenant database deletion; manage its retention separately.

## Quick start

Install Python 3.11+ plus FFmpeg (with libx264) and ffprobe.

    python -m cineverse.studio render --manifest examples/lunar-garden.json --output ./output/lunar
    ffprobe -v error -show_format ./output/lunar/film.mp4

For Meta calls, set MODEL_API_KEY in your shell or secret manager. Do not commit it.

    python -m cineverse.studio direct --model muse-spark-1.3 --brief "Original fictional moon garden" --allow-network
    python -m cineverse.studio render --manifest examples/lunar-garden.json --output ./output/muse-lunar --muse --allow-network

The director returns draft text only. Review and manually author the manifest before rendering. Review every resulting frame and verify rights before any external distribution.

## Creative evaluation

![Research and release boundary](graphics/evolution-boundary.svg)

The existing immutable strategy registry and fixed synthetic evaluator remain separate. The optional local compare CLI accepts a human-authored declarative candidate and computes descriptive checks; no promotion or model updates occur. The service retains independent reviewer approval and rollback. No autonomous self-improvement, self-authored policy, recursive source rewriting or self-generated system configurations are implemented. Do not interpret structural scores as artistic quality or model capability improvement.

    python -m cineverse.studio compare --candidate '{"scenes":3,"pacing":"balanced","sources":3,"format":"domain"}'

## Test and acceptance plan

Mock API tests verify URL, payload, explicit consent and rejection of URL-only image results. Local media tests use procedural stills and check playable H.264 output, duration, metadata and overwrite protection. Live acceptance requires authorized Meta credentials, a known original prompt, account quota and human inspection of generated images. The mock transport is not evidence of live integration. Production deployment additionally requires sandboxing, audit and metrics, data retention, load tests and independent security review.
