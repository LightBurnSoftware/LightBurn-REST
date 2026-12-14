# Shapes

The API can list the shapes of the current page and export them as SVG with
the `project` [capability](capabilities.md), and move, copy and delete them
with `project_write`.

| Endpoint | Capability | Behavior |
|----------|------------|----------|
| `GET /api/shapes` | `project` | The top-level shapes of the current page, in drawing order |
| `GET /api/shapes/{id}` | `project` | One top-level shape; a group comes with its children |
| `POST /api/shapes/export` | `project` | Shapes as one SVG document; changes nothing |
| `POST /api/shapes/move` | `project_write` | Move shapes by an offset or to a point |
| `POST /api/shapes/copy` | `project_write` | Copy shapes, optionally placing the copies |
| `POST /api/shapes/delete` | `project_write` | Delete shapes |

```json
{ "application_name": "My Tool", "capabilities": ["project", "project_write"] }
```

## Shape ids

Every shape has an `id`, a positive integer. It lasts while the project is
open:

- undo and redo keep it, so a deleted shape that comes back with undo has its
  old id;
- a copy gets a new one;
- ids are not saved: reopening the project, or opening another, gives new ones.

An upload tells you the ids of the shapes it added: its `file_imported` event
on `GET /api/events` carries `shape_ids`, the new top-level shapes (see
[Uploading](uploading.md#knowing-when-the-import-finished)). An import kept as a
group (`X-Group-Shapes`) gives one id, the group's.

## Coordinates

Machines have their origin in different corners, and LightBurn draws the
workspace mirrored to match: with the origin at the front right, the X ruler
starts at the right edge and grows to the left. The shape endpoints therefore
offer two coordinate frames, both in mm. Choose one per request with
`coordinates`: a query parameter on the `GET` endpoints, a body field on the
`POST` ones.

| `coordinates` | 0,0 | x grows | y grows | Matches |
|---------------|-----|---------|---------|---------|
| `workspace` (default) | The machine origin (LightBurn) or the project origin (MillMage) | Away from the machine origin (LightBurn); to the right (MillMage) | Away from the machine origin (LightBurn); upward (MillMage) | The rulers, and the X and Y fields in the application's toolbar |
| `screen` | The bottom-left corner of the workspace as drawn | To the right | Upward | What the user sees, whatever corner the origin is in |

- `bounds`, `x`/`y` and `dx`/`dy` all use the request's frame. In `screen`, a
  negative `dx` always moves shapes left on screen. In `workspace` on a
  front-right machine, it moves them right.
- Corner names (`origin`) always mean the corner the user sees, in both frames,
  as the 9-point anchor beside the toolbar's X and Y fields does: `top-left` is
  the top-left on screen.
- Every list and every move or copy answer carries `coordinates` and `axes`.
  `axes` says which way each number grows on screen, for example
  `{"x": "left", "y": "up"}` in `workspace` on a front-right machine. In
  `screen`, it is always right and up.

On a machine with its origin at the front left, LightBurn's default, the two
frames give the same numbers. On MillMage they differ by the project origin.

Use `screen` when you act on what a user says ("move it left", "put it in the
top corner"). Use `workspace` when you work with the numbers the user reads in
the application, or that a job file uses.

## Reading shapes

`GET /api/shapes` returns the current page:

```json
{
  "page": 1,
  "page_count": 1,
  "total": 2,
  "offset": 0,
  "coordinates": "workspace",
  "axes": { "x": "right", "y": "up" },
  "shapes": [
    { "id": 2, "type": "rect", "layer_index": 0,
      "bounds": { "x": 10, "y": 10, "width": 40, "height": 25 },
      "locked": false, "hidden": false, "selected": false },
    { "id": 6, "type": "group", "layer_index": null, "child_count": 2,
      "bounds": { "x": 185, "y": 85, "width": 60, "height": 30 },
      "locked": false, "hidden": false, "selected": true }
  ]
}
```

- `bounds` are in mm, whatever the display units, in the frame you asked for
  (`?coordinates=screen`, or `workspace` by default). `x` and `y` are the
  corner with the lowest values in that frame; in `screen` that is the
  bottom-left corner as seen.
- `name` appears when the shape has one, set in the Layers & Objects dock.
- `in_array` appears, true, when the shape belongs to a virtual array.
- `offset` and `limit` (1 to 1000, default 500) page through a large project.

`GET /api/shapes/{id}` returns one shape. For a group, `children` lists its
contents, nested in full. Children have ids too, but they can only be read
this way: the write endpoints take top-level shapes only.

## Exporting shapes

The list gives each shape's place and size, not its outline. For the outline,
`POST /api/shapes/export` returns shapes as one SVG document, as **File →
Export** writes it:

```json
{ "ids": [2, 6], "coordinates": "screen" }
```

```json
{
  "ids": [2, 6],
  "bounds": { "x": 10, "y": 10, "width": 235, "height": 105 },
  "coordinates": "screen",
  "axes": { "x": "right", "y": "up" },
  "svg": "<?xml version=\"1.0\" standalone=\"no\"?>\n<svg ...>...</svg>\n"
}
```

- The SVG is in mm and looks as the shapes do on screen. Text comes as
  outlines, images are embedded as PNG, and a group comes with its contents.
- Each shape is drawn in its layer's color, stroked, or filled on a fill
  layer. An upload maps those colors back to the same layers.
- Variable text shows the values it would output, as in a File → Export.
- `bounds` is the shapes' combined box, in the frame `coordinates` names.
- Nothing in the project changes.

To change a shape's outline, export it, edit the SVG, and upload the result
in its place: with `X-Coordinates: screen`, set `X-Position-X` and
`X-Position-Y` to the exported `bounds.x` and `bounds.y` and `X-Origin` to
`bottom-left` (see [Uploading](uploading.md)). Then delete the original. The
same works for part of a group: export the group, change the part, upload the
result and delete the old group.

## Changing shapes

The three write endpoints take a JSON body with `ids`, a non-empty array of
top-level shapes on the current page.

### Placement

Move and copy place the shapes in one of two ways:

| Fields | Effect |
|--------|--------|
| `dx`, `dy` | Move by that offset, in mm, along the frame's axes |
| `x`, `y`, `origin` | Put the shapes' combined bounding box at that point of the frame, in mm, with `origin` naming which point of the box lands there |

`origin` is one of `top-left`, `top-center`, `top-right`, `middle-left`,
`center`, `middle-right`, `bottom-left`, `bottom-center`, `bottom-right`, as
for [uploads](uploading.md); the default is `center`. It names the corner as
the user sees it, in either frame. Give one pair, both numbers, not both
pairs; `origin` goes only with `x` and `y`. `coordinates` picks the frame, as
above.

```json
{ "ids": [2, 6], "x": 0, "y": 0, "origin": "bottom-left", "coordinates": "screen" }
```

This puts the bottom-left corner of shapes 2 and 6, as seen, at the bottom-left
corner of the workspace, wherever the machine's origin is.

Move needs a placement. Copy without one leaves the copies on the originals,
as Edit > Duplicate does.

### Groups

Only top-level shapes can be moved, copied or deleted. To change part of a
group, export the group, upload an edited copy and delete the old group (see
[Exporting shapes](#exporting-shapes)).

### How a change is applied

- **All or nothing.** Every id is checked first. If one is unknown, inside a
  group, on another page, or refused for one of the reasons below, nothing
  changes.
- **One undo step per request**, however many shapes it names: "Move
  selection", "Duplicate selection" or "Delete selection" in the application.
- **Locked shapes** can't be moved or deleted. They can be copied; the copies
  are unlocked, as in the application.
- **Text on a path** moves with its path: move the path instead. It can be
  copied without a placement.
- **Not while editing.** While the user is dragging or editing on the canvas,
  the request fails with `409`. Retry when they are done.

### Responses

| Status | Meaning |
|--------|---------|
| `200` | Move and copy: `{"shapes": [...], "coordinates": ..., "axes": {...}}`, the moved shapes or the copies, in the request's frame. Delete: `{"deleted": [ids]}` |
| `400` | Invalid body or `coordinates`, or an id inside a group (the message names the group) |
| `401` | Authorization failure, including a token without `project_write` |
| `404` | An id is unknown or on another page; the message says which |
| `409` | A locked shape, text on a path, or an edit in progress in the application |

See [`openapi.yaml`](openapi.yaml) for the full request and response schemas.
