---
name: easyeda-cli
description: >-
  Drive EasyEDA Pro (overseas edition; mainland: JLCEDA Pro / 嘉立创EDA专业版)
  through its built-in CLI. Use when asked to operate the editor from a
  terminal or script: detect the installed client (Windows, macOS or Linux),
  read/write schematic data through the fast, async Source APIs (PCB source is
  alpha) and await completion before reading derived results, create or modify
  .eprj3 projects, export netlist/BOM/Gerber/STEP/screenshot, or query the
  editor API and design-file format via the `doc` command family.
  Trigger on: "easyeda-pro", "lceda-pro", "EasyEDA CLI", "EDA CLI",
  "命令行操作嘉立创EDA", "命令行驱动EDA", "CLI", "Source API".
  This skill may lag behind API changes; always confirm current usage via the
  installed client's `--help` and `doc` output.
  Scope: THIS skill = driving the editor via the CLI executable.
  In-editor JS / extension development / WebSocket bridge → easyeda-api skill;
  offline .eprj3 construction without the client → easyeda-eprj3 skill;
  generating EasyEDA format data → easyeda-format skill.
---

# EasyEDA Pro CLI (Command-Line Client)

**默认精简。** 查询、导出、诊断和文档维护不触发电路评审。设计写入核对实际变化和本阶段验收项，常规改动复用未变依据，电源或接口变化做专项核算，高压、大电流、高速与精密模拟等关键路径做深度检查。只在用户要求时做全面评审。精简不省安装识别、权限、目标确认、等待、结果回读和会话清理。

This skill teaches an AI agent to drive the EasyEDA Pro desktop client through
its built-in command-line client. **Command names, options, and APIs change
between client versions.** The authoritative source is always the `--help`
output and the built-in `doc` command family of the installed version — never
memory, this file, or third-party documentation.

These instructions target the **international edition (`easyeda-pro`)** first,
because they are written for overseas use. The mainland edition (`lceda-pro`,
JLCEDA Pro / 嘉立创EDA专业版) exposes the same CLI, API, and file format; where an
example says `easyeda-pro`, substitute `lceda-pro` when that is what the
detector found.

> **Declaration: this skill may lag behind the API.**
> The CLI and the editor API evolve continuously. This document is a workflow
> guide, not an API reference. Before using any command, option, API method,
> enum, or design-file field, query the installed client itself:
>
> - `easyeda-pro --help` and `easyeda-pro <command> --help`
> - `easyeda-pro doc api ...` and `easyeda-pro doc format ...`
> - `easyeda-pro doctor` and `easyeda-pro mode query`
>
> If this document conflicts with the installed version's help or `doc` output,
> **the installed output wins**. Treat every example here as an illustration,
> not as a stable API contract. Never copy a signature from this file without
> re-checking it against the running client.
>
> **Design-file formats are version-bound too.** Online documentation and
> examples in this skill may lag behind releases. Before reading or writing
> `.esch2` / `.epcb2` / `.epan2` records, query the installed client with
> `easyeda-pro doc format --class-name <type>`; that output is the only
> authority.

## Detect the installation (required before using the editor CLI)

For documentation-only tasks, skip installation checks and editor operations. Before the first editor operation in a conversation, run the detector below
even if the editor is connected. It automatically checks the skill's upstream
base against https://github.com/easyeda/easyeda-cli-skill on GitHub (main).
Read `skillUpdate` separately from the editor's `version`:

- `update_available`: mention the available skill update once, with the short
  base and latest commits and a link to the repository. Continue the task.
- `current`: the installed upstream base is current. `already_checked`:
  skip any further notification or request in this session.
- `unknown`: report briefly that the check was inconclusive and continue
  local detection. Never infer that the skill is current from a failed check.

The optional checker uses Python 3 and stores a session marker in the temp
directory. If there is no Codex session ID or thread ID, use the skip flag
on subsequent detector runs. Also skip the check when the user requests no
network access. Check only, never auto-install. When the user requests a
skill upgrade, preserve the update checker and the schematic layout defaults
below, and set BASE in
`scripts/check-skill-update.py` to the full commit actually installed.

Do not assume the installation path (never hardcode `C:\Program Files\...`),
and do not assume the command is on `PATH`. First run the read-only detector
shipped with this skill:

```bash
# macOS, Linux, Git Bash / WSL / MSYS2
bash <skill-dir>/scripts/detect-easyeda-cli.sh
```

```powershell
# Windows (preferred). Add -Doctor for the editor bridge.
powershell -NoProfile -ExecutionPolicy Bypass -File "<skill-dir>\scripts\detect-easyeda-cli.ps1"
```

`<skill-dir>` is the directory containing `SKILL.md`. The default install
location is `~/.claude/skills/easyeda-cli` (Windows:
`C:\Users\<user>\.claude\skills\easyeda-cli`).

The detector leaves the editor and project untouched. It prints JSON by default; add `--text`
for a human-readable summary. Options:

| Option | Purpose |
| --- | --- |
| `--text` | Human-readable summary (JSON is the default) |
| `--no-probe` | Do not run `--help`; rely on paths and the `version` file only |
| `--doctor` / PowerShell `-Doctor` | Also run `doctor` to probe the running editor bridge |
| `--skip-skill-check` / PowerShell `-SkipSkillCheck` | Skip the GitHub check |
| `--timeout <seconds>` | Per-probe timeout; default 20 |

### Result fields

| Field | Meaning |
| --- | --- |
| `ok` | Whether an installation was found; never pretend the CLI is usable when `false` |
| `distribution` | `easyeda-pro` (international) or `lceda-pro` (mainland China) |
| `edition` | `international` / `mainland` |
| `product` | Product name: `EasyEDA Pro` / `JLCEDA Pro` |
| `installDir` | Installation directory (forward slashes; safe for path joins) |
| `executable` | Full path to the directly executable binary |
| `command` | Command name (`easyeda-pro` / `lceda-pro`) |
| `onPath` | Whether that executable is on `PATH` |
| `version` | Client version parsed from the `--help` header |
| `buildId` | Build id from the installation's `version` file, if present |
| `cliCapable` / `probed` | Whether the CLI works / whether probing ran; `null` means not probed |
| `ambiguous` | Whether both editions are installed |
| `selectedReason` | Why this installation was selected |
| `installations` | All installations found (possibly multiple versions/editions) |
| `warnings` | Warnings that must be read and respected |
| `doctor` | Present only with `--doctor`: bridge connection, endpoint, bridgeVersion |

### Decision rules

1. `ok:false` → stop. Ask the user to install the **desktop client v4.1.70+**
   (international edition: easyeda.com; mainland edition: lceda.cn).
   **Never download or install the client yourself.**
2. `ok:true` → record `distribution`, `installDir`, `executable`, and `version`.
   - `onPath:true`: use `command` directly (for example, `easyeda-pro`).
   - `onPath:false`: use the quoted absolute path, for example
     `"C:/Program Files/easyeda-pro/easyeda-pro.exe" --help`.
   - Examples in this skill use `easyeda-pro`; when the detector reports
     `lceda-pro`, substitute that name verbatim.
3. `ambiguous:true` → both editions are installed. Tell the user which two were
   found and **ask which one to drive**; never mix sessions from different
   editions.
4. `version` below `4.1.70` → the CLI is not supported; ask the user to upgrade
   before continuing. Source APIs and their wait barriers have higher gates —
   see “Source API version gates” below.
5. `warnings` is non-empty → read every warning and comply; do not ignore
   “not on PATH”, “outdated version”, and similar messages.
6. Re-run the detector at the start of every new session; installations may
   have changed.

Report the result to the user in one sentence, for example:
“Detected the international edition easyeda-pro 4.1.123 at `C:/Program Files/easyeda-pro`.”

### Confirm the running environment and run mode

File detection proves the client is installed, not that an editor is running.
Before acting on a project, probe the local bridge and read the run mode:

```bash
"<executable>" doctor
"<executable>" mode query
# or: bash scripts/detect-easyeda-cli.sh --doctor
```

`doctor` returns the usual JSON envelope. Important fields under `value`:

| Field | Meaning |
| --- | --- |
| `endpoint` | Local endpoint id; never hardcode it |
| `connected` | `true` only while an editor window is running |
| `bridgeVersion` | Version of the running bridge; `null` when disconnected |
| `versionMatch` | Whether the CLI and bridge versions match |
| `resultChannel` | Implementation detail; usually `null` |

The detector's `--doctor` mode returns a normalized `doctor` object with
`ok`, `connected`, `endpoint`, `bridgeVersion`, and `raw` at its top level.

- `connected:false` → no editor is running. Ask the user to open the client, or
  create a session with `open` if the task may open a new window.
- `versionMatch:false` → ask the user to restart the editor; if it persists,
  upgrade the client so the CLI and bridge versions agree.
- A successful `doctor` does **not** mean a project is open. Use `session list`
  to see sessions, their `origin` (`cli`/`user`), and project paths.

`mode query` returns `{ "mode": "ONLINE" | "OFFLINE" | "HALF_OFFLINE" }`:

| Mode | Meaning |
| --- | --- |
| `ONLINE` | Online mode; cannot be switched to another mode |
| `HALF_OFFLINE` | Half-offline; online services may be available, local files are used |
| `OFFLINE` | Fully offline; assume no cloud/team services |

- `mode switch --target offline|half_offline` changes the mode immediately,
  globally for every window, and persists it to `config.json`. It does not
  restart the editor or reload windows; in-flight invocations keep running.
- `ONLINE` can be neither a switch target nor switched away from.
- The **browser edition** of EasyEDA has no CLI at all. The **desktop client**
  supports the CLI in all three run modes; do not confuse the browser edition
  with desktop ONLINE mode.
- To read the editor runtime version, use `eda.sys_Environment.getEditorCurrentVersion()`
  in an `invoke`; `mode query` is the authoritative source for the run mode and
  works without an open project or session.

### Editor runtime version and write scope

| What | How |
| --- | --- |
| CLI/client version | `--help` header (`EasyEDA Pro 4.1.x.abcdef01`), or the detector's `version` |
| Build id | The `version` file inside `installDir`, or the detector's `buildId` |
| Bridge version | `doctor` → `value.bridgeVersion`; check `versionMatch` at the same time |
| Editor runtime version | `eda.sys_Environment.getEditorCurrentVersion()` via `invoke` |

Inside a session, confirm the runtime version and (as a cross-check) the
environment flags:

```javascript
return {
  version: eda.sys_Environment.getEditorCurrentVersion(),
  isClient: eda.sys_Environment.isClient(),
  isHalfOfflineMode: eda.sys_Environment.isHalfOfflineMode()
};
```

- `isClient()` should be `true` for the desktop client; `false` indicates a
  browser/web environment.
- `isHalfOfflineMode()` is a runtime cross-check; when it is `true`, do not
  assume team libraries or cloud storage are available. `mode query` remains
  the authoritative run-mode source.
- Record the version; later command/API conclusions apply only to that version.

In half-offline/offline mode the client data directory is:

```text
%USERPROFILE%\Documents\EasyEDA-Pro      (Windows, international edition)
%USERPROFILE%\Documents\LCEDA-Pro        (Windows, mainland edition)
```

`config.json` in that directory lists project roots under `APP_PROJECT_DIR`.
The `SYS_FileSystem` APIs can read and write **only inside those roots and their
subdirectories**. Query them at runtime instead of hardcoding paths:

```javascript
return {
  projects: await eda.sys_FileSystem.getProjectsPaths(),
  eda: await eda.sys_FileSystem.getEdaPath(),
  libraries: await eda.sys_FileSystem.getLibrariesPaths()
};
```

- Write exports under `projects/<project>/`; confirm the target with the user
  before writing.
- `saveFileToFileSystem(uri, fileData, fileName?)`: the current help exposes
  three parameters. A `uri` ending in `/` means a directory (then `fileName`
  names the file); otherwise `uri` is the full file name and `fileName` is
  ignored. It returns a boolean; there is **no `force` parameter** in current
  builds — if overwrite matters, check the result and delete the existing file
  first. Older examples that pass a fourth `force` argument may not match the
  installed version.
- `.eprj3` is a folder project with **two-way sync**: editor saves land on disk
  immediately, and direct disk edits are reloaded by the editor. Always verify
  files on disk after saving.

## Distribution editions

This skill targets the **overseas edition**: `easyeda-pro`, product `EasyEDA
Pro`, downloaded from easyeda.com. The domestic edition `lceda-pro` (same CLI,
editor API and design-file format) is mentioned only for detection and
substitution; unless a mainland-specific value is called out, every command,
path, data directory and help header in this document uses the overseas naming.

| Edition | Executable | Product name | Market | Download site |
| --- | --- | --- | --- | --- |
| International | `easyeda-pro` | EasyEDA Pro | International | easyeda.com |
| Mainland China | `lceda-pro` | JLCEDA Pro / 嘉立创EDA专业版 | Mainland China | lceda.cn |

- Both editions share the same CLI, editor API, and design-file format. They
  differ only in distribution channel, default servers, and UI language.
  Detection is based on the **executable name**; the product name and version
  in the `--help` header confirm it.
- Legacy **standard editions** (`lceda.exe` / `easyeda.exe` 6.x) have no CLI;
  the detector ignores them. If the user points to such an installation,
  explain that the Pro edition is required and guide them to install it.
- Use the official English name **EasyEDA** and the Chinese name **嘉立创EDA**;
  do not use variant spellings.

### Using the right executable in commands

Both editions expose the same commands under different executable names.
Examples below use the international edition; substitute `lceda-pro` when the
detector reports the mainland edition:

| Purpose | International edition | Mainland edition |
| --- | --- | --- |
| Show help | `easyeda-pro --help` | `lceda-pro --help` |
| Probe the bridge | `easyeda-pro doctor` | `lceda-pro doctor` |
| Read the run mode | `easyeda-pro mode query` | `lceda-pro mode query` |
| Open a session | `easyeda-pro open` | `lceda-pro open` |
| List sessions | `easyeda-pro session list` | `lceda-pro session list` |
| Close a session | `easyeda-pro session close --session <id> --destroy` | `lceda-pro session close --session <id> --destroy` |
| Run JavaScript | `easyeda-pro invoke --session <id> --code "..."` | `lceda-pro invoke --session <id> --code "..."` |
| Query the API | `easyeda-pro doc api --class-name DMT_Project` | `lceda-pro doc api --class-name DMT_Project` |
| Query the file format | `easyeda-pro doc format --class-name TMSchComponent` | `lceda-pro doc format --class-name TMSchComponent` |
| Validate generated source | `easyeda-pro format validate --file page.esch2` | `lceda-pro format validate --file page.esch2` |

For scripts, bind the detected absolute path once instead of repeating the
edition name:

```bash
# Replace with the executable returned by the detector.
CLI="C:/Program Files/easyeda-pro/easyeda-pro.exe"      # international example
# CLI="C:/Program Files/lceda-pro/lceda-pro.exe"        # mainland example

"$CLI" --help
"$CLI" doctor
"$CLI" mode query
"$CLI" open --path "C:/Users/<user>/Documents/EasyEDA-Pro/projects/MyBoard/MyBoard.eprj3"
```

- Use only the edition reported by the detector; never mix `easyeda-pro` and
  `lceda-pro` in the same task or session.
- When `onPath:false`, always use the quoted absolute `executable` path.
- Windows executables are `easyeda-pro.exe` / `lceda-pro.exe`; in Git Bash or
  PowerShell, the `.exe` suffix may be omitted when the command is on `PATH`.

## Hard facts

| Fact | Description |
| --- | --- |
| Product | Only the **desktop client** supports the CLI (v4.1.70+); the browser edition does not. Desktop ONLINE, HALF_OFFLINE, and OFFLINE modes all support it |
| Executable | The same binary starts the GUI and serves CLI commands |
| Bridge | Commands that act on an editor window talk to it through a local bridge; `--help`, `doctor`, `doc api`, `doc format` and `format validate` work without a running editor |
| Session | One editor window = one session. A command creates a session and returns its ID; later commands need that ID; close it when done |
| Response | Every command returns the same JSON envelope. **Check the top-level `ok` first**; on failure read `error` and adapt — never continue as if it succeeded |
| Source API | Prefer it for schematic data: it operates on project source data directly, does not need the target page open, and is much faster than canvas APIs. It is asynchronous — await the call **and** the matching wait barrier. PCB source is alpha; keep the canvas fallback |
| Source of truth | The installed version's `--help` output plus the built-in `doc api` / `doc format` commands. Online documentation may lag behind releases |
| Windows caveat | In Git Bash, `easyeda-pro` works directly and stdout is captured normally. PowerShell **cannot capture this program's stdout** (`$x = & easyeda-pro --help` is empty); use `\| Out-String` or `Start-Process -Wait -RedirectStandardOutput` instead. Prefer bash |
| Paths | Always use forward slashes: `C:/Users/...`. Backslashes are easily mangled by shells and JSON |

### Response envelope

Success:

```json
{ "ok": true, "value": {}, "logs": [], "durationMs": 12 }
```

Failure:

```json
{ "ok": false, "error": { "code": "<COMMAND_SPECIFIC_CODE>", "message": "..." } }
```

The error `code` is command-specific (for example `DOC_QUERY_FAILED`,
`INVALID_ARGS`, `REQUEST_TIMEOUT`, `VALIDATION_ERROR`); read the actual code
rather than assuming a fixed value.

Normally the top-level `ok` decides success or failure; `logs` and `durationMs`
are diagnostic. Two exceptions:

- For `invoke`, `ok:true` means the JavaScript **ran**, not that the operation
  inside it succeeded — inspect `value`.
- For `format validate`, the command can return top-level `ok:true` while
  `value.ok:false` when validation found errors. Inspect `value.ok` and
  `value.summary` there.

**Source methods return their own result object.** Inside the invoked code, a
Source call resolves to `{ ok: true, value: ... }` or
`{ ok: false, error: { code, message } }`. Check that inner `ok` and throw on
failure, so a business failure becomes a failed invocation:

```javascript
const res = await eda.sch_SourcePrimitiveWire.add({ /* options */ });
if (!res.ok) throw new Error(`${res.error.code}: ${res.error.message}`);
return res.value;
```

## Component selection defaults

新选或替换芯片时，优先成熟可行的国产方案。用立创 C 编号核对型号、符号和封装，自购优先淘宝。普通绘图不要求查询商城价格和库存。尊重指定料号，纯绘图和查询操作不触发换料。

**贴片电阻、电容默认优先使用 0603（英制，公制 1608）。** 用户明确指定封装时按指定封装执行。选型和替换时核对阻值或容量、耐压、功耗、直流偏压下的有效容量及焊盘尺寸。若 0603 无法满足实际电气或装配要求，先说明原因并与用户确认替代封装。局部修改保留范围外的现有器件。

## Schematic layout defaults

**A4 first.** For new drawings and requested full redraws without a fixed template, use landscape A4 and group related circuits on one sheet. Respect explicit paper sizes. Preserve the sheet structure for local changes. With EasyBoard, specify `schematic.sheetSize` when supported. Some custom backends start at A3 in `auto` mode. Check the saved frame.

1. Arrange titled zones by power path and signal flow. Keep support components next to their ICs. Prefer short local wires and named cross-zone connections.
2. Allow room for part numbers, net labels, wires, borders and the title block. Optimize wrapping and grouping before splitting across A4 sheets. Keep each loop together and verify cross-sheet connectivity. Do not increase the paper size automatically.
3. After the final write, check the saved frame dimensions and rendered page. Changing only the displayed page-size text is insufficient. For a partial edit, do not run a full-page generator that rearranges unrelated objects.

**原理图默认 A4 横向、单页分区。** 新设计和整页重绘没有固定模板时，在生成规格时显式写入 `"schematic": {"layout": "zones", "sheetSize": "A4"}`。按信号流填写 `blocks`，从左到右、从上到下排列，统一蓝灰分区标题栏，编号、中文功能名和主器件型号分级。器件对齐网格并统一留白，网络标签优先水平，设计备注统一放在分区左下角。先调整分组和换行，仍拥挤则按功能拆为多张 A4。不要自动换成 A3、A2 或缩字硬塞。用户明确指定的纸型和已有固定模板优先，局部修改保持原图页。

相邻同区同网地脚及并排去耦的同网地端优先共用短地线，地符号置于下方。远端就近独立标地，不跨区拉地线，不合并不同地网。对照成图与网表复核，说明不支持的样式。配合 EasyBoard 时遵循其 `references/layout-rules.md` 中的“原理图排版六项规范”。

使用 EasyBoard 时按[工程约束](../easyboard/references/engineering-rules.md#分级评审)中的分级评审和对应阶段执行，未安装时按本节直接操作。仅维护 Skill 时不启动客户端。局部改动先核实命令影响范围，避免全页或整板重建。报告 DRC 结果时写清检查对象、启用的规则和已知豁免，无法读取的范围标为未知。电气余量和实测性能需单独给出证据。

## Read only the relevant operation

Use [CLI operation details](references/cli-operations.md) by heading. Read the applicable sections before the operation, using the installed client as the authority.

- **Core principle** and **Discover the editor API** for command, method or format lookup. Query the required names and fields only. Reuse verified help for identical calls within the same session and version. Refresh after a change, ambiguity or unexpected response.
- **Sessions, invocation and MCP** before opening a project, attaching to a session, invoking APIs or using MCP. Keep user sessions intact.
- **Prefer Source APIs** before reading or writing Source data. Confirm version gates, identity, addressing and persistence barriers. Await consistency before derived reads and confirm the active target for canvas operations.
- **Troubleshooting** only for the relevant symptom. Keep raw diagnostic evidence available and read only the relevant slice.

## Execution rules

1. **Discover from the installed client, never from memory or this file.** This
   skill may lag behind API changes; every command, option, argument, API
   signature, and format field must be confirmed from the installed version's
   `--help` or `doc` output. Record the version you are targeting.
2. **Check `ok` on every response.** On failure, read `error.code` and
   `error.message` and adapt; do not continue as if the step succeeded. For
   `invoke`, also inspect `value`: top-level `ok:true` only means the code ran.
   For Source APIs, check the method's own `ok` and throw on failure.
3. **Prefer Source APIs for schematic data**, then await the right barrier:
   `waitForPersistReady` before disk reads/handoff, `waitForAllDocsConsistent`
   before netlist/DRC/region reads. Do not assume a returned write is visible
   to the next read. PCB source is alpha; use canvas APIs unless it works.
4. **Verify artifacts on disk.** When a command claims to write files, confirm
   the files actually exist; for generated source, run `format validate`.
5. **Confirm values and write targets that require user decisions.** Project
   name, target directory, and build/export content must never be invented.
6. **Use forward slashes in paths**; quote paths that contain spaces.
7. **Write only inside the allowed project roots** returned by
   `SYS_FileSystem.getProjectsPaths()`; never write outside them.
8. **Announce long operations** to the user before running them, and raise
   `--timeout` for long `invoke` calls (maximum `86400000` ms).
9. **Close sessions you created** with `session close --session <id> --destroy`
   when done, so editor windows do not pile up. Never close or abort a session
   with `origin:user`.
10. **GUI-only steps belong to the user.** If a step requires interaction with
    the client UI, stop and ask the user.
11. **Never run `stop`, `session abort`, or `activate` without an explicit user
    request.** `stop` shuts down the local service; `abort` can destroy unsaved
    edits.
12. **Never trust online docs or this skill for file-format fields.** Before
    reading or writing `.esch2` / `.epcb2` / `.epan2`, query
    `easyeda-pro doc format --class-name <type>` on the installed client; online
    documentation may not be updated in time.
13. **Use the detected executable and edition.** Examples here use
    `easyeda-pro`; for a `lceda-pro` installation, substitute that name verbatim.
    Never assume one edition exists, and never mix the two.
14. **PCB source is alpha.** Do not rely on `PCB_SourcePrimitiveComponent`
    without probing it at runtime; keep the canvas `PCB_Primitive*` path as the
    fallback.
15. **Plan schematic pages before creating them.** Follow [Schematic layout
    defaults](#schematic-layout-defaults) for both direct CLI and scripted drawing.

## Report when done

Default to a short outcome, artifact paths, verification limits and unresolved issues. State failed steps and session cleanup issues explicitly. Provide edition, executable, version, doctor and mode details, calls, barriers and shutdown status when requested, needed for diagnosis or material to the result. Do not repeat previously reported environment details.

<!-- Modified for im-hxd/pcb_cli_skill. See NOTICE.md for upstream credits and changes. -->
