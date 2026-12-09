#!/usr/bin/env python3
"""Minimal SOCKS5 -> HTTP CONNECT bridge.
Listens 127.0.0.1:18081. For each SOCKS5 CONNECT, opens an HTTP CONNECT
tunnel through the VM egress proxy (from env http_proxy) and relays bytes.
Logs every target host:port to /home/hatch/v2rayN-test/socks-bridge.log.
"""
import os, socket, socketserver, threading, base64, sys
from urllib.parse import urlparse

LOG = "/home/hatch/v2rayN-test/socks-bridge.log"
PROXY = urlparse(os.environ.get("http_proxy") or os.environ.get("HTTP_PROXY") or "")
PX_HOST, PX_PORT = PROXY.hostname, PROXY.port or 3128
PX_AUTH = None
if PROXY.username:
    PX_AUTH = base64.b64encode(f"{PROXY.username}:{PROXY.password or ''}".encode()).decode()

def log(msg):
    with open(LOG, "a") as f:
        f.write(msg + "\n")

def relay(a, b):
    try:
        while True:
            d = a.recv(65536)
            if not d: break
            b.sendall(d)
    except OSError:
        pass
    finally:
        try: b.shutdown(socket.SHUT_WR)
        except OSError: pass

class H(socketserver.BaseRequestHandler):
    def handle(self):
        c = self.request
        try:
            c.settimeout(15)
            h = c.recv(2)
            if len(h) < 2 or h[0] != 5: return
            n = h[1]
            c.recv(n)  # methods
            c.sendall(b"\x05\x00")  # no auth
            req = c.recv(4)
            if len(req) < 4 or req[0] != 5 or req[1] != 1: return
            atyp = req[3]
            if atyp == 1:
                host = socket.inet_ntoa(c.recv(4))
            elif atyp == 3:
                ln = c.recv(1)[0]
                host = c.recv(ln).decode()
            elif atyp == 4:
                host = socket.inet_ntop(socket.AF_INET6, c.recv(16))
            else:
                return
            port = int.from_bytes(c.recv(2), "big")
            log(f"CONNECT {host}:{port}")
            # open tunnel via egress proxy
            px = socket.create_connection((PX_HOST, PX_PORT), timeout=15)
            hdrs = f"CONNECT {host}:{port} HTTP/1.1\r\nHost: {host}:{port}\r\n"
            if PX_AUTH: hdrs += f"Proxy-Authorization: Basic {PX_AUTH}\r\n"
            px.sendall((hdrs + "\r\n").encode())
            resp = b""
            while b"\r\n\r\n" not in resp:
                chunk = px.recv(4096)
                if not chunk: raise OSError("proxy closed")
                resp += chunk
            if b" 200 " not in resp.split(b"\r\n", 1)[0]:
                log(f"PROXY REFUSED {host}:{port} -> {resp.splitlines()[0][:120]!r}")
                c.sendall(b"\x05\x05\x00\x01\x00\x00\x00\x00\x00\x00")
                px.close(); return
            c.sendall(b"\x05\x00\x00\x01\x00\x00\x00\x00\x00\x00")
            c.settimeout(None); px.settimeout(None)
            t1 = threading.Thread(target=relay, args=(c, px), daemon=True)
            t2 = threading.Thread(target=relay, args=(px, c), daemon=True)
            t1.start(); t2.start(); t1.join(); t2.join()
        except Exception as e:
            log(f"ERR {e}")
        finally:
            try: c.close()
            except OSError: pass

class S(socketserver.ThreadingTCPServer):
    request_queue_size = 128
    allow_reuse_address = True
    daemon_threads = True

if __name__ == "__main__":
    with S(("127.0.0.1", 18081), H) as srv:
        log("BRIDGE UP 127.0.0.1:18081")
        srv.serve_forever()
