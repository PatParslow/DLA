"""Client for tls_serve_bench.patlang: N TLS 1.3 connections with Python's ssl.

Start the server with its output going to LOG, then run
    py -3 tls_client.py PORT N D:/PatLang/packages/tls/spec/data/certs/root.pem LOG
The client waits until LOG says "ready", then connects N times, one after
another, sends a message and reads the reply each time (Volume 6, GAP-28).
"""
import socket, ssl, sys, time
port, n, ca = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
ctx = ssl.create_default_context(cafile=ca)
ctx.minimum_version = ssl.TLSVersion.TLSv1_3
ctx.verify_flags &= ~getattr(ssl, "VERIFY_X509_STRICT", 0)
log = sys.argv[4]
for _ in range(600):
    if "ready" in open(log).read(): break
    time.sleep(0.5)
t = time.time(); ok = 0
for i in range(n):
    with socket.create_connection(("127.0.0.1", port), timeout=120) as raw:
        with ctx.wrap_socket(raw, server_hostname="localhost") as s:
            s.sendall(b"hello from python"); r = s.recv(100); ok += r == b"hello"
print(f"client: n={n} ok={ok} {1000*(time.time()-t)/n:.0f} ms per connection")
