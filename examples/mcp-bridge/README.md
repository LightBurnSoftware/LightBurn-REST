# MCP bridge for Claude Desktop

LightBurn and MillMage have an MCP endpoint built in: turn on **Allow AI
Assistants (MCP)** under **Settings → Extensions**, and an assistant connects
to `http://localhost:19520/mcp` (MillMage: `19521`). Most assistants take that
address directly; see the [MCP guide](../../docs/mcp.md).

Claude Desktop cannot. Its local servers must be programs it starts and talks
to over stdin and stdout, and its custom connectors run from Anthropic's
servers, which cannot reach your computer. `lightburn_mcp_bridge.py` is that
program: it passes each message between Claude Desktop and the endpoint.

**On the computer running LightBurn, you do not need this script.** Click
**Add to Claude Desktop** in **Settings → Extensions** instead: the
application installs a Claude Desktop extension that does the same job, with
nothing to configure. Use this script for Claude Desktop on another computer
(with `--token`), or for another assistant that only starts local programs.

## Requirements

- LightBurn or MillMage with **Allow AI Assistants (MCP)** on.
- Python 3.8 or later. Nothing else: the script uses the standard library only.
  On Windows, install Python from [python.org](https://www.python.org/downloads/)
  or the Microsoft Store; on macOS, `python3` comes with the Xcode command line
  tools, or from python.org.

## Set up Claude Desktop

1. Save `lightburn_mcp_bridge.py` somewhere permanent, for example
   `C:\Tools\lightburn_mcp_bridge.py` or `~/Tools/lightburn_mcp_bridge.py`.
2. In Claude Desktop, open **Settings → Developer → Edit Config**. This opens
   `claude_desktop_config.json`.
3. Add a `lightburn` entry under `mcpServers` (create `mcpServers` if the file
   has none), with the path from step 1:

   **Windows**

   ```json
   {
     "mcpServers": {
       "lightburn": {
         "command": "python",
         "args": ["C:\\Tools\\lightburn_mcp_bridge.py"]
       }
     }
   }
   ```

   If `python` is not found, use `py` as the command, or the full path to
   `python.exe`.

   **macOS**

   ```json
   {
     "mcpServers": {
       "lightburn": {
         "command": "python3",
         "args": ["/Users/you/Tools/lightburn_mcp_bridge.py"]
       }
     }
   }
   ```

4. Quit Claude Desktop completely and start it again. The LightBurn tools
   appear in the tools menu of a new chat.

For MillMage, add `"--product", "millmage"` after the script path in `args`.
To use both, add two entries with different names.

## Another computer

When LightBurn runs on a different computer, turn on **Allow API Access From
Network** there as well, then copy the **MCP address** and **Network token**
from the same settings panel into `args`:

```json
"args": [
  "C:\\Tools\\lightburn_mcp_bridge.py",
  "--url", "http://192.168.1.20:19520/mcp",
  "--token", "the-network-token"
]
```

The token can go in the `LIGHTBURN_MCP_TOKEN` environment variable instead
(`"env": {"LIGHTBURN_MCP_TOKEN": "..."}` in the entry) to keep it out of `args`.

## Options

| Option | Environment variable | Default | Meaning |
|---|---|---|---|
| `--product` | `LIGHTBURN_MCP_PRODUCT` | `lightburn` | `lightburn` (port 19520) or `millmage` (port 19521) |
| `--url` | `LIGHTBURN_MCP_URL` | `http://localhost:<port>/mcp` | The full endpoint address, for another computer or a per-device port |
| `--token` | `LIGHTBURN_MCP_TOKEN` | none | The network token; needed only for another computer |
| `--timeout` | | `120` | Seconds to wait for a reply |

## Troubleshooting

The bridge reports problems back to Claude as tool errors, and writes a line to
Claude Desktop's MCP log (**Settings → Developer**, then the server's log):

- *Cannot reach ...*: the application is not running, or the address is wrong.
- *The MCP endpoint is off*: turn on **Allow AI Assistants (MCP)**.
- *Refused*: from another computer, the token is missing or out of date. A new
  token from **New Token** replaces the old one everywhere.

## License

MIT, like the other self-contained examples here; see [`../LICENSE`](../LICENSE).
