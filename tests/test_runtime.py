import tempfile
import unittest
import threading
import urllib.request
import urllib.error
import json
from pathlib import Path
from cineverse.runtime import DEFAULT, DOMAINS, Invalid, plan, compare
from cineverse.store import Store, Conflict
from cineverse.__main__ import BoundedServer, handler

GOOD={"scenes":3,"pacing":"balanced","sources":3,"format":"domain"}

class CreativeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.s=Store(str(Path(self.tmp.name)/"test.db"))
    def call(self,action,data=None,role="creator",tenant="a"):
        return self.s.call(tenant,role,action,data or {})
    def test_domains(self):
        for d in DOMAINS:
            p=plan(d,"Original story",GOOD,[],True)
            self.assertEqual(len(p["scenes"]),3)
            self.assertEqual(p["release"],"private_draft")
        self.assertTrue(compare(DEFAULT,GOOD)["eligible"])
    def test_consent(self):
        with self.assertRaises(Invalid):
            self.call("plans",{"domain":"film","brief":"x","consent":False})
    def test_graph_isolation(self):
        a=self.call("memory",{"kind":"world","text":"lunar garden","consent":True})["id"]
        b=self.call("memory",{"kind":"character","text":"robot","consent":True})["id"]
        self.call("edges",{"src":a,"dst":b,"relation":"related"})
        payload={"domain":"film","brief":"lunar","consent":True}
        self.assertEqual(self.call("plans",payload)["source_ids"],[a,b])
        self.assertEqual(self.call("plans",payload,tenant="b")["source_ids"],[])
        with self.assertRaises(Invalid):
            self.call("edges",{"src":a,"dst":b,"relation":"related"},tenant="b")
    def test_review_and_rollback(self):
        candidate=self.call("strategies",{"strategy":GOOD})["id"]
        e=self.call("evaluate",{"candidate":candidate})
        self.assertEqual(self.call("status")["active"],"baseline")
        with self.assertRaises(PermissionError):
            self.call("approve",{"experiment":e["id"]})
        self.call("approve",{"experiment":e["id"]},role="reviewer")
        self.assertEqual(self.call("status")["active"],candidate)
        with self.assertRaises(Conflict):
            self.call("approve",{"experiment":e["id"]},role="reviewer")
        self.call("rollback",{"version":"baseline"},role="reviewer")
        self.assertEqual(self.call("status")["active"],"baseline")
    def test_no_gain(self):
        candidate=self.call("strategies",{"strategy":DEFAULT})["id"]
        e=self.call("evaluate",{"candidate":candidate})
        self.assertFalse(e["eligible"])
        with self.assertRaises(Conflict):
            self.call("approve",{"experiment":e["id"]},role="reviewer")
    def test_feedback_and_purge(self):
        p=self.call("plans",{"domain":"reels","brief":"original","consent":True})
        self.call("feedback",{"plan_id":p["id"],"rating":4,"note":"good"})
        self.call("tenant",role="reviewer")
        with self.assertRaises(Invalid):
            self.call("feedback",{"plan_id":p["id"],"rating":4,"note":"good"})
    def test_invalid_strategy(self):
        with self.assertRaises(Invalid):
            self.call("strategies",{"strategy":{**GOOD,"code":"no"}})
    def test_http(self):
        srv=BoundedServer(("127.0.0.1",0),handler(self.s,[("x"*32,"a","creator"),("y"*32,"a","reviewer")]))
        worker=threading.Thread(target=srv.serve_forever,daemon=True)
        worker.start()
        try:
            url="http://127.0.0.1:"+str(srv.server_port)
            with self.assertRaises(urllib.error.HTTPError) as e:
                urllib.request.urlopen(url+"/status",timeout=3)
            self.assertEqual(e.exception.code,401)
            req=urllib.request.Request(url+"/plans",data=json.dumps({"domain":"reels","brief":"original","consent":True}).encode(),headers={"Authorization":"Bearer "+"x"*32,"Content-Type":"application/json"})
            with urllib.request.urlopen(req,timeout=3) as res:
                self.assertEqual(json.load(res)["domain"],"reels")
        finally:
            srv.shutdown(); srv.server_close(); worker.join(3)
