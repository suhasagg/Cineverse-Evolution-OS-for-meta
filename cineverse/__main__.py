"""Bounded HTTP reference service. Place behind a TLS reverse proxy."""
import hmac
import json
import os
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .runtime import Invalid
from .store import Store, Conflict
from .provider import critique

POST = {"memory","edges","plans","feedback","strategies","evaluate","approve","rollback","critique"}

def identities():
    a=os.environ.get("CINEVERSE_CREATOR_TOKEN","")
    b=os.environ.get("CINEVERSE_REVIEWER_TOKEN","")
    if min(len(a),len(b))<32 or a==b or not a.isascii() or not b.isascii():
        raise RuntimeError("configure distinct ASCII tokens of at least 32 characters")
    return [(a,"local","creator"),(b,"local","reviewer")]

def handler(store, credentials):
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(20)
        def log_message(self,fmt,*args):
            pass
        def reply(self,status,data):
            payload=json.dumps(data,ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type","application/json")
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Length",str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        def route(self,method):
            if method=="GET" and self.path=="/health":
                return self.reply(200,{"status":"alive"})
            raw=self.headers.get("Authorization","")
            identity=next(((t,r) for k,t,r in credentials if hmac.compare_digest(raw.encode(),("Bearer "+k).encode())),None)
            if not identity:
                return self.reply(401,{"error":"unauthorized"})
            action=self.path.removeprefix("/")
            if not (method=="GET" and action=="status" or method=="POST" and action in POST or method=="DELETE" and action=="tenant"):
                return self.reply(404,{"error":"unknown route"})
            try:
                data={}
                if method=="POST":
                    if self.headers.get("Transfer-Encoding") or len(self.headers.get_all("Content-Length",[]))!=1:
                        raise Invalid("single content length required")
                    n=int(self.headers.get("Content-Length","0"))
                    if not 0<n<=16384:
                        return self.reply(413,{"error":"invalid body size"})
                    if self.headers.get_content_type()!="application/json":
                        return self.reply(415,{"error":"JSON required"})
                    data=json.loads(self.rfile.read(n))
                    if not isinstance(data,dict):
                        raise Invalid("JSON object required")
                t,r=identity
                if action=="critique":
                    if r!="creator":
                        raise PermissionError()
                    result=critique(data)
                else:
                    result=store.call(t,r,action,data)
                self.reply(200,result)
            except PermissionError:
                self.reply(403,{"error":"role denied"})
            except Conflict as e:
                self.reply(409,{"error":str(e)})
            except (Invalid,ValueError,TypeError,RecursionError):
                self.reply(400,{"error":"invalid request"})
            except (OSError,socket.timeout):
                self.close_connection=True
            except Exception:
                self.reply(500,{"error":"internal failure"})
        def do_GET(self): self.route("GET")
        def do_POST(self): self.route("POST")
        def do_DELETE(self): self.route("DELETE")
    return Handler

class BoundedServer(ThreadingHTTPServer):
    daemon_threads=True
    slots=threading.BoundedSemaphore(16)
    def process_request(self,request,address):
        if not self.slots.acquire(blocking=False):
            request.close()
            return
        try:
            super().process_request(request,address)
        except BaseException:
            self.slots.release()
            raise
    def process_request_thread(self,*args):
        try:
            super().process_request_thread(*args)
        finally:
            self.slots.release()

def main():
    creds=identities()
    store=Store(os.environ.get("CINEVERSE_DB","cineverse.db"))
    with BoundedServer((os.environ.get("CINEVERSE_HOST","127.0.0.1"),int(os.environ.get("CINEVERSE_PORT","8080"))),handler(store,creds)) as server:
        server.serve_forever()

if __name__=="__main__":
    main()
