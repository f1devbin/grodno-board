#!/usr/bin/env python3
"""Локальный сервер для табло: http://<ip>:8000/

Дополнительно отдаёт /traffic?region=N — проксирует XML пробок Яндекса
со своего IP и добавляет CORS. Это надёжный путь, когда внешние прокси
(r.jina.ai и т.п.) недоступны.
"""
import http.server
import socketserver
import sys
import socket
import time
import urllib.request
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
CACHE = {"key": None, "at": 0, "body": None}


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, must-revalidate")
        super().end_headers()

    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        if self.path.startswith("/traffic"):
            self.handle_traffic()
            return
        super().do_GET()

    def handle_traffic(self):
        q = urllib.parse.urlparse(self.path).query
        region = urllib.parse.parse_qs(q).get("region", ["10274"])[0]

        now = time.time()
        if CACHE["key"] == region and CACHE["body"] and now - CACHE["at"] < 30:
            body = CACHE["body"]
        else:
            url = "https://export.yandex.ru/bar/reginfo.xml?region=" + region
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "tablo/1.0"})
                body = urllib.request.urlopen(req, timeout=10).read()
                CACHE.update(key=region, at=now, body=body)
            except Exception as e:
                self.send_response(502)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(("proxy error: %s" % e).encode("utf-8"))
                return

        self.send_response(200)
        self.send_header("Content-Type", "application/xml; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


if __name__ == "__main__":
    with socketserver.ThreadingTCPServer(("0.0.0.0", PORT), Handler) as httpd:
        print("табло: http://%s:%d/" % (local_ip(), PORT))
        print("пробки-прокси: http://%s:%d/traffic?region=10274" % (local_ip(), PORT))
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nостановлено")
