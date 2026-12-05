# API contract

All business routes use JSON and a configured bearer token. The standalone launcher provisions one tenant and two roles; the service's credential map supports multiple tenant mappings in an embedding application. No client-supplied tenant ID is trusted. HTTP 400 indicates validation failure, 401 authentication, 403 role denial, 409 stale or ineligible approval, 413 oversize body, 415 invalid media type. Unexpected database failures return 500 without internal details.

## Example lifecycle

1. POST /memory with {"kind":"world","text":"The lunar garden glows at dusk","consent":true}. Save returned id.
2. POST /memory with {"kind":"character","text":"A gardener robot","consent":true}.
3. POST /edges with {"src":"FIRST_ID","dst":"SECOND_ID","relation":"appears_in"}.
4. POST /plans with {"domain":"cinema","brief":"A lunar garden adventure","consent":true}.
5. POST /feedback with {"plan_id":"PLAN_ID","rating":4,"note":"Prefer a clearer middle beat"}.
6. POST /strategies with {"strategy":{"scenes":3,"pacing":"balanced","sources":3,"format":"domain"}}.
7. POST /evaluate with {"candidate":"STRATEGY_ID"}. Inspect per-case checks and benchmark scope.
8. With reviewer token, POST /approve with {"experiment":"EXPERIMENT_ID"}.
9. GET /status shows active strategy. POST /rollback with {"version":"baseline"} reverts using reviewer token.
10. DELETE /tenant with reviewer token purges tenant rows.

Optional POST /critique takes {"brief":"An original story","network_consent":true}; the provider receives only this explicitly supplied text and static system instruction. A response is a draft critique, never an approval or executable operation.

Valid domains: cinema, film, social, reels, nostalgia. Valid pacing: balanced, reflective, rapid. Scene count 2–6, source count 1–8. Formats: landscape or domain. All plans are private drafts.
