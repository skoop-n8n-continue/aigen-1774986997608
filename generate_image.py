import subprocess
import json
import os

cmd = [
    "npx", "-y", "mcp-remote",
    "https://n8n.skoopsignage.dev/mcp/image-asset-generator-dev",
    "--header", "Authorization:0P6NnK7yXIn0MPpHw3Qy"
]

env = os.environ.copy()
env["npm_config_cache"] = "/tmp/newnpm"

p = subprocess.Popen(cmd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

try:
    p.stdin.write(json.dumps({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}) + "\n")
    p.stdin.flush()

    while True:
        line = p.stdout.readline()
        if not line: break
        try:
            resp = json.loads(line.strip())
            if resp.get("id") == 1:
                p.stdin.write(json.dumps({"jsonrpc":"2.0","method":"notifications/initialized"}) + "\n")

                tool_call = {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {
                        "name": "image-asset-generator-tool",
                        "arguments": {
                            "JSON": {
                                "width": "1024",
                                "height": "768",
                                "remove_background": "false",
                                "prompt": "A beautiful cinematic illustration of a 'Hello World' glowing neon sign, futuristic synthwave style, high quality",
                                "image_name": "hello_world",
                                "s3_base_path": "n8n-continue/aigen-1774986997608"
                            }
                        }
                    }
                }
                p.stdin.write(json.dumps(tool_call) + "\n")
                p.stdin.flush()
            elif resp.get("id") == 2:
                print(json.dumps(resp, indent=2))
                break
        except json.JSONDecodeError:
            pass
finally:
    p.terminate()
