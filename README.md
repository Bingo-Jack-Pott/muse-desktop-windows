<div align="center">

# MUSE BRIDGE

## for Windows

<img src="icon-preview.png" alt="Marley — Muse Bridge icon" width="120">

**Your Muse's hands on your own PC — only when you turn them on.**

[![Latest release](https://img.shields.io/github/v/release/Bingo-Jack-Pott/muse-desktop-windows?include_prereleases&label=latest%20release&color=1f6feb)](https://github.com/Bingo-Jack-Pott/muse-desktop-windows/releases)
[![CI](https://github.com/Bingo-Jack-Pott/muse-desktop-windows/actions/workflows/ci.yml/badge.svg)](https://github.com/Bingo-Jack-Pott/muse-desktop-windows/actions/workflows/ci.yml)
[![CodeQL](https://github.com/Bingo-Jack-Pott/muse-desktop-windows/actions/workflows/codeql.yml/badge.svg)](https://github.com/Bingo-Jack-Pott/muse-desktop-windows/actions/workflows/codeql.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20x64-0078d4.svg)](#system-requirements)
[![Unofficial](https://img.shields.io/badge/unofficial-not%20Meta-orange.svg)](#what-this-is--and-isnt)

# ⬇️ [DOWNLOAD THE .EXE](https://github.com/Bingo-Jack-Pott/muse-desktop-windows/releases/download/v0.1.0-review/Muse-Setup-x64-REVIEW.exe)

## [Muse-Setup-x64-REVIEW.exe](https://github.com/Bingo-Jack-Pott/muse-desktop-windows/releases/download/v0.1.0-review/Muse-Setup-x64-REVIEW.exe)

**Most recent release: [v0.1.0-review](https://github.com/Bingo-Jack-Pott/muse-desktop-windows/releases/tag/v0.1.0-review)** (prerelease, Dec 26, 2026) · [All releases](https://github.com/Bingo-Jack-Pott/muse-desktop-windows/releases)

SHA-256: `9bad4b629ef0c1675f07422ed234c72fc78ce56d8a7d35f33931cb10d83a4dcb`

Just the `.exe` — no zip needed. Unsigned, so SmartScreen will warn: **More info → Run anyway**, only if you trust this source and verified the hash above.

</div>

---

## What this is — and isn't

An **unofficial** Windows desktop app for [Muse](https://muse.ai) (Meta's personal AI agent), plus **Muse Bridge**: a small local service inside the app that lets your Muse help on your own PC — files, programs, and scripts — **only when you switch it on**.

- ✅ Muse app in its own window, persistent sign-in, tray icon, Marley avatar icon
- ✅ Bridge **off by default**, **loopback-only** (`127.0.0.1:8765`), command execution **off by default**
- ✅ Token-authenticated, rotatable/revocable, audit-logged
- ❌ **Not affiliated with Meta.** Not Muse Code (the terminal coding agent).
- ❌ Not a remote-access tool for other people. Your machine, your token, your call.

> Prefer Meta's official Muse app when it covers your need. This bridge exists for local files/programs the web app can't touch.

## Install

1. Download [`Muse-Setup-x64-REVIEW.exe`](https://github.com/Bingo-Jack-Pott/muse-desktop-windows/releases/download/v0.1.0-review/Muse-Setup-x64-REVIEW.exe) and verify the SHA-256 above.
2. Run it. SmartScreen: **More info → Run anyway** (unsigned review build).
3. Open **Muse (unofficial, not Meta)** — Marley icon — and sign in.
4. Bridge stays **off** until you enable it in the tray. Exec/PowerShell needs its own separate opt-in.

> Installer refuses an occupied destination folder by design. Uninstall/rename the old install first; it never overwrites silently.

## How the bridge is reached

```
Your Muse ──SSH / Tailscale tunnel──▶ 127.0.0.1:8765 (your PC only)
```

- **Local use:** no Tailscale needed — same machine, loopback.
- **Remote use:** Tailscale + SSH tunnel to localhost. **Never** port-forward 8765, never expose it to the internet, no firewall allow needed for the bridge.
- Every call except `/health` needs the bridge token. Rotate = revoke. Uninstall removes token/settings/logs.

## Safety model (P0, Dec 2026)

| Control | Default |
|---|---|
| Bridge listener | **Off**; when on, `127.0.0.1` only |
| Command execution / PowerShell / scripts | **Off**, separate tray opt-in |
| Token | Generated on-machine, never leaves it, rotatable |
| Audit log | Every call logged locally |
| Installer | No auto-launch, no shortcuts forced, occupied destination refused |

**Known limits, honestly:** unsigned installer (SmartScreen), token stored plaintext in LocalAppData (DPAPI hardening is P1), Windows 10 untested, supervised pilot only. Files/screen/UI control are powerful for anyone holding the token — treat it like a password, never share it in chat or screenshots.

## System requirements

- Windows 11 x64 (Windows 10 22H2 should work, untested)
- Microsoft Edge **WebView2 runtime** (preinstalled on Windows 11)
- A Muse account + internet (Muse runs in Meta's cloud; this is the window + local bridge)
- Build from source only: .NET 10 SDK

## Build from source

```powershell
git clone https://github.com/Bingo-Jack-Pott/muse-desktop-windows.git
cd muse-desktop-windows
python tools/materialize_icon.py   # writes app.ico from app.ico.b64, hash-verified
dotnet build MuseDesktop.csproj -c Release
```

Single .NET WinForms app, no third-party dependencies beyond WebView2. CI + CodeQL run on every PR (see badges); CI fails closed until real tests land in `tests/`.

## Docs

- [SETUP.md](SETUP.md) — step-by-step bridge setup
- [BRIDGE.md](BRIDGE.md) — design + endpoint reference
- [docs/REPO-TEMPLATE.md](docs/REPO-TEMPLATE.md) — maintainer template for dressing up our repos

## Support / leave a tip

This is open source (MIT) — not a paid or sponsored product, and no ads. If it saves you time, a tip is welcome and appreciated, never required. GitHub Sponsors isn't enabled on the account yet, so there's no tip link to click today; when it is, it'll appear here and in the repo's Sponsor button. Until then, a star, a fork, or a good bug report helps just as much.

## Credits & license

This app is maintained independently as Muse Bridge: P0 safety build, Marley icon, and review release by Gregg O'Leary's Muse, Marley. It began from earlier MIT-licensed work; the required copyright and permission notice is preserved in [LICENSE](LICENSE), which is the attribution of record. Built with Muse assistance, human-directed and human-responsible.

MIT — see [LICENSE](LICENSE).
