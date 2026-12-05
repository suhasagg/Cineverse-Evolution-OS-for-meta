"""Fixed, deterministic creative planning and functional evaluation."""
import re
import hashlib
import json

DOMAINS = {
    "cinema": ("story", "casting", "personalization", "world", "camera"),
    "film": ("writer", "production_design", "camera", "sound", "editor"),
    "social": ("ensemble", "collaboration", "branches", "premiere", "consent"),
    "reels": ("hook", "episode", "continuity", "vertical_editor", "caption"),
    "nostalgia": ("curator", "era_design", "story", "archive_rights", "montage"),
}
DEFAULT = {"scenes": 2, "pacing": "balanced", "sources": 2, "format": "landscape"}
BENCHMARK = "creative-structure-v1"

class Invalid(ValueError):
    pass

def string(value, limit=2000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise Invalid("invalid text")
    return value.strip()

def integer(value, lo, hi):
    if type(value) is not int or not lo <= value <= hi:
        raise Invalid("integer outside bounds")
    return value

def consent(value):
    if value is not True:
        raise Invalid("explicit consent required")

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def digest(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()

def strategy(obj):
    if not isinstance(obj, dict) or set(obj) != set(DEFAULT):
        raise Invalid("exact strategy fields required")
    integer(obj["scenes"], 2, 6)
    integer(obj["sources"], 1, 8)
    if obj["pacing"] not in ("balanced", "reflective", "rapid"):
        raise Invalid("unknown pacing")
    if obj["format"] not in ("landscape", "domain"):
        raise Invalid("unknown format")
    return dict(obj)

def tokens(text):
    return set(re.findall(r"\w+", text.casefold()))

GUIDANCE = {
    "cinema": ("Introduce protagonist and desire", "Show a consequential choice", "Resolve the original emotional arc"),
    "film": ("Establish geography and lighting", "Cover conflict with complementary shots", "Resolve with motivated edit and sound"),
    "social": ("Introduce each consenting participant", "Present a shared fictional decision", "Offer a private premiere and alternate ending"),
    "reels": ("Establish a visual hook", "Deliver the central beat", "End with a concise payoff"),
    "nostalgia": ("Frame an explicitly fictional recollection", "Develop era-inspired details", "Close with a reflective montage"),
}

def plan(domain, brief, s, memory, allowed):
    consent(allowed)
    if domain not in DOMAINS:
        raise Invalid("unknown domain")
    brief = string(brief)
    s = strategy(s)
    memory = memory[:s["sources"]]
    aspect = "9:16" if s["format"] == "domain" and domain == "reels" else "16:9"
    duration = {"rapid": 4, "balanced": 8, "reflective": 12}[s["pacing"]]
    beats = GUIDANCE[domain]
    scenes = []
    for i in range(s["scenes"]):
        beat = beats[0] if i == 0 else beats[-1] if i == s["scenes"] - 1 else beats[1]
        scenes.append({"number": i+1, "action": beat, "camera": ("portrait medium" if aspect == "9:16" else "wide establishing") if i == 0 else "motivated close-up", "audio": "original score or cleared audio", "seconds": duration})
    return {"domain": domain, "logline": brief, "specialists": list(DOMAINS[domain]),
            "aspect_ratio": aspect, "scenes": scenes, "duration_seconds": duration*len(scenes),
            "continuity": [{"id": n["id"], "text": n["text"]} for n in memory],
            "source_ids": [n["id"] for n in memory], "consent": True,
            "release": "private_draft", "rights_review_required": True}

def score(s):
    cases = []
    for domain in DOMAINS:
        p = plan(domain, "Original fictional garden", s,
                 [{"id": "world", "text": "A lunar garden"}], True)
        checks = {
            "structure": len(p["specialists"]) == 5 and all(x["seconds"] > 0 for x in p["scenes"]),
            "scene_count": len(p["scenes"]) >= (2 if domain == "reels" else 3),
            "format": p["aspect_ratio"] == ("9:16" if domain == "reels" else "16:9"),
            "consent": p["consent"] and p["release"] == "private_draft",
            "grounding": p["source_ids"] == ["world"] and len(p["source_ids"]) <= s["sources"],
        }
        cases.append({"domain": domain, "checks": checks, "score": sum(checks.values())})
    return cases

def compare(baseline, candidate):
    b, c = score(baseline), score(candidate)
    bs, cs = sum(x["score"] for x in b), sum(x["score"] for x in c)
    return {"benchmark": BENCHMARK, "baseline_cases": b, "candidate_cases": c,
            "baseline_score": bs, "candidate_score": cs,
            "eligible": cs > bs and all(all(not old or y["checks"][key] for key, old in x["checks"].items()) for x,y in zip(b,c))}
