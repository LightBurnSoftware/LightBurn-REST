#!/usr/bin/env python3
"""Connects an MCP client that only launches local programs to LightBurn's MCP endpoint.

LightBurn and MillMage serve MCP over HTTP at /mcp once "Allow AI Assistants
(MCP)" is on in their settings. Most AI assistants connect to that address
directly. Some, such as Claude Desktop, can only start a program and talk to it
over stdin and stdout. This script is that program: it reads each JSON-RPC
message from stdin, posts it to the endpoint, and writes the reply to stdout.

Python 3.8 or later, standard library only. See README.md for setup.
"""

import argparse
import base64
import json
import os
import sys
import threading
import urllib.error
import urllib.request

PORTS = {"lightburn": 19520, "millmage": 19521}
META_VERSION = "io.modelcontextprotocol/protocolVersion"

_out_lock = threading.Lock()
_negotiated = {"version": None}  # legacy protocol version from initialize


def log(message):
    print(f"lightburn-mcp-bridge: {message}", file=sys.stderr, flush=True)


def write_message(obj):
    line = json.dumps(obj, separators=(",", ":"), ensure_ascii=False) + "\n"
    with _out_lock:
        sys.stdout.buffer.write(line.encode("utf-8"))
        sys.stdout.buffer.flush()


def error_reply(msg_id, message, code=-32603):
    write_message({"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}})


def header_value(value):
    """Mcp-Name value, in the base64 sentinel form when it is not plain ASCII."""
    plain = (
        value.isascii()
        and value == value.strip()
        and all(0x20 <= ord(c) <= 0x7E for c in value)
        and not (value.startswith("=?base64?") and value.endswith("?="))
    )
    if plain:
        return value
    return "=?base64?" + base64.b64encode(value.encode("utf-8")).decode("ascii") + "?="


def build_headers(msg, token):
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    params = msg.get("params") if isinstance(msg.get("params"), dict) else {}
    meta = params.get("_meta") if isinstance(params.get("_meta"), dict) else {}
    method = msg.get("method")
    if META_VERSION in meta:
        # 2026-07-28 and later: the version and method are mirrored in headers.
        headers["MCP-Protocol-Version"] = str(meta[META_VERSION])
        if method:
            headers["Mcp-Method"] = method
        if method in ("tools/call", "prompts/get") and "name" in params:
            headers["Mcp-Name"] = header_value(str(params["name"]))
        elif method == "resources/read" and "uri" in params:
            headers["Mcp-Name"] = header_value(str(params["uri"]))
    elif _negotiated["version"] and method != "initialize":
        headers["MCP-Protocol-Version"] = _negotiated["version"]
    return headers


def relay_body(body, content_type):
    """Writes the JSON-RPC message(s) in an HTTP response body to stdout."""
    if not body.strip():
        return
    if "text/event-stream" in content_type:
        for line in body.decode("utf-8", "replace").splitlines():
            if line.startswith("data:"):
                data = line[5:].strip()
                if data:
                    write_message(json.loads(data))
        return
    reply = json.loads(body)
    if isinstance(reply, dict):
        result = reply.get("result")
        if isinstance(result, dict) and "protocolVersion" in result:
            _negotiated["version"] = result["protocolVersion"]
    write_message(reply)


def forward(raw, args, opener):
    try:
        msg = json.loads(raw)
    except ValueError:
        log("ignored a line that is not JSON")
        return
    if not isinstance(msg, dict):
        log("ignored a message that is not a JSON object")
        return
    msg_id = msg.get("id")
    is_request = "id" in msg and "method" in msg

    request = urllib.request.Request(
        args.url, data=raw, headers=build_headers(msg, args.token), method="POST"
    )
    try:
        with opener.open(request, timeout=args.timeout) as resp:
            relay_body(resp.read(), resp.headers.get("Content-Type", ""))
    except urllib.error.HTTPError as err:
        body = err.read()
        content_type = err.headers.get("Content-Type", "") if err.headers else ""
        try:
            rpc = json.loads(body) if "json" in content_type else None
        except ValueError:
            rpc = None
        if isinstance(rpc, dict) and rpc.get("jsonrpc") == "2.0":
            write_message(rpc)  # a JSON-RPC error from the endpoint
        elif is_request:
            if err.code == 404:
                text = "The MCP endpoint is off. Turn on Allow AI Assistants (MCP) in the application's settings."
            elif err.code == 401:
                text = "Refused: from another computer, the endpoint needs the network token (--token)."
            else:
                text = f"The application answered HTTP {err.code}."
            error_reply(msg_id, text)
    except (urllib.error.URLError, OSError) as err:
        if is_request:
            reason = getattr(err, "reason", err)
            error_reply(
                msg_id,
                f"Cannot reach {args.url} ({reason}). Is the application running, "
                "with Allow AI Assistants (MCP) on?",
            )
    except ValueError:
        if is_request:
            error_reply(msg_id, "The application sent a reply that is not JSON.")


def main():
    parser = argparse.ArgumentParser(
        description="Relays MCP messages between stdin/stdout and LightBurn's /mcp endpoint."
    )
    parser.add_argument(
        "--product",
        choices=sorted(PORTS),
        default=os.environ.get("LIGHTBURN_MCP_PRODUCT", "lightburn"),
        help="Selects the default port: 19520 for LightBurn, 19521 for MillMage.",
    )
    parser.add_argument(
        "--url",
        default=os.environ.get("LIGHTBURN_MCP_URL"),
        help="Full endpoint URL, for another computer or a per-device port. "
        "Default: http://localhost:<port>/mcp.",
    )
    parser.add_argument(
        "--token",
        default=os.environ.get("LIGHTBURN_MCP_TOKEN"),
        help="The network token from the application's settings. Needed only for another computer.",
    )
    parser.add_argument("--timeout", type=float, default=120.0, help="Seconds to wait for a reply.")
    args = parser.parse_args()
    if not args.url:
        args.url = f"http://localhost:{PORTS[args.product]}/mcp"

    # No proxy: the endpoint is on this computer or this network.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    log(f"relaying to {args.url}")

    threads = []
    for raw in sys.stdin.buffer:
        if not raw.strip():
            continue
        # One thread per message, so a slow call does not hold up the others.
        t = threading.Thread(target=forward, args=(raw.strip(), args, opener), daemon=True)
        t.start()
        threads.append(t)
        threads = [x for x in threads if x.is_alive()]
    for t in threads:
        t.join(timeout=args.timeout)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
