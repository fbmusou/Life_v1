"""Check what's actually responding on port 8000."""
import socket

# Connect to port 8000 and send a raw HTTP request
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.settimeout(5)
sock.connect(('127.0.0.1', 8000))

# Send request for /book
request = b"GET /book HTTP/1.1\r\nHost: 127.0.0.1:8000\r\nConnection: close\r\n\r\n"
sock.sendall(request)

response = b""
while True:
    chunk = sock.recv(4096)
    if not chunk:
        break
    response += chunk

sock.close()

text = response.decode('utf-8', errors='replace')
print("=== Response from port 8000 ===")
print(f"Length: {len(text)} bytes")
print(f"First 500 chars:\n{text[:500]}")

# Check if it's JSON error or HTML
if '"detail"' in text:
    print("\n❌ This is a JSON error response (Not Found)")
elif '<!DOCTYPE' in text or '<html' in text:
    print("\n✅ This is an HTML response")
else:
    print(f"\n? Unknown response type")
