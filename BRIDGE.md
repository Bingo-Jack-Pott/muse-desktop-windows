# Muse Bridge — design

A small authenticated HTTP/JSON API inside the Muse desktop app that lets
your Muse work on the PC the app runs on: files, programs, apps, screen,
and UI automation — only when the owner has switched it on.

## Safety model (defaults first)

- **Off by default:** no listener at all until the owner picks tray →
  *Enable bridge…* and confirms a warning (default No). The choice persists
  in `bridge-settings.txt`; tray → *Disable bridge* turns bridge and command
  execution off and persists that.
- **Loopback only:** when on, the bridge binds `127.0.0.1:8765`. It is not
  reachable from the LAN, tailnet, or internet directly. The only remote
  route is a tunnel the owner set up (e.g. SSH over Tailscale, calling
  `http://127.0.0.1:8765` on the PC). Plain HTTP is used inside that tunnel;
  never forward the port any other way, and no firewall allow is needed.
- **Command execution off by default:** `/exec/run` and `/exec/powershell`
  return 403 until the owner separately enables command execution in the
  tray. File, screen, app-launch, and UI-automation endpoints are still
  powerful — this is not a read-only mode.
- **Token:** generated on-machine (256-bit random), stored in
  `%LocalAppData%\MuseDesktop\bridge-token.txt` (plaintext for now; DPAPI
  hardening is P1). Tokens under 32 chars are rejected/regenerated,
  comparison is constant-time, the full token is never shown in the UI
  (Copy button only), the tray can rotate it (rotate = revoke), and the
  bridge data folder is off-limits to the file API, including recursive
  copy/zip/delete of an ancestor.
- **Auth:** every call except `/health` requires
  `Authorization: Bearer <token>`, checked from the headers before any body
  is read; unauthenticated bodies are never read. Authenticated body cap
  16 MB; 8 concurrent clients.
- **Audit:** every call is appended to `bridge-log.jsonl` in the data
  folder, including auth failures with a machine-readable reason and SHA-256
  token *fingerprints* (never the token itself). Log capped at 1 MB with one
  rotated generation.
- **Pause:** when paused, everything except `/health` returns `423`.
- **Destructive calls** (permanent delete, kill process) require
  `"confirm": true` in the request body. Default file removal is the
  Recycle Bin.
- **Uninstall** removes token/settings/logs.

## How your Muse reaches it

Connect to the PC over **SSH through a private network** (e.g. Tailscale),
read the token from its file *on the PC*, and call `http://127.0.0.1:8765`
locally. The token never leaves the machine. See [SETUP.md](SETUP.md).

## Endpoints

All endpoints are `POST` with a JSON body, except `/health` and `/info`,
which accept `GET`.

**Status**

- `/health` — no auth; liveness + paused flag
- `/info` — machine/OS/arch, bridge address, drives
- `/log` — recent audit-log entries

**Files**

- `/files/list`, `/files/stat`, `/files/search` — browse and find
- `/files/read-text`, `/files/read-base64` — read (25 MB cap)
- `/files/write-text`, `/files/write-base64` — write
- `/files/mkdir`, `/files/copy`, `/files/move`, `/files/zip`, `/files/unzip`
- `/files/trash` (Recycle Bin), `/files/delete` (permanent, needs `confirm`)
- `/files/hash` (SHA-256), `/files/open`, `/files/reveal` (Explorer)

**Exec** (separate tray opt-in, off by default)

- `/exec/run` — any program with args; stdout/stderr captured, timeout,
  working dir
- `/exec/powershell` — a PowerShell script block

**Apps, windows, screen**

- `/apps/list`, `/apps/launch`, `/apps/focus`, `/apps/close`,
  `/apps/kill` (kill needs `confirm`)
- `/screen/screenshot` — PNG of the desktop

**UI automation** (for apps with no API)

- `/ui/windows`, `/ui/tree` — window list and UIA control-tree snapshots
- `/ui/click`, `/ui/set-text`, `/ui/type`, `/ui/key` — invoke/set-value
  patterns, or coordinates and SendKeys

## Known limits

- Unofficial, not Meta. Unsigned installer (SmartScreen warning).
- Token stored plaintext in LocalAppData until DPAPI hardening lands (P1).
- Windows 11 x64 is the tested target; Windows 10 22H2 should work but is
  untested.
- The bridge can only act while the app is running, enabled, and unpaused —
  by design.
