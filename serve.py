#!/usr/bin/env python3
"""Локальный сервер для табло: доступен в сети по адресу http://<ip>:8000/
Запуск:  python3 serve.py [порт]
"""
import http.server
import socketserver
import sys
import socket

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # чтобы при правках браузер не показывал старую версию
        self.send_header('Cache-Control', 'no-store, must-revalidate')
        super().end_headers()

    def log_message(self, fmt, *args):
        pass


def local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 80))
        return s.getsockname()[0]
    except OSError:
        return '127.0.0.1'
    finally:
        s.close()


if __name__ == '__main__':
    with socketserver.ThreadingTCPServer(('0.0.0.0', PORT), Handler) as httpd:
        print('табло: http://%s:%d/' % (local_ip(), PORT))
        print('локально: http://127.0.0.1:%d/' % PORT)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print('\nостановлено')
