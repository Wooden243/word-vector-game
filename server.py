import json
import mimetypes
import random
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import unicodedata
from urllib.parse import urlsplit, parse_qs
from game import ROOT, Model

class Handler(BaseHTTPRequestHandler):
    def send(self, code, data, kind="application/json"):
        if kind == "application/json":
            data = json.dumps(data,ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind+"; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        name = urlsplit(self.path).path
        if name == "/lookup":
            word = parse_qs(urlsplit(self.path).query).get("word", [""])[0]
            return self.send(200, unicodedata.normalize("NFKC",word.strip()) in self.server.model.vectors)
        if name == "/topics":
            return self.send(200,random.sample(self.server.model.topics, 2))
        assets = {"/":"index.html","/style.css":"style.css","/app.js":"app.js","/plot.js":"plot.js"}
        if name not in assets:
            return self.send_error(404)
        path = ROOT / assets[name]
        self.send(200,path.read_bytes(),mimetypes.guess_type(path.name)[0])

    def do_POST(self):
        if self.path != "/judge":
            return self.send_error(404)
        try:
            size = int(self.headers.get("Content-Length",0))
            if not 0 < size <= 4096:
                raise ValueError("入力サイズを確認してください。")
            words = json.loads(self.rfile.read(size))
            if not isinstance(words,list) or not all(isinstance(w,str) for w in words):
                raise ValueError("単語を入力してください。")
            self.send(200,self.server.model.judge(words))
        except ValueError as error:
            self.send(400,{"error":str(error)})

if __name__ == "__main__":
    try:
        model = Model()
    except (ValueError, sqlite3.DatabaseError) as error:
        raise SystemExit(f"{error} モデルの再取得: python3 setup_model.py")
    with ThreadingHTTPServer(("127.0.0.1",8744),Handler) as server:
        server.model = model
        print("Word Geometry   http://localhost:8744",flush=True)
        server.serve_forever()
