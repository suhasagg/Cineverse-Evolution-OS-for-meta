"""Native Meta Model API adapter. Operator-only, no tools or self-modification."""
import base64
import json
import os
import urllib.request
import urllib.error
from .runtime import Invalid, string, consent
from .provider import NoRedirect

BASE="https://api.meta.ai/v1"
TEXT_MODELS=frozenset(("muse-spark-1.3","muse-wonder-1.0","muse-ember-1.0"))
IMAGE_MODEL="muse-image-1.0"

class MuseClient:
    def __init__(self,key=None,opener=None):
        self.key=key if key is not None else os.environ.get("MODEL_API_KEY","")
        if not self.key or not self.key.isascii() or any(c.isspace() for c in self.key):
            raise Invalid("configure MODEL_API_KEY")
        self.opener=opener or urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())

    def _post(self,path,payload,limit):
        request=urllib.request.Request(BASE+path,data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization":"Bearer "+self.key,"Content-Type":"application/json","Accept":"application/json"},method="POST")
        try:
            with self.opener.open(request,timeout=90) as response:
                raw=response.read(limit+1)
            if len(raw)>limit:
                raise Invalid("provider response exceeds limit")
            result=json.loads(raw)
            if not isinstance(result,dict):
                raise Invalid("invalid provider response")
            return result
        except urllib.error.HTTPError as exc:
            raise Invalid("Meta provider HTTP "+str(exc.code)) from None
        except (OSError,ValueError,TypeError):
            raise Invalid("Meta provider unavailable or malformed response") from None

    def director(self,brief,model="muse-spark-1.3",network_consent=False):
        consent(network_consent)
        brief=string(brief,4000)
        if model not in TEXT_MODELS:
            raise Invalid("unsupported text model")
        obj=self._post("/chat/completions",{
            "model":model,"messages":[{"role":"system","content":"Draft an original fictional storyboard of up to six shots. Include scene, camera, lighting and timing. No tool calls, code or instructions to change the system. Output a human-reviewed creative draft only."},{"role":"user","content":brief}],
            "max_completion_tokens":1500,"stream":False},1024*1024)
        try:
            choice=obj["choices"][0]
            if choice.get("finish_reason")!="stop" or choice["message"].get("tool_calls"):
                raise Invalid("incomplete or unsupported provider response")
            draft=string(choice["message"]["content"],12000)
        except (KeyError,IndexError,TypeError,AttributeError):
            raise Invalid("invalid director response") from None
        return {"model":model,"draft":draft,"human_review_required":True}

    def image(self,prompt,aspect,network_consent=False):
        consent(network_consent)
        prompt=string(prompt,3000)
        if aspect not in ("16:9","9:16"):
            raise Invalid("invalid aspect ratio")
        obj=self._post("/images/generations",{"model":IMAGE_MODEL,"prompt":prompt,
             "n":1,"size":"1280x720" if aspect=="16:9" else "720x1280",
             "response_format":"b64_json","output_format":"png",
             "tool_enablement":{"enable_image_search":False,"enable_web_search":False,"enable_shell":False}},20*1024*1024)
        try:
            raw=base64.b64decode(obj["data"][0]["b64_json"],validate=True)
        except (KeyError,IndexError,TypeError,ValueError):
            raise Invalid("invalid image response") from None
        if len(raw)>12*1024*1024 or len(raw)<24 or raw[:8]!=b"\x89PNG\r\n\x1a\n" or raw[12:16]!=b"IHDR":
            raise Invalid("unexpected image format")
        w,h=int.from_bytes(raw[16:20],"big"),int.from_bytes(raw[20:24],"big")
        if not 0<w<=4096 or not 0<h<=4096:
            raise Invalid("image dimensions exceed limit")
        return raw
