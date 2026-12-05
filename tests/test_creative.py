import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from cineverse.creative import (canon,story,critique_story,evolve_story,selected_story,creative_graph,
    to_manifest,pixels,nonregression,feedback,RefinedImages,publish_private,vision_critique)
from cineverse.runtime import Invalid

FIXTURE=Path(__file__).resolve().parents[1]/"examples"/"evolving-story.json"

class CreativeTests(unittest.TestCase):
    def setUp(self):
        self.raw=json.loads(FIXTURE.read_text())
        self.c=canon(self.raw["canon"])
    def test_story_improvement(self):
        r=evolve_story(self.c,self.raw["draft"])
        self.assertGreater(r["versions"][-1]["evaluation"]["score"],r["versions"][0]["evaluation"]["score"])
        self.assertEqual(r["versions"][-1]["evaluation"]["score"],r["versions"][-1]["evaluation"]["maximum"])
        self.assertTrue(r["human_review_required"])
        self.assertFalse(r["published"])
        self.assertEqual(len(to_manifest(r)["shots"]),3)
        graph=creative_graph(r)
        self.assertTrue(any(e["relation"]=="revises" for e in graph["edges"]))
        ids={n["id"] for n in graph["nodes"]}
        self.assertTrue(all(e["src"] in ids and e["dst"] in ids for e in graph["edges"]))
    def test_budget_and_consent(self):
        with self.assertRaises(Invalid): evolve_story(self.c,self.raw["draft"],3)
        with self.assertRaises(Invalid): evolve_story(self.c,self.raw["draft"],client=object())
        self.raw["canon"]["rights_confirmed"]=False
        with self.assertRaises(Invalid): canon(self.raw["canon"])
    def test_unknown_canon(self):
        self.raw["draft"]["scenes"][0]["facts"]=["invented"]
        with self.assertRaises(Invalid): story(self.raw["draft"],self.c)
    def test_no_regression(self):
        self.assertFalse(nonregression({"a":True,"b":False,"c":False},{"a":False,"b":True,"c":True}))
        self.assertTrue(nonregression({"a":True,"b":False},{"a":True,"b":True}))
    def test_pixels(self):
        self.assertFalse(pixels(bytes(4096))["checks"]["exposure"])
        self.assertTrue(all(pixels(bytes([70,180])*2048)["checks"].values()))
    def test_media_selection(self):
        class Client:
            def __init__(self): self.calls=0
            def image(self,*args):
                self.calls+=1
                return b"old" if self.calls==1 else b"new"
        c=Client(); r=RefinedImages(c,True)
        bad=pixels(bytes(4096)); good=pixels(bytes([70,180])*2048)
        with patch("cineverse.creative.decode_pixels",side_effect=[bad,good]):
            self.assertEqual(r.image("original scene","16:9",True),b"new")
        self.assertEqual(c.calls,2)
        self.assertTrue(r.evidence[0]["accepted"])
    def test_media_rejects_regression(self):
        class Client:
            def image(self,*args): return b"frame"
        r=RefinedImages(Client(),True)
        a={"checks":{"exposure":True,"contrast":False,"clipping":True,"edge_signal":False}}
        b={"checks":{"exposure":False,"contrast":True,"clipping":True,"edge_signal":True}}
        with patch("cineverse.creative.decode_pixels",side_effect=[a,b]):
            r.image("original","16:9",True)
        self.assertFalse(r.evidence[0]["accepted"])
    def test_vision_payload(self):
        class Client:
            def _post(self,path,payload,limit):
                self.payload=payload
                return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"composition":4,"lighting":3,"prompt_alignment":4,"continuity":3,"note":"review"})}}]}
        c=Client()
        self.assertEqual(vision_critique(c,"original",b"png")["composition"],4)
        self.assertEqual(c.payload["messages"][1]["content"][1]["type"],"image_url")
        self.assertNotIn("tools",c.payload)
    def test_feedback_and_output(self):
        r=evolve_story(self.c,self.raw["draft"])
        data={"version":r["selected_draft"],"story":4,"visual":3,"continuity":4,"originality":5,"note":"Review"}
        self.assertTrue(feedback(data,r)["human_review"])
        with tempfile.TemporaryDirectory() as temp:
            dest=Path(temp)/"result"
            publish_private(dest,lambda stage:(stage/"x").write_text("ok"))
            self.assertEqual((dest/"x").read_text(),"ok")
            with self.assertRaises(Invalid): publish_private(dest,lambda stage:None)
