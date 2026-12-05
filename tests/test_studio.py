import base64
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from cineverse.muse import MuseClient
from cineverse.cinema import render,validate_manifest
from cineverse.runtime import Invalid

class Response:
    def __init__(self,value): self.data=json.dumps(value).encode()
    def __enter__(self): return self
    def __exit__(self,*args): pass
    def read(self,n): return self.data[:n]

class Opener:
    def __init__(self,value): self.value=value; self.requests=[]
    def open(self,request,timeout):
        self.requests.append(request)
        return Response(self.value)

def manifest():
    return {"title":"Original story","aspect_ratio":"16:9","rights_confirmed":True,
            "shots":[{"prompt":"Original moon","seconds":2},{"prompt":"Original sunset","seconds":2}]}

class StudioTests(unittest.TestCase):
    def test_native_chat(self):
        op=Opener({"choices":[{"finish_reason":"stop","message":{"content":"A lunar garden"}}]})
        c=MuseClient("test-key",op)
        with self.assertRaises(Invalid): c.director("test")
        self.assertFalse(op.requests)
        result=c.director("test",network_consent=True)
        req=op.requests[0]
        self.assertEqual(req.full_url,"https://api.meta.ai/v1/chat/completions")
        self.assertEqual(json.loads(req.data)["model"],"muse-spark-1.3")
        self.assertTrue(result["human_review_required"])
    def test_image_request(self):
        raw=b"\x89PNG\r\n\x1a\n"+b"\x00\x00\x00\x0dIHDR"+(20).to_bytes(4,"big")*2
        op=Opener({"data":[{"b64_json":base64.b64encode(raw).decode()}]})
        c=MuseClient("test-key",op)
        self.assertEqual(c.image("original","9:16",True),raw)
        req=op.requests[0]
        self.assertEqual(req.full_url,"https://api.meta.ai/v1/images/generations")
        self.assertFalse(json.loads(req.data)["tool_enablement"]["enable_shell"])
    def test_image_rejects_url(self):
        c=MuseClient("test-key",Opener({"data":[{"url":"https://example.com"}]}))
        with self.assertRaises(Invalid): c.image("original","16:9",True)
    def test_manifest(self):
        m=manifest(); self.assertEqual(validate_manifest(m),m)
        m["rights_confirmed"]=False
        with self.assertRaises(Invalid): validate_manifest(m)
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
    def test_actual_mp4(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/"movie"
            report=render(manifest(),dest)
            self.assertEqual(report["duration_seconds"],4)
            self.assertTrue((dest/"film.mp4").stat().st_size>0)
            self.assertTrue((dest/"manifest.json").is_file())
            with self.assertRaises(Invalid): render(manifest(),dest)
