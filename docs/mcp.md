# AI assistants (MCP)

LightBurn and MillMage have a built-in [Model Context Protocol](https://modelcontextprotocol.io)
endpoint, so an AI assistant (Claude, ChatGPT, Gemini, Codex, a local model
through Ollama or LM Studio, and others) can work with the open project. It
serves the same API on the same port as the REST API, at `/mcp` instead of
`/api`.

The assistant can:

- read the machine and job state, the position and the display units;
- read the project: layers, cut settings and the material library;
- import artwork, such as an SVG it generated, and open project files;
- list, move, copy and delete shapes;
- change cut settings.

Each change is one undo step in the application, however many shapes it
touches.

It cannot move the machine, frame, or start, pause or stop a job. The endpoint
offers no machine control, for the same reason the REST API offers none to
applications. Every cut setting an assistant changes must be reviewed by the
operator in the application before the job runs; see [Safety](../SAFETY.md).

The camera overlay is not offered over MCP.

## Turning it on

Open **Settings → Extensions** and tick **Allow AI Assistants (MCP)**. The
**MCP address** below the check box is the address to give the assistant:

| Product | Address on the same computer |
|---|---|
| LightBurn | `http://localhost:19520/mcp` |
| MillMage | `http://localhost:19521/mcp` |

No pairing and no token are needed on the same computer: turning the endpoint
on is the consent. Untick the box to turn it off; the endpoint then answers
`404` to everything.

The endpoint listens while the application is open. With more than one copy
open, the port follows the focused window, as for the REST API (see
[Multiple instances](overview.md#multiple-instances)): the assistant works with
whichever copy you last clicked into. A device's
per-device API port, when it has one, also serves `/mcp`.

## From another computer

An assistant on another computer needs two more things:

1. **Allow API Access From Network**, in the same panel. With it on, the
   **MCP address** shows this computer's network address, for example
   `http://192.168.1.20:19520/mcp`.
2. The **Network token** shown below it. The assistant sends it with every
   request as an HTTP header:

   ```http
   Authorization: Bearer <network token>
   ```

The token is created the first time both boxes are on and stays the same until
you press **New Token**. A new token replaces the old one at once: every
assistant on another computer stops working until it is given the new one.
Treat the token like a password: anyone on your network who has it can change
your cut settings and import files.

Requests from another computer without the right token get `401`. They also
cannot use the `path` argument of `import_file` and `open_project` (a file on
the computer running the application); they send the file's content instead.

Setting this up takes more steps than on the same computer: each assistant has
its own place for the address and the header, shown below. The REST API's
paired secrets do not work here; MCP clients can only send a fixed header.

!!! warning "Do not put the endpoint on the internet"
    Do not make the endpoint reachable from the internet through a tunnel or a
    reverse proxy, such as ngrok, Cloudflare Tunnel or a web server on the same
    computer. These pass each request on from the same computer, so the
    application treats it as a local request and asks for no token. Anyone who
    finds the address could then change your cut settings, and open or import
    any file on the computer.

## Connecting an assistant

Assistants differ in how they add an MCP server. Each example uses LightBurn on
the same computer; for MillMage use port `19521`, and for another computer use
the address from the settings panel and add the token header shown.

### Claude Code

```sh
claude mcp add --transport http lightburn http://localhost:19520/mcp
```

From another computer, add `--header "Authorization: Bearer <token>"`.

### Claude Desktop

On Windows and macOS, click **Add to Claude Desktop** beside the check box in
**Settings → Extensions**. The application creates a Claude Desktop extension
for itself, `LightBurn.mcpb` (MillMage: `MillMage.mcpb`), then:

- **macOS:** Claude Desktop opens the file and asks you to confirm the install.
- **Windows:** the file is shown selected in a file window, because Claude
  Desktop for Windows does not open `.mcpb` files itself. In Claude Desktop,
  open **Settings → Desktop app → Extensions** and drag the file onto that
  page; Claude Desktop asks you to confirm the install.

A Mac without Claude Desktop gets the file window too, with a note on where to
get Claude Desktop.

That is all: Claude Desktop runs the extension with its own Node.js, so there
is nothing else to install. LightBurn and MillMage each add their own
extension. If your Claude account belongs to an organization, its admin can
turn extensions off; Claude Desktop then cannot install it.

Claude Desktop starts the extension when it starts. If the application is
closed or the check box is off, Claude reports that it cannot reach it; start
the application, tick the box, and ask again.

The extension always uses the default port (LightBurn `19520`, MillMage
`19521`), so with more than one copy open it works with whichever copy you last
clicked into. It cannot yet be pointed at a device's own API port to stay with
one device's copy. To do that, use the bridge below with `--url` and that port.

For Claude Desktop on another computer, use the
[MCP bridge](https://github.com/LightBurnSoftware/LightBurn-REST/tree/main/examples/mcp-bridge)
instead, a small Python script that Claude Desktop starts and that relays to
the endpoint with the network token. Its README has the configuration for
Windows and macOS. Claude's custom connectors (Settings → Connectors) cannot
reach the endpoint: they connect from Anthropic's servers, not from your
computer.

### ChatGPT desktop app and Codex

The ChatGPT desktop app for Windows and macOS includes Codex, and both use the
same MCP servers. In the app, open **Settings → MCP servers → Add server**,
enter a name, choose **Streamable HTTP**, enter
`http://localhost:19520/mcp`, save, and restart. Type `/mcp` in the composer to
check that it is connected.

The app, the Codex CLI and the IDE extension keep these servers in
`~/.codex/config.toml`, which you can also edit by hand:

```toml
[mcp_servers.lightburn]
url = "http://localhost:19520/mcp"
```

From another computer, add `bearer_token_env_var = "LIGHTBURN_MCP_TOKEN"` and
set that environment variable to the token, or
`http_headers = { Authorization = "Bearer <token>" }`. The command
`codex mcp add lightburn --url http://localhost:19520/mcp` writes the same
entry.

### Gemini CLI

In `~/.gemini/settings.json`:

```json
{
  "mcpServers": {
    "lightburn": {
      "httpUrl": "http://localhost:19520/mcp"
    }
  }
}
```

The key is `httpUrl`; `url` means the older SSE transport and connects with no
tools. From another computer, add
`"headers": {"Authorization": "Bearer <token>"}`.

### VS Code (GitHub Copilot)

In `.vscode/mcp.json`, or the user `mcp.json`:

```json
{
  "servers": {
    "lightburn": {
      "type": "http",
      "url": "http://localhost:19520/mcp"
    }
  }
}
```

From another computer, add `"headers": {"Authorization": "Bearer <token>"}`.

### Cursor and LM Studio

Both use an `mcp.json` with `mcpServers`:

```json
{
  "mcpServers": {
    "lightburn": {
      "url": "http://localhost:19520/mcp"
    }
  }
}
```

From another computer, add `"headers": {"Authorization": "Bearer <token>"}`.
Some LM Studio versions do not send configured headers, so from another
computer LM Studio may be refused; on the same computer it needs none.

### Local models through Ollama

Ollama itself does not connect to MCP servers; an MCP client that uses Ollama
for the model does:

- **Open WebUI**: an administrator adds the address under **Admin Settings →
  External Tools**, with the type set to MCP (Streamable HTTP). From another
  computer, choose Bearer authentication and paste the token.
- **ollmcp** (mcp-client-for-ollama):
  `ollmcp mcp add --transport http lightburn http://localhost:19520/mcp`.

### Hermes Agent

In `~/.hermes/config.yaml`:

```yaml
mcp_servers:
  lightburn:
    url: "http://localhost:19520/mcp"
```

From another computer, add `headers:` with `Authorization: "Bearer <token>"`.

### Assistants that cannot connect

ChatGPT and Claude on the web, and the Gemini app, reach MCP servers only from
their providers' servers, which cannot reach your computer. They cannot use the
endpoint, with or without the bridge. Do not open it to the internet for them:
see the warning under [From another computer](#from-another-computer).

## Tools

| Tool | What it does |
|---|---|
| `get_status` | Device profile, link state and device features |
| `get_position` | Machine and workpiece coordinates (mm) |
| `get_state` | Position, job, settings, overrides, connection, and the result of the last import |
| `get_units` | Display units for speed and distance |
| `get_support_data` | Build, system, license status and every preference, as `GET /api/support-data`; not on a device's port |
| `get_project` | File, shape count, workspace size, device |
| `get_layers` | Layers in use, or all of them |
| `get_cuts` | Cut settings in use, as a summary or in full |
| `get_cut` | One cut entry |
| `get_material_library` | The loaded material library, with a name filter |
| `update_cut` | Change one cut entry |
| `get_shapes` | The top-level shapes of the current page, or one shape with a group's children |
| `move_shapes` | Move shapes by an offset or to a point |
| `copy_shapes` | Copy shapes, optionally placing the copies |
| `delete_shapes` | Delete shapes |
| `export_shapes` | Shapes as one SVG document, to read or edit their outlines |
| `import_file` | Import a file or generated SVG into the project, with placement |
| `open_project` | Replace the project with a file |

The tool descriptions the assistant receives give the details. The fields are
those of the matching REST endpoints in the [reference](api-reference.md);
the shape tools follow [Shapes](shapes.md).

`get_support_data` returns what Help > Generate Support Data collects. It
leaves out the license key and every secret, but includes file paths, recent
files, the contact email given for bug reports, and each device's address or
port. It covers every device profile, so a device's own API port does not
offer it.

`import_file` and `open_project` return as soon as the application has the
file; the import runs in the background. Its result appears in `get_state` as
`last_import`, numbered so the assistant can tell it is the one it started.
After an import, its `shape_ids` name the new top-level shapes, so the
assistant can move or copy what it just added.

To change a shape's outline, the assistant exports it with `export_shapes`,
edits the SVG, imports the result in the same place, and deletes the original.
`export_shapes` refuses an SVG over 1 MB, which usually means embedded images:
the assistant then exports fewer shapes at a time.

Shape positions and `import_file`'s position are always in
[screen coordinates](shapes.md#coordinates): millimetres from the bottom-left
corner of the workspace as you see it, x to the right and y up, whatever
corner your machine's origin is in. "Move it left" therefore moves it left on
your screen. These are not the machine coordinates `get_position` reports.

## Protocol details

For client authors:

- Streamable HTTP transport, one endpoint, `POST` only. `GET` and `DELETE`
  answer `405`.
- One JSON-RPC message per request; batches are refused. Replies are always
  `application/json`, never a stream. Notifications get `202` with no body.
- Stateless: no `Mcp-Session-Id` is issued, and one sent is ignored.
- Protocol versions `2026-07-28`, `2025-11-25`, `2025-06-18` and `2025-03-26`.
  A request whose `params._meta` carries
  `io.modelcontextprotocol/protocolVersion` is served as `2026-07-28`, with its
  `MCP-Protocol-Version`, `Mcp-Method` and `Mcp-Name` headers checked against
  the body (`400`, error `-32020`, on a mismatch). Anything else follows the
  `initialize` handshake of the earlier versions.
- Tools only: no resources, prompts, sampling or subscriptions.
- A request with an `Origin` header that is not a loopback address is refused
  with `403`, against DNS rebinding.
