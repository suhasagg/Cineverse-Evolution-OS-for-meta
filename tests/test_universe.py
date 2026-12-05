import tempfile
import unittest
from pathlib import Path
from cineverse.universe import Registry,Invalid

CANON={"title":"Garden","world":"Lunar Garden","protagonist":"Mira","facts":["Amber coat"],"starting_event":"the vault opened","rights_confirmed":True}
SEED={"title":"River","goal":"repair river","obstacle":"broken bridge","outcome":"river flows","pace":"balanced"}

def vote(i,pace="reflective"):
    return {"voter":f"{i:032x}","consent":True,"story":5,"visual":4,"continuity":5,"originality":4,"preferred_pace":pace}

class UniverseTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.r=Registry(Path(self.tmp.name)/"registry.db")
        self.u=self.r.create(CANON)["universe"]
    def test_canon_consent(self):
        with self.assertRaises(Invalid): self.r.create({**CANON,"rights_confirmed":False})
    def test_rating_consent_and_deduplication(self):
        f=self.r.film(self.u,"Film","balanced")["film"]
        with self.assertRaises(Invalid): self.r.rate(f,{**vote(1),"consent":False})
        for i in range(3): self.r.rate(f,vote(i))
        self.r.rate(f,{**vote(1),"story":2})
        report=self.r.insights(self.u)
        self.assertEqual(report["films"][0]["n"],3)
        self.assertEqual(report["films"][0]["means"]["story"],4)
        self.assertIsNone(report["recommended_pace"])
    def test_cross_film_preferences(self):
        for n in range(2):
            f=self.r.film(self.u,f"Film {n}","balanced")["film"]
            for i in range(3): self.r.rate(f,vote(i))
        report=self.r.insights(self.u)
        self.assertEqual(report["recommended_pace"],"reflective")
        d=self.r.draft(self.u,SEED,True)
        self.assertEqual(d["body"]["pace"],"reflective")
        self.assertEqual(d["body"]["scenes"][0]["seconds"],8)
        self.assertEqual(self.r.draft(self.u,SEED)["body"]["pace"],"balanced")
        self.assertEqual(self.r.withdraw(self.u,vote(1)["voter"])["withdrawn"],2)
        self.assertIsNone(self.r.insights(self.u)["recommended_pace"])
    def test_equal_film_weighting(self):
        f=self.r.film(self.u,"Popular","balanced")["film"]
        g=self.r.film(self.u,"Small","balanced")["film"]
        for i in range(20): self.r.rate(f,vote(i,"rapid"))
        for i in range(3): self.r.rate(g,vote(i,"reflective"))
        report=self.r.insights(self.u)
        self.assertEqual(report["preference_shares"]["rapid"],0.5)
        self.assertIsNone(report["recommended_pace"])
    def test_sequel_review_and_manifest(self):
        a=self.r.draft(self.u,SEED)
        b=self.r.draft(self.u,{**SEED,"title":"Alternative"})
        self.assertEqual(self.r.timeline(self.u)["episodes"],[])
        with self.assertRaises(Invalid): self.r.manifest(self.u,a["episode"],"16:9")
        with self.assertRaises(Invalid): self.r.review(self.u,a["episode"],"approved","bad")
        self.r.review(self.u,a["episode"],"approved",a["hash"])
        with self.assertRaises(Invalid): self.r.review(self.u,b["episode"],"approved",b["hash"])
        d=self.r.draft(self.u,{**SEED,"title":"Part II","outcome":"garden blooms"})
        self.assertEqual(d["body"]["previous_event"],"river flows")
        self.r.review(self.u,d["episode"],"approved",d["hash"])
        episodes=self.r.timeline(self.u)["episodes"]
        self.assertEqual(len(episodes),2)
        self.assertEqual(episodes[1]["parent"],a["episode"])
        manifest=self.r.manifest(self.u,d["episode"],"9:16")
        self.assertTrue(manifest["rights_confirmed"])
        self.assertEqual(len(manifest["shots"]),3)
    def test_isolation_and_persistence(self):
        other=self.r.create({**CANON,"title":"Other"})["universe"]
        f=self.r.film(self.u,"Film","balanced")["film"]
        for i in range(3): self.r.rate(f,vote(i))
        self.assertEqual(self.r.insights(other)["eligible_films"],0)
        a=self.r.draft(self.u,SEED)
        with self.assertRaises(Invalid): self.r.review(other,a["episode"],"approved",a["hash"])
        r2=Registry(self.r.path)
        self.assertEqual(r2.insights(self.u)["eligible_films"],1)
        self.assertEqual(r2.withdraw(other,vote(1)["voter"])["withdrawn"],0)
    def test_reject_is_final(self):
        a=self.r.draft(self.u,SEED)
        self.r.review(self.u,a["episode"],"rejected",a["hash"])
        with self.assertRaises(Invalid): self.r.review(self.u,a["episode"],"approved",a["hash"])
