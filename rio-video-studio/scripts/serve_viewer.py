"""確認画面を表示する簡易サーバー。Range 要求に応えるので、動画の頭出しが効く。

使い方：python scripts/serve_viewer.py <確認画面のフォルダ> [ポート]
"""
import os, re, sys, http.server
class H(http.server.SimpleHTTPRequestHandler):
    def send_head(self):
        rng = self.headers.get('Range'); path = self.translate_path(self.path)
        if not rng or not os.path.isfile(path): return super().send_head()
        m = re.match(r'bytes=(\d*)-(\d*)', rng); size = os.path.getsize(path)
        start = int(m.group(1) or 0); end = int(m.group(2)) if m.group(2) else size - 1
        f = open(path, 'rb'); f.seek(start); self._left = end - start + 1
        self.send_response(206); self.send_header('Content-Type', self.guess_type(path))
        self.send_header('Content-Range', f'bytes {start}-{end}/{size}'); self.send_header('Content-Length', str(self._left))
        self.send_header('Accept-Ranges', 'bytes'); self.end_headers(); return f
    def copyfile(self, src, dst):
        left = getattr(self, '_left', None)
        if left is None: return super().copyfile(src, dst)
        while left > 0:
            b = src.read(min(65536, left))
            if not b: break
            dst.write(b); left -= len(b)
os.chdir(sys.argv[1])
port = int(sys.argv[2]) if len(sys.argv) > 2 else 8774
print(f"http://127.0.0.1:{port}/")
http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
