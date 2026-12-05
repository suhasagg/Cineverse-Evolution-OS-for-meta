"""Tenant-scoped SQLite persistence and atomic review."""
import json
import sqlite3
import uuid
from contextlib import contextmanager
from .runtime import DEFAULT, Invalid, canonical, digest, strategy, string, consent, integer, tokens, plan, compare

SCHEMA = """
CREATE TABLE IF NOT EXISTS memory(t TEXT,id TEXT,kind TEXT,text TEXT,PRIMARY KEY(t,id));
CREATE TABLE IF NOT EXISTS edges(t TEXT,src TEXT,dst TEXT,rel TEXT,PRIMARY KEY(t,src,dst,rel),
 FOREIGN KEY(t,src) REFERENCES memory(t,id) ON DELETE CASCADE,
 FOREIGN KEY(t,dst) REFERENCES memory(t,id) ON DELETE CASCADE);
CREATE TABLE IF NOT EXISTS strategies(t TEXT,id TEXT,body TEXT,hash TEXT,PRIMARY KEY(t,id));
CREATE TABLE IF NOT EXISTS active(t TEXT PRIMARY KEY,version TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS approved(t TEXT,version TEXT,PRIMARY KEY(t,version));
CREATE TABLE IF NOT EXISTS experiments(t TEXT,id TEXT,baseline TEXT,candidate TEXT,report TEXT,PRIMARY KEY(t,id));
CREATE TABLE IF NOT EXISTS plans(t TEXT,id TEXT,body TEXT,PRIMARY KEY(t,id));
CREATE TABLE IF NOT EXISTS feedback(t TEXT,id TEXT,plan_id TEXT,rating INTEGER,note TEXT,PRIMARY KEY(t,id),
 FOREIGN KEY(t,plan_id) REFERENCES plans(t,id) ON DELETE CASCADE);
CREATE TABLE IF NOT EXISTS audit(t TEXT,role TEXT,event TEXT,target TEXT,at TEXT DEFAULT CURRENT_TIMESTAMP);
"""

class Conflict(Invalid):
    pass

def uid():
    return uuid.uuid4().hex

class Store:
    def __init__(self, path):
        self.path = path
        with self.tx() as db:
            db.executescript(SCHEMA)

    @contextmanager
    def tx(self):
        db = sqlite3.connect(self.path, timeout=5, isolation_level=None)
        db.row_factory = sqlite3.Row
        try:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def initialize(self, db, t):
        db.execute("INSERT OR IGNORE INTO strategies VALUES(?,?,?,?)", (t,"baseline",canonical(DEFAULT),digest(DEFAULT)))
        db.execute("INSERT OR IGNORE INTO active VALUES(?,?)",(t,"baseline"))
        db.execute("INSERT OR IGNORE INTO approved VALUES(?,?)",(t,"baseline"))

    def audit(self, db, t, role, event, target):
        db.execute("INSERT INTO audit(t,role,event,target) VALUES(?,?,?,?)",(t,role,event,target))

    def version(self,db,t):
        return db.execute("SELECT version FROM active WHERE t=?",(t,)).fetchone()[0]

    def get_strategy(self,db,t,v):
        row=db.execute("SELECT body,hash FROM strategies WHERE t=? AND id=?",(t,v)).fetchone()
        if not row:
            raise Invalid("unknown strategy")
        body=json.loads(row["body"])
        if digest(body)!=row["hash"]:
            raise Conflict("strategy integrity failure")
        return body

    def retrieve(self, db,t,query,limit):
        rows=[dict(r) for r in db.execute("SELECT id,kind,text FROM memory WHERE t=? ORDER BY id LIMIT 1000",(t,))]
        by_id={r["id"]:r for r in rows}
        q=tokens(query)
        ranked=sorted(((len(q & tokens(r["text"])),r["id"]) for r in rows),key=lambda x:(-x[0],x[1]))
        found=[i for n,i in ranked if n][:limit]
        frontier=list(found)
        for _ in range(2):
            new=[]
            for i in frontier:
                for edge in db.execute("SELECT src,dst FROM edges WHERE t=? AND (src=? OR dst=?) ORDER BY src,dst LIMIT 32",(t,i,i)):
                    neighbor=edge["dst"] if edge["src"]==i else edge["src"]
                    if neighbor in by_id and neighbor not in found and len(found)<limit:
                        found.append(neighbor); new.append(neighbor)
            frontier=new
        return [by_id[i] for i in found]

    def call(self,t,role,action,data):
        if role not in ("creator","reviewer"):
            raise Invalid("unknown role")
        if not isinstance(data,dict):
            raise Invalid("JSON object required")
        restricted={"approve","rollback","tenant"}
        if action in restricted and role!="reviewer" or action not in restricted|{"status"} and role!="creator":
            raise PermissionError("role denied")
        with self.tx() as db:
            if action=="tenant":
                for table in ("feedback","plans","edges","memory","experiments","approved","active","strategies","audit"):
                    db.execute("DELETE FROM "+table+" WHERE t=?",(t,))
                return {"deleted":True}
            self.initialize(db,t)
            v=self.version(db,t)
            if action=="status":
                return {"active":v,"memory_count":db.execute("SELECT count(*) FROM memory WHERE t=?",(t,)).fetchone()[0]}
            if action=="memory":
                consent(data.get("consent"))
                kind=string(data.get("kind"),32)
                if kind not in ("fact","world","character","preference"):
                    raise Invalid("unknown memory kind")
                if db.execute("SELECT count(*) FROM memory WHERE t=?",(t,)).fetchone()[0]>=1000:
                    raise Conflict("memory quota")
                i=uid()
                db.execute("INSERT INTO memory VALUES(?,?,?,?)",(t,i,kind,string(data.get("text"))))
                result={"id":i}
            elif action=="edges":
                src,dst=string(data.get("src"),64),string(data.get("dst"),64)
                rel=string(data.get("relation"),32)
                if rel not in ("related","appears_in","prefers","constrains") or src==dst:
                    raise Invalid("invalid relationship")
                if db.execute("SELECT count(*) FROM edges WHERE t=?",(t,)).fetchone()[0]>=4000:
                    raise Conflict("edge quota")
                if db.execute("SELECT count(*) FROM memory WHERE t=? AND id IN (?,?)",(t,src,dst)).fetchone()[0]!=2:
                    raise Invalid("unknown endpoint")
                db.execute("INSERT OR IGNORE INTO edges VALUES(?,?,?,?)",(t,src,dst,rel))
                result={"id":src,"dst":dst}
            elif action=="plans":
                consent(data.get("consent"))
                brief=string(data.get("brief"))
                s=self.get_strategy(db,t,v)
                p=plan(string(data.get("domain"),32),brief,s,self.retrieve(db,t,brief,s["sources"]),True)
                i=uid(); p.update({"id":i,"version":v})
                db.execute("INSERT INTO plans VALUES(?,?,?)",(t,i,canonical(p)))
                result=p
            elif action=="feedback":
                i=uid(); pid=string(data.get("plan_id"),64)
                if not db.execute("SELECT 1 FROM plans WHERE t=? AND id=?",(t,pid)).fetchone():
                    raise Invalid("unknown plan")
                db.execute("INSERT INTO feedback VALUES(?,?,?,?,?)",(t,i,pid,integer(data.get("rating"),1,5),string(data.get("note"),1000)))
                result={"id":i}
            elif action=="strategies":
                s=strategy(data.get("strategy")); i=uid()
                db.execute("INSERT INTO strategies VALUES(?,?,?,?)",(t,i,canonical(s),digest(s)))
                result={"id":i,"hash":digest(s)}
            elif action=="evaluate":
                candidate=string(data.get("candidate"),64)
                report=compare(self.get_strategy(db,t,v),self.get_strategy(db,t,candidate))
                i=uid(); db.execute("INSERT INTO experiments VALUES(?,?,?,?,?)",(t,i,v,candidate,canonical(report)))
                result={"id":i,"baseline":v,"candidate":candidate,**report}
            elif action=="approve":
                i=string(data.get("experiment"),64)
                e=db.execute("SELECT * FROM experiments WHERE t=? AND id=?",(t,i)).fetchone()
                if not e or e["baseline"]!=v or not json.loads(e["report"])["eligible"]:
                    raise Conflict("ineligible or stale evaluation")
                candidate=e["candidate"]
                if not compare(self.get_strategy(db,t,v),self.get_strategy(db,t,candidate))["eligible"]:
                    raise Conflict("evaluation no longer eligible")
                db.execute("INSERT OR IGNORE INTO approved VALUES(?,?)",(t,candidate))
                db.execute("UPDATE active SET version=? WHERE t=?",(candidate,t))
                result={"id":candidate,"experiment":i}
            elif action=="rollback":
                target=string(data.get("version"),64)
                if not db.execute("SELECT 1 FROM approved WHERE t=? AND version=?",(t,target)).fetchone():
                    raise Conflict("version not approved")
                self.get_strategy(db,t,target)
                db.execute("UPDATE active SET version=? WHERE t=?",(target,t))
                result={"id":target}
            else:
                raise Invalid("unknown action")
            self.audit(db,t,role,action,result["id"])
            return result
