import subprocess
import json
import time
import os
import sys

cmd = [
    "npx", "-y", "mcp-remote",
    "https://n8n.skoopsignage.dev/mcp/image-asset-generator-dev",
    "--header", "Authorization:0P6NnK7yXIn0MPpHw3Qy"
]

env = os.environ.copy()
env["npm_config_cache"] = "/tmp/newnpm"

p = subprocess.Popen(cmd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

try:
    # Init
    init_msg = {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}
    p.stdin.write(json.dumps(init_msg) + "\n")
    p.stdin.flush()

    while True:
        line = p.stdout.readline()
        if not line: break
        try:
            resp = json.loads(line.strip())
            print(json.dumps(resp, indent=2))

            if resp.get("id") == 1:
                p.stdin.write(json.dumps({"jsonrpc":"2.0","method":"notifications/initialized"}) + "\n")
                p.stdin.write(json.dumps({"jsonrpc":"2.0","id":2,"method":"tools/list"}) + "\n")
                p.stdin.flush()
            elif resp.get("id") == 2:
                # Successfully got tools
                break
        except json.JSONDecodeError:
            print("Non-JSON output:", line.strip())
finally:
    p.terminate()
