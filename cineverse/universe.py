"""Local, consent-based creative analytics and private sequel drafting.

Only fictional content and descriptive audience evidence change. The fixed
model, runtime, rubric and release policies never change through this module.
"""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import uuid

PACES=("balanced","reflective","rapid")
METRICS=("story","visual","continuity","originality")
MIN_VOTES=3
MIN_FILMS=2
MAX_FILMS=1000
MAX_VOTES=1000
MAX_EPISODES=100
SCHEMA="""
CREATE TABLE IF NOT EXISTS universe(
 id TEXT PRIMARY KEY, body TEXT NOT NULL, hash TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS film(
 id TEXT PRIMARY KEY, universe_id TEXT NOT NULL REFERENCES universe(id),
 title TEXT NOT NULL, pace TEXT NOT NULL CHECK(pace IN ('balanced','reflective','rapid')),
 UNIQUE(universe_id,title));
CREATE TABLE IF NOT EXISTS rating(
 film_id TEXT NOT NULL REFERENCES film(id) ON DELETE CASCADE,
 voter TEXT NOT NULL, story INTEGER NOT NULL CHECK(story BETWEEN 1 AND 5),
 visual INTEGER NOT NULL CHECK(visual BETWEEN 1 AND 5),
 continuity INTEGER NOT NULL CHECK(continuity BETWEEN 1 AND 5),
 originality INTEGER NOT NULL CHECK(originality BETWEEN 1 AND 5),
 preference TEXT NOT NULL CHECK(preference IN ('balanced','reflective','rapid')),
 PRIMARY KEY(film_id,voter));
CREATE TABLE IF NOT EXISTS episode(
 id TEXT PRIMARY KEY, universe_id TEXT NOT NULL REFERENCES universe(id),
 parent TEXT REFERENCES episode(id), ordinal INTEGER NOT NULL,
 body TEXT NOT NULL, hash TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('draft','approved','rejected')));
CREATE UNIQUE INDEX IF NOT EXISTS approved_ordinal ON episode(universe_id,ordinal) WHERE status='approved';
CREATE INDEX IF NOT EXISTS film_universe ON film(universe_id);
CREATE INDEX IF NOT EXISTS episode_universe ON episode(universe_id,ordinal);
"""

class Invalid(ValueError):
    pass

def exact(obj,keys):
    if not isinstance(obj,dict) or set(obj)!=set(keys):
        raise Invalid("unexpected fields")
    return obj

def text(v,limit=180):
    if not isinstance(v,str) or not v.strip() or len(v)>limit:
        raise Invalid("invalid text")
    return v.strip()

def choice(v,options):
    if v not in options: raise Invalid("invalid choice")
    return v

def integer(v,lo,hi):
    if type(v) is not int or not lo<=v<=hi: raise Invalid("invalid integer")
    return v

def consent(v):
    if v is not True: raise Invalid("explicit consent required")

def canonical(v):
    return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)

def digest(v):
    return hashlib.sha256(canonical(v).encode()).hexdigest()

def uid():
    return uuid.uuid4().hex

def identifier(v):
    if not isinstance(v,str) or not re.fullmatch(r"[a-f0-9]{32}",v):
        raise Invalid("invalid opaque identifier")
    return v

def load(path):
    with open(path,"rb") as f: raw=f.read(32769)
    if len(raw)>32768: raise Invalid("input too large")
    return json.loads(raw)

def canon(raw):
    exact(raw,("title","world","protagonist","facts","starting_event","rights_confirmed"))
    consent(raw["rights_confirmed"])
    if not isinstance(raw["facts"],list) or not 1<=len(raw["facts"])<=8:
        raise Invalid("one to eight canon facts required")
    facts=[text(f,160) for f in raw["facts"]]
    if len(set(facts))!=len(facts): raise Invalid("duplicate canon fact")
    return {**{k:text(raw[k]) for k in ("title","world","protagonist","starting_event")},
            "facts":facts,"rights_confirmed":True}

def seed(raw):
    exact(raw,("title","goal","obstacle","outcome","pace"))
    return {**{k:text(raw[k]) for k in ("title","goal","obstacle","outcome")},
            "pace":choice(raw["pace"],PACES)}

class Registry:
    """One trusted local operator per private SQLite workspace."""
    def __init__(self,path):
        self.path=Path(path).expanduser().resolve()
        if not self.path.parent.is_dir(): raise Invalid("database parent must exist")
        if not self.path.exists():
            try:
                fd=os.open(self.path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
                os.close(fd)
            except FileExistsError: pass
        with self.tx() as db: db.executescript(SCHEMA)

    @contextmanager
    def tx(self):
        db=sqlite3.connect(self.path,timeout=5,isolation_level=None)
        db.row_factory=sqlite3.Row
        try:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException:
            db.rollback(); raise
        finally:
            db.close()

    def _universe(self,db,universe):
        row=db.execute("SELECT body,hash FROM universe WHERE id=?",(identifier(universe),)).fetchone()
        if row is None: raise Invalid("unknown universe")
        body=json.loads(row["body"])
        if digest(body)!=row["hash"]: raise Invalid("canon integrity failure")
        return body

    def create(self,raw):
        body=canon(raw); i=uid()
        with self.tx() as db: db.execute("INSERT INTO universe VALUES(?,?,?)",(i,canonical(body),digest(body)))
        return {"universe":i,"canon_sha256":digest(body)}

    def film(self,universe,title,pace):
        title=text(title); pace=choice(pace,PACES); i=uid()
        with self.tx() as db:
            self._universe(db,universe)
            if db.execute("SELECT count(*) FROM film WHERE universe_id=?",(universe,)).fetchone()[0]>=MAX_FILMS:
                raise Invalid("film quota")
            db.execute("INSERT INTO film VALUES(?,?,?,?)",(i,universe,title,pace))
        return {"film":i,"universe":universe}

    def rate(self,film,raw):
        identifier(film)
        exact(raw,("voter","consent","story","visual","continuity","originality","preferred_pace"))
        consent(raw["consent"])
        voter=identifier(raw["voter"])
        values=[integer(raw[k],1,5) for k in METRICS]
        pref=choice(raw["preferred_pace"],PACES)
        with self.tx() as db:
            if not db.execute("SELECT 1 FROM film WHERE id=?",(film,)).fetchone():
                raise Invalid("unknown film")
            old=db.execute("SELECT 1 FROM rating WHERE film_id=? AND voter=?",(film,voter)).fetchone()
            if not old and db.execute("SELECT count(*) FROM rating WHERE film_id=?",(film,)).fetchone()[0]>=MAX_VOTES:
                raise Invalid("rating quota")
            db.execute("INSERT INTO rating VALUES(?,?,?,?,?,?,?) ON CONFLICT(film_id,voter) DO UPDATE SET story=excluded.story,visual=excluded.visual,continuity=excluded.continuity,originality=excluded.originality,preference=excluded.preference",(film,voter,*values,pref))
        return {"recorded":True,"film":film}

    def withdraw(self,universe,voter):
        identifier(voter)
        with self.tx() as db:
            self._universe(db,universe)
            cur=db.execute("DELETE FROM rating WHERE voter=? AND film_id IN (SELECT id FROM film WHERE universe_id=?)",(voter,universe))
            return {"withdrawn":cur.rowcount}

    def _insights(self,db,universe):
        self._universe(db,universe)
        # Single grouped query, exact integer counts, equal weight per film.
        rows=db.execute("""SELECT f.id,f.title,f.pace,count(r.voter) AS n,
             avg(r.story) AS story,avg(r.visual) AS visual,
             avg(r.continuity) AS continuity,avg(r.originality) AS originality,
             sum(CASE WHEN r.preference='balanced' THEN 1 ELSE 0 END) AS balanced,
             sum(CASE WHEN r.preference='reflective' THEN 1 ELSE 0 END) AS reflective,
             sum(CASE WHEN r.preference='rapid' THEN 1 ELSE 0 END) AS rapid
             FROM film f LEFT JOIN rating r ON r.film_id=f.id
             WHERE f.universe_id=? GROUP BY f.id,f.title,f.pace ORDER BY f.id""",(universe,)).fetchall()
        eligible=[r for r in rows if r["n"]>=MIN_VOTES]
        shares={p:sum(r[p]/r["n"] for r in eligible)/len(eligible) if eligible else 0.0 for p in PACES}
        ranked=sorted(PACES,key=lambda p:(-shares[p],p))
        recommendation=ranked[0] if len(eligible)>=MIN_FILMS and shares[ranked[0]]-shares[ranked[1]]>=0.10 else None
        films=[{"film":r["id"],"title":r["title"],"pace":r["pace"],"n":r["n"],"means":{k:round(r[k],3) for k in METRICS}} for r in eligible]
        return {"method":"equal-film explicit preference v1","eligible_films":len(eligible),
            "suppressed_films":len(rows)-len(eligible),"minimum_votes_per_film":MIN_VOTES,
            "minimum_films":MIN_FILMS,"preference_shares":{p:round(shares[p],4) for p in PACES} if len(eligible)>=MIN_FILMS else {},
            "recommended_pace":recommendation,"films":films,
            "descriptive_only":True,"causal_improvement_demonstrated":False}

    def insights(self,universe):
        with self.tx() as db: return self._insights(db,universe)

    def _head(self,db,universe):
        return db.execute("SELECT * FROM episode WHERE universe_id=? AND status='approved' ORDER BY ordinal DESC LIMIT 1",(universe,)).fetchone()

    def _body(self,row):
        body=json.loads(row["body"])
        if digest(body)!=row["hash"]: raise Invalid("episode integrity failure")
        return body

    def draft(self,universe,raw,use_audience=False):
        if type(use_audience) is not bool: raise Invalid("invalid preference flag")
        request=seed(raw)
        with self.tx() as db:
            c=self._universe(db,universe)
            if db.execute("SELECT count(*) FROM episode WHERE universe_id=?",(universe,)).fetchone()[0]>=MAX_EPISODES:
                raise Invalid("episode quota")
            head=self._head(db,universe)
            previous=self._body(head)["outcome"] if head else c["starting_event"]
            ordinal=head["ordinal"]+1 if head else 1
            evidence=self._insights(db,universe) if use_audience else None
            pace=(evidence["recommended_pace"] if evidence else None) or request["pace"]
            seconds={"rapid":3,"balanced":5,"reflective":8}[pace]
            facts="; ".join(c["facts"])
            # Fixed story renderer; every event anchor comes from the creator or approved history.
            scenes=[
                {"beat":"setup","text":f"Following {previous}, {c['protagonist']} returns to {c['world']} with a goal: {request['goal']}. Canon: {facts}.","seconds":seconds},
                {"beat":"conflict","text":f"In {c['world']}, {c['protagonist']} confronts {request['obstacle']} while pursuing {request['goal']}. Canon: {facts}.","seconds":seconds},
                {"beat":"resolution","text":f"{c['protagonist']} reaches the outcome: {request['outcome']}. The story remains in {c['world']}. Canon: {facts}.","seconds":seconds}
            ]
            body={"title":request["title"],"ordinal":ordinal,"canon_sha256":digest(c),
                  "previous_event":previous,"goal":request["goal"],"obstacle":request["obstacle"],
                  "outcome":request["outcome"],"pace":pace,"scenes":scenes,
                  "audience_pace_used":bool(evidence and evidence["recommended_pace"]),
                  "evidence_sha256":digest(evidence) if evidence else None,
                  "evidence":evidence,"human_review_required":True,"published":False}
            i=uid()
            db.execute("INSERT INTO episode VALUES(?,?,?,?,?,?,?)",(i,universe,head["id"] if head else None,ordinal,canonical(body),digest(body),"draft"))
            return {"episode":i,"status":"draft","hash":digest(body),"body":body}

    def review(self,universe,episode,decision,expected_hash):
        identifier(episode); choice(decision,("approved","rejected"))
        with self.tx() as db:
            c=self._universe(db,universe)
            row=db.execute("SELECT * FROM episode WHERE universe_id=? AND id=?",(universe,episode)).fetchone()
            if not row or row["status"]!="draft" or row["hash"]!=expected_hash: raise Invalid("stale or unknown draft")
            body=self._body(row)
            if body["canon_sha256"]!=digest(c): raise Invalid("canon mismatch")
            if decision=="approved":
                head=self._head(db,universe)
                if row["parent"]!=(head["id"] if head else None): raise Invalid("stale parent; regenerate draft")
            db.execute("UPDATE episode SET status=? WHERE id=? AND status='draft'",(decision,episode))
            return {"episode":episode,"status":decision,"published":False}

    def timeline(self,universe):
        with self.tx() as db:
            c=self._universe(db,universe)
            rows=db.execute("SELECT * FROM episode WHERE universe_id=? AND status='approved' ORDER BY ordinal",(universe,)).fetchall()
            return {"universe":universe,"canon":c,"episodes":[{"id":r["id"],"parent":r["parent"],"body":self._body(r)} for r in rows]}

    def manifest(self,universe,episode,aspect):
        identifier(episode); choice(aspect,("16:9","9:16"))
        with self.tx() as db:
            c=self._universe(db,universe)
            row=db.execute("SELECT * FROM episode WHERE universe_id=? AND id=? AND status='approved'",(universe,episode)).fetchone()
            if not row: raise Invalid("approved episode required")
            body=self._body(row)
            return {"title":body["title"][:120],"aspect_ratio":aspect,"rights_confirmed":True,
                    "shots":[{"prompt":("Original fictional scene. "+s["text"])[:3000],"seconds":s["seconds"]} for s in body["scenes"]]}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",required=True)
    sub=p.add_subparsers(dest="command",required=True)
    a=sub.add_parser("create"); a.add_argument("--input",required=True)
    a=sub.add_parser("film"); a.add_argument("--universe",required=True); a.add_argument("--title",required=True); a.add_argument("--pace",choices=PACES,required=True)
    a=sub.add_parser("rate"); a.add_argument("--film",required=True); a.add_argument("--input",required=True)
    a=sub.add_parser("withdraw"); a.add_argument("--universe",required=True); a.add_argument("--voter",required=True)
    for name in ("insights","timeline"):
        a=sub.add_parser(name); a.add_argument("--universe",required=True)
    a=sub.add_parser("draft"); a.add_argument("--universe",required=True); a.add_argument("--input",required=True); a.add_argument("--use-audience-preferences",action="store_true")
    a=sub.add_parser("review"); a.add_argument("--universe",required=True); a.add_argument("--episode",required=True); a.add_argument("--hash",required=True); a.add_argument("--decision",choices=("approved","rejected"),required=True)
    a=sub.add_parser("manifest"); a.add_argument("--universe",required=True); a.add_argument("--episode",required=True); a.add_argument("--aspect",choices=("16:9","9:16"),default="16:9")
    args=p.parse_args(argv)
    try:
        r=Registry(args.db)
        cmd=args.command
        if cmd=="create": result=r.create(load(args.input))
        elif cmd=="film": result=r.film(args.universe,args.title,args.pace)
        elif cmd=="rate": result=r.rate(args.film,load(args.input))
        elif cmd=="withdraw": result=r.withdraw(args.universe,args.voter)
        elif cmd=="insights": result=r.insights(args.universe)
        elif cmd=="timeline": result=r.timeline(args.universe)
        elif cmd=="draft": result=r.draft(args.universe,load(args.input),args.use_audience_preferences)
        elif cmd=="review": result=r.review(args.universe,args.episode,args.decision,args.hash)
        else: result=r.manifest(args.universe,args.episode,args.aspect)
        print(json.dumps(result,indent=2,ensure_ascii=False))
        return 0
    except (Invalid,ValueError,TypeError,KeyError,OSError,sqlite3.Error) as exc:
        print("Universe operation failed: "+str(exc),file=sys.stderr)
        return 1

if __name__=="__main__":
    raise SystemExit(main())
