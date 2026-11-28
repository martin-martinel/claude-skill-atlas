#!/usr/bin/env python3
"""Send a Python file to the live Blender through the blender-mcp add-on socket.

Usage: python3 bmcp.py script.py [--timeout SECONDS] [--no-front]

Brings Blender to the front first (its command timer stalls in the background),
starts Blender if the port is closed, and prints the script's stdout or the error.
"""
import json, socket, subprocess, sys, time

HOST, PORT = "127.0.0.1", 9876


def port_open():
    try:
        socket.create_connection((HOST, PORT), timeout=2).close()
        return True
    except OSError:
        return False


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    timeout = 1800
    if "--timeout" in args:
        i = args.index("--timeout"); timeout = float(args[i + 1]); del args[i:i + 2]
    front = "--no-front" not in args
    args = [a for a in args if a != "--no-front"]
    code = open(args[0]).read()

    if front or not port_open():
        subprocess.run(["open", "-a", "Blender"], check=False)
    for _ in range(45):
        if port_open():
            break
        time.sleep(2)
    else:
        sys.exit("Blender add-on server not reachable on 9876 (is the MCP for Blender add-on enabled?)")

    s = socket.create_connection((HOST, PORT), timeout=timeout)
    s.sendall(json.dumps({"type": "execute_code", "params": {"code": code}}).encode())
    buf = b""
    while True:
        chunk = s.recv(65536)
        if not chunk:
            break
        buf += chunk
        try:
            resp = json.loads(buf.decode()); break
        except ValueError:
            continue
    s.close()
    if resp.get("status") == "error":
        msg = resp.get("message", "")
        try:
            err = json.loads(msg); print(err.get("traceback", msg), file=sys.stderr)
        except ValueError:
            print(msg, file=sys.stderr)
        sys.exit(1)
    r = resp.get("result", resp)
    print(r.get("result") if isinstance(r, dict) and "result" in r else json.dumps(resp))


if __name__ == "__main__":
    main()
