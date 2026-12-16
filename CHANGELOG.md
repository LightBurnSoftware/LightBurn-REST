# Changelog

This changelog records changes to the LightBurn / MillMage REST API
documentation and specification. Dates use ISO 8601.

## 1.1 — Unreleased (LightBurn 2.3, MillMage 1.0)

A minor version: every change is backward-compatible with 1.0. It is also the
first version that covers MillMage, from MillMage 1.0 on (see
`docs/versioning.md`).

### Added

- `GET /api/version`: API version, product and application version. Needs no
  token, so clients can check compatibility before pairing.
- `JobState.run_type` on the `job` event and `GET /api/events/poll`: `job`,
  `frame` (bounding-box frame) or `oframe` (outline frame). Absent while idle,
  while busy with something that is not a run, on Ruida, and on MillMage for a
  job file uploaded to the machine rather than streamed.
- `LaserCut.hidden` (the cut's Show checkbox) and `LaserCut.sub_name` (the base
  layer's name). `sub_name` can also be set through `POST /api/cuts/{index}`.
  LightBurn 2.2.01 already returns and accepts both; 1.0 did not document them.
- `pattern` (Pattern Fill, new in LightBurn 2.3) and `invalid` in
  `LaserCut.mode`. `mode` is now documented as the cut type name the project
  file uses, lowercased; the existing values are unchanged.
- `vcarveinlayplug` and `vcarveinlaypocket` in `CncCut.operation`.
- `/mcp`, a built-in MCP endpoint for AI assistants on the App API ports,
  turned on with **Settings → Extensions → Allow AI Assistants (MCP)**. It
  offers the four app capabilities as MCP tools, never machine control.
  Callers on other computers need network access and the network token shown
  in the same panel. Guide: `docs/mcp.md`.
- **Add to Claude Desktop** (Windows and macOS), beside the MCP check box:
  the application builds a Claude Desktop extension (`.mcpb`) for itself and
  opens it in Claude Desktop (macOS), or shows it in a file window, ready to
  drag onto Claude Desktop's Extensions page (Windows). No Python, Node.js or
  config file needed.
- `examples/mcp-bridge/`, a standard-library Python script that connects
  Claude Desktop on another computer, or another assistant that only starts
  local programs, to the endpoint.
- Shapes: `GET /api/shapes` and `GET /api/shapes/{id}` (`project`) list the
  current page's top-level shapes with session ids and bounds;
  `POST /api/shapes/move`, `/copy` and `/delete` (`project_write`) change them,
  one undo step per request, all or nothing. Positions come in two frames,
  chosen with `coordinates`: `workspace` (the rulers' numbers, the default)
  or `screen` (bottom-left of the canvas as drawn, x right, y up). MCP gets
  the same as `get_shapes`, `move_shapes`, `copy_shapes` and
  `delete_shapes`, always in `screen`. Guide: `docs/shapes.md`.
- `POST /api/shapes/export` (`project`): top-level shapes as one SVG document,
  as File → Export writes it, with their combined bounds. With an upload and a
  delete, a client can change a shape's outline or part of a group. MCP gets
  the same as `export_shapes`, which refuses an SVG over 1 MB.
- `shape_ids` in the `file_imported` event: the top-level shapes an upload
  added.
- `X-Coordinates` on `/api/file/upload`: `screen` puts `X-Position-X/Y` in
  the screen frame.
- `GET /api/support-data` and the `diagnostics` capability it needs: the
  build, operating system, license status and every preference, as Help >
  Generate Support Data collects them, without the license key or secrets.
  MCP gets the same as `get_support_data`. Neither is on a device's port.
- `ConnectionStatus.device` on `GET /api/status` and the `connection` event:
  the selected device profile's protocol, connection, controller family, size
  and units.

### MillMage pre-release changes

Not breaking against 1.0, which does not cover MillMage, but clients written
against the MillMage 1.0.00 betas need updating:

- `CncCut.operation` values are now the type names the project file uses,
  lowercased: `rest_pocket` → `restpocket`, `dogbone_slot` → `dogboneslot`,
  `chamfer_profile` → `chamfer`, `inlay_female` → `femalepocket`,
  `inlay_male` → `maleinlay`, `vcarve` → `v-carving`,
  `vcarve_clear` → `vcarveclear`. MillMage 1.0.00 Beta 1 and Beta 2 report the
  old names.
- `X-Position-X/Y` count from the project origin, as the toolbar's X and Y
  fields do; they ignored the project origin before.

### Fixed

- `X-Origin` names the corner as the user sees it. On a LightBurn machine
  whose origin is on the right or at the rear, it used to name the mirrored
  corner: `top-left` placed the top-right corner as seen.
- `connected` on `GET /api/status` (and the `connection` event) was `true`
  for device profiles that never talk to a machine, such as **No Machine**.
  It is now `false` for them, as documented.

### Clarified

- `X-Filename` is reduced to its last path component, and the `filename` in
  the `202` response is the name actually used (`docs/uploading.md`).
- On LightBurn, `hidden` on `GET /api/layers` is derived from the layer's cuts,
  because Show is set per cut.

### Documentation

- The `ErrorResponse` example named a parameter of an endpoint outside the
  published API.

## 1.0 — 2026-11-02 (LightBurn 2.2.01)

First stable version. From here on the API follows the rules in
`docs/versioning.md`: breaking changes need a new major version. MillMage is
not covered by 1.0; it joins at 1.1.

No API changes since LightBurn 2.2.00: the contract is the specification as
published by the two 2.2.00 sections below, declared stable.

## 2026-10-19 — LightBurn 2.2.00: cut settings coverage (pre-stable)

Cut settings coverage. `GET /api/cuts` previously reported 16 of the roughly
75 settings the application's cut-settings editors write; this release closes
that gap and restructures the payload so clients can tell which settings apply
to the attached machine. LightBurn only — MillMage is unchanged.

The API was pre-stable at the time, so the breaking changes below shipped
without a version bump.

### Added

- `profile` on every LightBurn cut entry: `galvo`, `gantry` or `unknown`.
  Derived from the selected device profile, so it is correct with no machine
  physically connected.
- `params.galvo` — 14 galvo-only settings: the timing constants
  (`laser_on_tc`, `laser_off_tc`, `end_tc`, `polygon_tc`) and their
  `override_timings` gate, jump settings, dot delays, and wobble.
- `params.gantry` — 23 gantry-only settings: air assist, cut-through, lead
  in/out, PPI, dot mode, constant power, overcut and U-axis offset.
- Roughly 20 further `LaserCutParams` fields that apply to both machines,
  including `z_per_pass`, `angle_per_pass`, `scan_opt`, `angle`, `interval`,
  `ramp_length`, `perforate` / `perf_len` / `perf_skip`, `overscan`,
  `flood_fill`, `auto_rotate` and the `default_*` flags.
- `override_frequency` — the gate that decides whether `frequency` is applied
  at all.
- Cut-level fields: `negative`, `pass_through`, `enable_cleanup`,
  `sort_within_layer`, a `tabs` object, and `global_passes` on galvo.
- `in_use` and `shape_count` on every LightBurn cut entry. Counted per cut
  setting across every page, so a normal and an image cut sharing a layer are
  reported separately — which the per-layer count in `GET /api/layers` cannot
  do. MillMage entries already carried `shape_count`.
- `cells_per_inch`, `halftone_angle` and `link_dpi_to_interval` on image cuts.

### Changed (breaking)

- `LaserCutParams` now nests a machine-specific block. Exactly one of
  `params.galvo` / `params.gantry` is present, matching the entry's `profile`;
  the other machine's values remain stored in the project but are not
  reported. Clients reading machine-specific settings must look inside the
  block.
- `POST /api/cuts/{index}` rejects the machine block that doesn't match
  `profile` with `400`, rather than ignoring it. Sending `global_passes` to a
  gantry device is likewise a `400`.
- `start_delay` and `end_delay` moved into the machine blocks. They share
  storage but mean different things — dot delays on a galvo, pauses on a
  gantry — so they are now named per block rather than appearing once with an
  ambiguous meaning.

### Fixed

- `frequency` was reported without `override_frequency`, so a client could not
  tell whether a layer applied its frequency or inherited the device default,
  and `POST`ing `frequency` could silently have no effect because the gate
  stayed false.
- `global_passes` was not reported at all. On a galvo it repeats the entire
  sub-layer stack, so a client computing total passes from the response was
  low by that factor.

## 2026-10-19 — LightBurn 2.2.00: specification sync (pre-stable)

Specification synchronised with the current LightBurn / MillMage
implementation. The API was pre-stable at the time, so the breaking changes
below shipped without a version bump.

Shipped in LightBurn 2.2.00. The MillMage changes first shipped in
MillMage 1.0.00 Beta 1 (2026-10-22).

### Added

- `GET /api/overlay` — the camera overlay drawn on the workspace, as a PNG —
  and `GET /api/overlay/metadata` for its size, workspace placement and a
  `revision` change token. LightBurn only; MillMage returns `404`. Reading
  either endpoint never causes the application to capture a new frame; both
  return only what is already in memory.
- `distance_units` (`mm` / `in`) on `GET /api/units`, `GET /api/jog/settings`
  and the `settings` event, alongside `units`.
- `in/s` added to the `units` enum.
- Multiple instances section describing which running copy serves the port and
  what that means for a paired secret (`docs/overview.md`, spec description).
- `project_write` capability, requested through `POST /api/connect`.
- `POST /api/cuts/{index}` — partial update of one cut setting (LightBurn) or
  operation (MillMage). Validated as a whole, applied as a single undo step,
  and returns `409` while the cut settings / operation editor is open.
- `LaserCutParams` schema shared by a cut's base layer and its sub-layers,
  adding dual-source (`min_power_2`, `max_power_2`, `laser1_enabled`,
  `laser2_enabled`), `alt_source`, `q_pulse_width` and `fiber_pulse_width`.
  Image cuts gain the source and pulse fields too.
- Full sub-layer entries in `LaserCut.sub_layers`: `index`, `name`, `enabled`,
  `mode` and `params`.
- `device.laser` on `GET /api/project` (LightBurn): controller, galvo,
  flying galvo, UV, source count, MOPA and fiber flags.
- `CncCut.shape_count`, `CncCut.settings` (every stored operation property)
  and `CncCut.shared_fields`.
- `vcarve` and `vcarve_clear` values for `CncCut.operation`.

### Fixed

- `units` reported `mm/s` whenever the application's control units were set to
  `in/sec` or to either mixed mode (inch distances with metric speeds). A
  client converting on the reported unit was wrong by a factor of 25.4 — the
  same class of error corrected in the Inkscape examples last release. `units`
  is now strictly the speed unit and always accurate; the distance unit moved
  to the new `distance_units` field.
- `cut.index` on `GET /api/material-library` entries was `0`, which looked
  like a valid `/api/cuts` position. Library entries have no position in the
  cut list, so `index` and `layer_index` are now both `-1`.
- `POST /api/cuts/{index}` returned `409` instead of `404` for an
  out-of-range index while the cut editor was open.
- The state endpoints (`/api/status`, `/api/position`, `/api/jog/settings`,
  `/api/units`, `/api/events/poll`) returned empty objects when no machine was
  attached, and for a moment after the application started. They now always
  answer: `connected` is `false`, and settings and units report real values.

### Changed (breaking)

- The `project` capability now also grants the camera overlay endpoints.
  Existing tokens holding `project` gain access to camera imagery without
  re-pairing, so a token issued before this release can read a picture of the
  user's machine area. Integrators requesting `project` should say so in their
  own documentation.
- `CncCut` no longer has `layer_index` or `priority` — operations attach to
  shapes and run in list order (`index`).
- `CncCut` no longer has top-level `vacuum` and `coolant`; they are now keys in
  `CncCut.settings`.
- `LaserCut.sub_layers` items no longer have the top-level `speed`,
  `max_power` and `z_offset` fields; these are now in each item's `params`.

### Clarified

- Units: positions and the `/api/project` `workspace` are always in mm;
  MillMage operation `settings` are always mm and mm/s. LightBurn cut values
  and the MillMage `tool` block use display units, read from `units` and
  `distance_units`. `/api/project` `units.distance` is a translated UI label
  for display only, not for conversion.
- `GET /api/status` answers with `connected: false` rather than failing when
  no machine is attached.
- `connected` reports whether a device link is open at that moment, not
  whether the laser is available. Ruida and some other non-GCode controllers
  open the link just in time and close it afterwards, so `connected` is
  `false` at rest for a healthy machine and toggles around activity. How long
  a link is held open varies by controller and by how the device is
  connected. It is not a presence or health check
  (`GET /api/status`, the `connection` event, `docs/api-reference.md`).
- `POST /api/file/open` is served by the application's own API surface only.
- The **Show Secret…** button appears only while network access is enabled,
  and the dialog is **Manage API Security** (`docs/authentication.md`).
- Connection refused and `401` mean different things; the authentication
  failure table now distinguishes them. The API reference's auth convention
  had kept listing an off-machine request as a `401` cause — verified against
  a running instance: with network access off the connection is refused at the
  TCP layer and no HTTP response is produced.
- `profile` on a LightBurn cut entry implies a `params.galvo` / `params.gantry`
  block only on `kind: "normal"` entries. Image cuts carry a `profile` too but
  never a machine block, so the previous wording was wrong for half a default
  63-entry list (`docs/cut-settings.md`, `docs/api-reference.md`,
  `GET /api/cuts`, `LaserCut.profile`).
- `JobState.progress` is optional — absent while idle and on controllers that
  can't report progress.
- On Ruida controllers `JobState.state` is always `idle` and `progress` is
  never present — while the job file is sent and while the machine cuts. The
  controller runs the job on its own once it has the file, and the application
  doesn't track it. The previous wording said Ruida reported file-transfer
  progress; that never reaches the API (`JobState`, `docs/api-reference.md`).
- `Position` omits any axis the controller doesn't report.
- `GET /api/project` returns only `filename`, `modified` and `shape_count`
  when no project is loaded.
- `GET /api/cuts` on LightBurn is a fixed-size list (30 cut layers, 2 tool
  layers, 1 internal cut, 30 image cuts); on MillMage it is the operation list
  in order.
- `GET /api/events` opens with a `:connected` comment; "on change" events
  aren't replayed to new subscribers, so poll once after connecting. The event
  table now names each event's `data` schema. A `401` has an empty body.
- `POST /api/file/open` reports its result through the `file_imported` event.
- That result is reliable only for native project files (`.lbrn` / `.lbrn2`,
  `.mage`). Opening a template or any other format — SVG, DXF, images —
  reports `success: false` even when the file opened correctly, verified
  against a running instance. Confirm those opens with `GET /api/project`
  instead (`POST /api/file/open`, `docs/uploading.md`,
  `docs/api-reference.md`).

### Documentation

- New cut settings guide (`docs/cut-settings.md`).
- Capabilities, API reference, overview, README, getting started and
  uploading guides updated for `project_write`, units and event behaviour.

### Safety & policy

- Clarified operator responsibility for reviewing and verifying API-modified
  job settings and operational parameters before machine operation
  (`SAFETY.md`, `API-EULA.md`, `POLICY.md`, `docs/overview.md`).
- Renamed the README's scope section to Intended Use and linked safety guidance.
- Expanded responsible-disclosure coverage for unauthorized access, capability
  bypasses/escalation, secret or token exposure, and unexpected parameter changes
  (`DISCLOSURE.md`).
- Named a reporting channel for documentation feedback, which the policy
  invited without saying where to send it. Ordinary documentation errors,
  ambiguities and API questions go to repository issues; security concerns and
  documentation errors affecting safe machine operation stay private
  (`README.md`, `POLICY.md`, `DISCLOSURE.md`).
- Simplified the examples' GPL-3.0 licensing explanation without changing the
  MIT default or per-subdirectory licenses (`examples/README.md`).

### Examples

- Inkscape extensions: read the `/api/project` workspace size as mm. They
  previously converted it from the display units, which produced a workspace
  25.4× too large when LightBurn / MillMage was set to inches.

## Initial public release (pre-stable)

First public release of the API specification and documentation, published as
specification `1.0.0` before the API was declared stable. It is not API
version 1.0, which is the LightBurn 2.2.01 contract above.

### Specification

- Published the OpenAPI specification (`docs/openapi.yaml`) covering the
  `state`, `project`, and `upload` capabilities.
- Added a rendered API reference viewer (`docs/index.html`, Redoc).

### Documentation

- API overview and conceptual model (`docs/overview.md`).
- Getting started guide — pairing, token derivation, first call
  (`docs/getting-started.md`).
- Authentication reference — pairing and the HMAC-SHA256 token scheme
  (`docs/authentication.md`).
- Capabilities reference — scopes and the endpoints each grants
  (`docs/capabilities.md`).
- File upload and placement guide (`docs/uploading.md`).
- Human-readable API reference index (`docs/api-reference.md`).
- Versioning model (`docs/versioning.md`), at the time a plan; it took effect
  with API 1.0.
- Deprecation policy (`docs/deprecations.md`). No deprecations at this time.

### Legal & policy

- API End User License Agreement (`API-EULA.md`).
- Project policy, goals, and support boundaries (`POLICY.md`).
- Safety guidance (`SAFETY.md`).
- Security reporting policy (`SECURITY.md`).
- Responsible disclosure process (`DISCLOSURE.md`).
- Certification and compatibility-claims policy (`CERTIFICATION.md`).
- Copyright, ownership, and licensing notice (`NOTICE.md`).

### Examples

- FreeCAD workbench reference client — generate gear profiles and send them
  (`examples/spurline/`, GPL-3.0).
- Inkscape extensions reference client — draw the workspace, de-duplicate
  shared edges, size the document, and send drawings (`examples/inkscape/`,
  GPL-3.0).
- Examples licensing: MIT by default, with per-subdirectory licenses where a
  LICENSE file is present (`examples/README.md`).
