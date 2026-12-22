# CLI operation details

## Prefer Source APIs

The `Source` API family is the fast path for reading and writing project data.
It addresses data by project/schematic/page identity, does **not** depend on
which page is currently open, does not render the canvas, and is noticeably
faster than the canvas (`SCH_Primitive*` / `PCB_Primitive*`) APIs.

Public Source classes in current builds (verify with
`easyeda-pro doc api --search Source` and inspect each class):

| Class | `callPath` (runtime object) | Typical use |
| --- | --- | --- |
| `SCH_SourceDocument` | `sch_SourceDocument` | Function groups, `getPersistState`, `waitForPersistReady` |
| `SCH_SourcePrimitiveComponent` | `sch_SourcePrimitiveComponent` | `add`, `addNetFlag`, `update`, `updateAttribute`, `replace`, `remove`, `removeNetFlag`, `get` |
| `SCH_SourcePrimitiveWire` | `sch_SourcePrimitiveWire` | `add`, `remove`, `removePinWires` |
| `SCH_SourcePrimitiveAttribute` | `sch_SourcePrimitiveAttribute` | `addNetLabel`, `updateNetLabel`, `removeNetLabel` (net labels live here, not in the text class) |
| `SCH_SourcePin` | `sch_SourcePin` | `getGeometry`, `setNoConnect` |

Also present as geometry helpers: `SCH_SourcePrimitiveArc`,
`SCH_SourcePrimitiveCircle`, `SCH_SourcePrimitivePolygon`,
`SCH_SourcePrimitiveRectangle`, `SCH_SourcePrimitiveText`. Verify each class's
`callPath` with `doc api --class-name <Class>` rather than assuming a pattern.

> **PCB / DMT source is alpha.** `PCB_SourcePrimitiveComponent`,
> `DMT_SourceProject`, `DMT_SourceSchematic`, `DMT_SourcePcb`, `DMT_SourceBoard`
> and `SCH_SourceDrc` exist at runtime in current builds, but their methods may
> be marked alpha and therefore absent from `doc api` (“存在，但没有任何方法下
> 发到 help”). `PCB_SourceDocument` does not exist in the `eda` namespace.
> Probe any such class at runtime if the user explicitly needs it; otherwise
> use the stable `PCB_Primitive*` canvas APIs. Never assume a PCB/DMT source
> class is available just because the schematic one is.

### Addressing

Source methods have no implicit “current page”. Every call must carry the full
identity triple:

```javascript
const projectId = (await eda.dmt_Project.getCurrentProjectInfo()).uuid;
const schematic = (await eda.dmt_Schematic.getAllSchematicsInfo())[0];
const page = schematic.page[0];

const identity = {
  projectId,
  schematicName: schematic.name,  // unique inside the project
  pageName: page.name             // unique inside its schematic
};
```

- `schematicName` is unique inside the project; `pageName` is unique inside its
  schematic. The combination is globally unique.
- The project must be open in a session, but the target page need not be the
  active tab.
- Read names from `DMT_Schematic.getAllSchematicsInfo()` /
  `getAllSchematicPagesInfo()`; do not guess them.

### Writing: await the call, then the right barrier

A Source write returns when the change enters the persistence queue, **not**
when it reaches disk or when the read model refreshes.

```javascript
const identity = { projectId, schematicName, pageName };

const res = await eda.sch_SourcePrimitiveWire.add({
  ...identity,
  line: [[0, 0], [100, 0]],   // exact shape: doc api --class-name ISCH_SourcePrimitiveWireAddOptions
  net: 'GND'
});
if (!res.ok) throw new Error(`${res.error.code}: ${res.error.message}`);

// Disk freshness (folder .eprj3 projects; cloud projects return notApplicable)
const persisted = await eda.sch_SourceDocument.waitForPersistReady({ projectId });
if (!persisted.ok) throw new Error(`persist: ${persisted.error.code}`);

// Canvas/read-model freshness (netlist, DRC, region queries, ratlines)
await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 });
```

The two barriers are independent — pick the one your next step depends on:

| Need | Call | Notes |
| --- | --- | --- |
| Disk file is current (close project, switch session, hand off, another process reads the `.eprj3`) | `SCH_SourceDocument.waitForPersistReady({ projectId, docIds?, timeoutMs? })` | Folder (`.eprj3`) projects only; cloud returns `{ notApplicable: true }`, which is success. `timeoutMs` default `30000`, max `120000`. Errors: `PERSIST_TIMEOUT` (retry with a longer timeout), `PERSIST_FAILED` (real failure), `INTERNAL_ERROR` |
| Canvas/read model is current (netlist, DRC, region queries, ratlines) | `SCH_Document.waitForAllDocsConsistent({ timeoutMs? })` | Default `60000`. Only available while the **schematic editor is active**; otherwise it returns `ok:false, timeout:false` with zero duration (unavailable, not a timeout). Await the write first |
| Project tree is current (after create/rename/delete/move) | `DMT_Project.waitForReady(projectUuid?, timeoutMs?)` | Default `60000`; pass the target project UUID during project switches. Returns `false` on timeout or if the project is no longer current |
| A canvas document is loaded | `DMT_EditorControl.waitForDocumentReady(documentUuidOrTabId, timeoutMs?)` | For canvas work after opening a document; lazy tabs do not load until activated |

Quick checks:

- `SCH_SourceDocument.getPersistState({ projectId })` — fast snapshot; “still
  persisting” when `pendingDocs` is non-empty **or** `pendingManifest` is true.
- Right after a Source write, use the Source `get` / `getGeometry` methods to
  verify the data. Netlist/DRC/region reads usually need about 1 second or
  `waitForAllDocsConsistent`; an immediately-read old snapshot does not mean the
  write failed.
- Source writes are literal: they do not snap, merge, or clean up existing
  geometry. Wire endpoints must match exactly to connect, a wire merely passing
  over a pin does not connect it, crossings are not connected by default, and
  wire segments must be horizontal or vertical. Read the method remarks before
  drawing.
- `SCH_SourcePin.getGeometry()` returns all pins' `side`, `length`, `direction`
  and `bodyBBox` (with rotation/mirror already applied); use it to derive
  correct lead wires and avoid adjacent-pin geometry collisions.
- Do not pass internal component keys (`Symbol`, `Device`, `Footprint`,
  `Unique ID`, and similar) inside `properties`; they are rejected. Read the
  option type and remarks with `doc api`.

### Source API version gates

Query the installed version first; use Source features only when present:

| Feature | Added |
| --- | --- |
| `DMT_Project.waitForReady`, `DMT_EditorControl.waitForDocumentReady` | v4.1.79 |
| Schematic `SCH_Source*` create/update APIs | v4.1.83 |
| `SCH_SourcePin.getGeometry` | v4.1.91 |
| `SCH_SourceDocument.waitForPersistReady` / `getPersistState` | v4.1.106 |
| `SCH_Document.waitForAllDocsConsistent` | v4.1.118 |

If a wait barrier is missing on an older client, fall back to the canvas API
and verify artifacts explicitly; do not silently read stale data.

## Core principle: discover first, then act

**Never assume commands or APIs from memory or from this document.** This skill
may be older than the installed client. Whenever help output conflicts with
memory, this file, or any other document, trust the installed version's help
output.

### 1. List all commands

```bash
easyeda-pro --help        # or the executable returned by the detector
```

The help header prints the exact product name and version — record it, because
later conclusions apply only to that version. The command list is the
authoritative set of available commands. Current builds also expose:

- `mode query|switch` — run mode (offline / half_offline / online);
- `format validate --file <path>` — validate a generated `.esch2` / `.epcb2` /
  `.epan2` source stream before opening or saving it;
- `functions --session <id>` — list extensions known to the session;
- `doc api`, `doc external`, `doc format` — API and file-format reference.

### 2. Find a command by keyword

```bash
easyeda-pro --search <keyword>
```

Use **English** keywords (for example `netlist`, `bom`, `gerber`,
`screenshot`, `session`). For the editor API and design format, use
`easyeda-pro doc api --search <keyword>` and
`easyeda-pro doc format --search <keyword>` (see below).

### 3. Read a command's usage

```bash
easyeda-pro <command> --help
easyeda-pro <command> <subcommand> --help
```

Read it before running anything; do not guess option names or argument shapes.
If a value requires a user decision (project name, target path, what to export),
ask the user instead of inventing one.

## Discover the editor API and file format: the `doc` command family

The CLI serves the editor's reference documentation, so no memorized API
knowledge is needed. It uses progressive disclosure:

```bash
easyeda-pro doc api                                   # list classes and types
easyeda-pro doc api --search createBoard              # find classes/methods by keyword
easyeda-pro doc api --class-name DMT_Project          # methods + callPath
easyeda-pro doc api --class-name DMT_Project --method-name createProject
easyeda-pro doc api --class-name EPCB_LayerId         # enum values
easyeda-pro doc format                                # list format types
easyeda-pro doc format --search stroke                # find format types by keyword
easyeda-pro doc format --class-name TMSchComponent    # design-file field definitions
```

- `callPath` maps a class to the runtime object: class `DMT_Project` is called
  as `eda.dmt_Project`; class `SCH_SourcePrimitiveWire` is called as
  `eda.sch_SourcePrimitiveWire`.
- Method entries include a runnable `example` where available; prefer it over
  guessing. Some methods (for example `DMT_Project.getCurrentProjectInfo` and
  `SCH_ManufactureData.getPngFile`) have no example — fall back to the signature
  and `returns`.
- Interfaces, enums, and types share the same `--class-name` entry: interfaces
  return `fields`, enums return `values` (the `writeAs` column is the code
  spelling).
- Class prefixes group domains: `DMT_` (projects / boards / editor), `SCH_`,
  `PCB_`, `LIB_`, `SYS_`, `E*_` (enums), and `Source` classes
  (`SCH_Source*`).
- `doc external` queries extension-injected APIs under the `external` global;
  it requires a session. `doc external` is the right place to discover APIs
  registered by third-party extensions.
- `doc api --search <keyword>` and `doc format --search <keyword>` find classes,
  methods and types by name or doc text. Results include `name`, `comment`,
  `visibility` and `matchedMethods`; open the exact entry with `--class-name` /
  `--method-name`. Search is mutually exclusive with the narrowing flags.
- `doc external --session <id>` explores extension-injected API and requires a
  live session.
- Start with `easyeda-pro doc --help`, then follow the subcommand help level by
  level. **Read the relevant signature or format type before writing code that
  uses it**; re-check after the client is upgraded.

### Design-file format is version-bound

Online documentation, community posts, and examples in this skill can be older
than the installed client. Always query the installed client before reading or
writing project files:

```bash
easyeda-pro doc format                          # list available format types
easyeda-pro doc format --class-name TMSchComponent
easyeda-pro doc format --class-name TSchAttr
easyeda-pro doc format --class-name TWire
```

- The installed version's `doc format` output is the authority; ignore field
  lists copied from online docs or from this skill.
- Read every field's name, type, and `required` flag before writing a record.
- Re-query after a client update; fields can be added, removed, or renamed.
- After generating or editing a complete `.esch2` / `.epcb2` / `.epan2` source
  file, run `easyeda-pro format validate --file <path>` before opening or
  saving it. The validator expects a **DOCHEAD record stream** (whole-file /
  whole-project export), not a `.eprj3` folder manifest. Inspect the nested
  `value.ok`, `value.summary`, and `value.problems`: the top-level `ok` can stay
  `true` while `value.ok` is `false` when ERRORs remain. Use `--lenient` only
  for legacy editor files and `--max-problems` to limit the report.

## Sessions, invocation and MCP

### Sessions

| Command | Notes |
| --- | --- |
| `open [--path <project>] [--headless true\|false]` | Opens a window and returns `value.sessionId`, `renderId`, `path`, `headless`. `--path` accepts `.eprj`, `.eprj2`, `.eprj3`, `.elib`. Without `--path` it opens a bare editor; `--headless true` hides the window |
| `session list` | Shows every session with `origin` (`cli`/`user`), project `path`, and `title`; do not rely on a `status` field |
| `session close --session <id> --destroy` | Closes the session and its window. **Always pass `--destroy`** for sessions your script created — without it a visible CLI-opened window stays open and keeps a renderer alive |
| `session abort --session <id>` | Last resort for a stuck session; unsaved edits are lost. Never use it on a user-opened window without asking |
| `stop` | Gracefully stops the local service. Use only when the user explicitly asks; never as routine cleanup |
| `activate [--new-window true\|false]` | Brings the server window up and focuses it; `--new-window true` opens a new editor window instead |

- One editor window equals one session. Sessions with `origin:user` belong to
  the user; do not close or abort them.
- `.eprj3` folder projects opened with `--path` stay in two-way sync with the
  editor.
- Close every session you created before finishing so windows do not pile up.

### `invoke` essentials

```bash
"<executable>" invoke --session <session-id> \
  --args '{"key":"value"}' \
  --code-file tmp/operation.js
```

| Item | Rule |
| --- | --- |
| `--session` | Required; the session ID returned by `open` or `session list` |
| `--code` | Source snippet: an **async function body**; use `return` and `await`; the return value is serialized to JSON. The OS command-line limit is about 32 KB on Windows (`ENAMETOOLONG` before the CLI starts) — do not inline large code |
| `--code-file` | Read source from a file (or `-` for stdin). **Use this for large or generated code** instead of `--code "$(cat ...)"` |
| `--fn` | Function name; default `run` |
| `--args` | JSON **object** exposed inside the code as `__CLI__.args`. Non-objects are rejected; omit it to leave `__CLI__.args` undefined |
| `--timeout` | Invocation budget in ms: integer `1-86400000`, default `60000`. On expiry the CLI returns `REQUEST_TIMEOUT` but **does not interrupt the code**; its late result is discarded. Check `error.cause.executionState`. It cannot override `PCB_Document.autoRouting()`'s fixed 900-second cap |
| `ok:true` | For `invoke` this means the code ran, **not** that the operation succeeded. Inspect the returned `value`; throw inside the code on business failure |

- The CLI defaults to the editor extension identity with full permissions; no
  extension-id flag is needed.
- After `save()` or opening a document, do not rely on a fixed sleep. Use
  `SCH_Document.waitForAllDocsConsistent()`,
  `DMT_EditorControl.waitForDocumentReady(tabId)`, and the Source wait APIs
  before reading results.
- Use forward slashes in every path passed into JavaScript.
- To return a `File`/`Blob` through JSON, convert it first:

```javascript
const b64 = await new Promise((resolve) => {
  const reader = new FileReader();
  reader.onload = () => resolve(String(reader.result).split(',')[1] || '');
  reader.readAsDataURL(blob);
});
```

### MCP server mode

The CLI can also run as an MCP server for agents that prefer tools over shell
commands:

```bash
easyeda-pro --mcp stdio                          # local agents (Claude Code, Cursor, ...)
easyeda-pro --mcp http --port 3030 --token <t>   # remote/browser agents
```

Confirm the current syntax with `easyeda-pro --mcp --help`.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Command not found / not on `PATH` | Re-run the detector; use the absolute `executable` path, or add `installDir` to `PATH` |
| `doctor` returns `connected:false` or times out | The editor is not running; ask the user to open the client, or start a session with the CLI's open command |
| `doctor` returns `versionMatch:false` | The CLI and bridge versions disagree; ask the user to restart the editor, and upgrade the client if it persists |
| Detector reports `ambiguous:true` | Both mainland and international editions exist; ask the user which one to drive and never mix them |
| `invoke` returns `ok:true` but the expected result is missing | `ok` only means the code ran. Inspect `value`, check the session ID, and confirm a project/document is open |
| Source write returns `ok:true` but the next read is stale | The write is queued, not visible yet. For disk reads call `waitForPersistReady`; for netlist/DRC/region reads call `waitForAllDocsConsistent`; or re-read through Source `get`/`getGeometry` |
| `waitForPersistReady` returns `PERSIST_TIMEOUT` | The queue did not drain; retry with a larger `timeoutMs` (max `120000`). `PERSIST_FAILED` is a real failure and usually will not succeed on retry |
| `waitForAllDocsConsistent` returns `ok:false, timeout:false` with zero duration | The schematic editor is not active; activate/open the schematic, or read through Source APIs instead |
| Source call fails with `PARAM_INVALID` | A reserved key is present (for example `Symbol`, `Device`, `Footprint`, `Unique ID` in `properties`), or an argument shape is wrong. Re-read `doc api --class-name <options-type>` |
| A file write is rejected or invisible | The path is outside the allowed roots. Query `SYS_FileSystem.getProjectsPaths()` and write under `projects/<project>/` |
| `invoke` times out | Raise `--timeout` (integer `1-86400000` ms) and split large operations into batches. The code is **not** interrupted on timeout; check `error.cause.executionState` and avoid re-running side effects blindly |
| Long PCB autorouting times out or leaves 0/0 primitives | `PCB_Document.autoRouting()` blocks and has a fixed 900-second cap that `--timeout` cannot override. Use the `PCB_Document.startAutoRouting` job model and poll `getAutoJobStatus` instead |
| `--code` fails with `ENAMETOOLONG` | The command line is too long; move the source to a file and use `--code-file` |
| File-format fields do not match an example | Online docs and this skill may be stale; query `easyeda-pro doc format --class-name <type>` and re-check the `required` fields |
| `format validate` reports ERROR | Validation is nested: top-level `ok` may stay `true` while `value.ok:false`. Inspect `value.ok` / `value.summary` / `value.problems`, fix the record, line, field and hint, then re-run before opening/saving. Use `--lenient` only for legacy files |
| PowerShell stdout is empty | Use bash instead, or pipe through `\| Out-String` in PowerShell |
| macOS app will not open / Linux AppImage will not execute | macOS: the user must approve it in Finder on first launch; AppImage: it needs `chmod +x` and FUSE support — let the user handle it |
| WSL detects only the Windows client | Prefer running the CLI on the Windows side or in Git Bash so it can reliably reach the desktop editor window |
| `mode switch` refuses a target | ONLINE mode is fixed: it can be neither a target nor switched away from. Only `offline` and `half_offline` are switchable |
| Help output differs from this document | Trust the local `--help`; this skill targets v4.1.70+ and Source APIs from v4.1.83+ |

<!-- Modified for im-hxd/pcb_cli_skill. See NOTICE.md for upstream credits and changes. -->
