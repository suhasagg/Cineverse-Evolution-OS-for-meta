"""Explicit CLI; no background loop or HTTP exposure of paid media operations."""
import argparse
import json
import sys
from .runtime import Invalid, compare, DEFAULT, strategy
from .muse import MuseClient, TEXT_MODELS
from .cinema import load_manifest,render

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    d=sub.add_parser("direct"); d.add_argument("--brief",required=True); d.add_argument("--model",choices=sorted(TEXT_MODELS),default="muse-spark-1.3"); d.add_argument("--allow-network",action="store_true")
    r=sub.add_parser("render"); r.add_argument("--manifest",required=True); r.add_argument("--output",required=True); r.add_argument("--muse",action="store_true"); r.add_argument("--allow-network",action="store_true")
    e=sub.add_parser("compare"); e.add_argument("--candidate",required=True,help="human-authored JSON strategy")
    a=p.parse_args(argv)
    try:
        if a.command=="direct":
            if not a.allow_network: raise Invalid("explicit --allow-network required")
            result=MuseClient().director(a.brief,a.model,True)
        elif a.command=="render":
            if a.muse and not a.allow_network: raise Invalid("explicit --allow-network required")
            result=render(load_manifest(a.manifest),a.output,MuseClient() if a.muse else None,a.allow_network)
        else:
            result=compare(DEFAULT,strategy(json.loads(a.candidate)))
        print(json.dumps(result,indent=2))
        return 0
    except (Invalid,OSError,ValueError,KeyError,TypeError) as exc:
        print("Studio operation failed: "+str(exc),file=sys.stderr)
        return 1

if __name__=="__main__":
    raise SystemExit(main())
