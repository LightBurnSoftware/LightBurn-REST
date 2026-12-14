# Examples

Reference clients for the LightBurn / MillMage REST API.

| Example | Description | License |
|---------|-------------|---------|
| [`spurline/`](spurline/) | FreeCAD workbench: generate gear profiles and send them to LightBurn / MillMage | **GPL-3.0** ([LICENSE](spurline/LICENSE)) |
| [`inkscape/`](inkscape/) | Inkscape extensions: draw the workspace, de-duplicate shared edges, send the drawing | **GPL-3.0** ([LICENSE](inkscape/LICENSE)) |
| [`mcp-bridge/`](mcp-bridge/) | Connects assistants that only start local programs to the built-in MCP endpoint, for example Claude Desktop on another computer (on the same computer, use **Add to Claude Desktop** in the app) | MIT ([LICENSE](LICENSE)) |

## Licensing

Example code in this directory is provided under the **MIT License**
([LICENSE](LICENSE)) **unless a subdirectory contains its own LICENSE file**, in
which case that license governs everything in that subdirectory.

The Spurline and Inkscape examples are distributed under **GPL-3.0** because
they integrate with GPL-licensed host software and dependencies. The MCP bridge
has no LICENSE file of its own, so the MIT default applies to it. See the LICENSE file in each
subdirectory for the applicable terms.

The MIT default is intended for self-contained, dependency-free examples (such
as a future standalone API client). When in doubt, the nearest enclosing
LICENSE file wins.

These licenses cover the example code only. They do not apply to LightBurn,
MillMage, the API implementations, or any other proprietary LightBurn Software
materials — see [`../NOTICE.md`](../NOTICE.md).
