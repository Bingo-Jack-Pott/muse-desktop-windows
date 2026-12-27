# Muse Bridge — setup

Goal: your Muse can work on this PC — files and programs — over a private
route you control. The bridge itself listens **only on `127.0.0.1:8765`**
(this PC). Nothing is exposed to your LAN or the public internet, and there
is no firewall rule to add for the bridge. ~10 minutes, done together with
your Muse in chat.

## Step 1 — Install and sign in

1. Download the `.exe` from the README's download link and verify its SHA-256.
2. Run it (unsigned review build: SmartScreen → **More info → Run anyway**,
   only if you trust the source and the hash matches).
3. Open **Muse (unofficial, not Meta)** and sign in. The bridge is **off**
   at this point — no listener exists yet.

## Step 2 — Turn the bridge on (your call, on this PC)

Tray icon → **Enable bridge…** and confirm the warning (default is No).
That starts the loopback listener and generates a token on this PC at
`%LocalAppData%\MuseDesktop\bridge-token.txt`. The choice persists in
`bridge-settings.txt`; tray → **Disable bridge** turns bridge and command
execution off again.

Command execution (`/exec/run`, `/exec/powershell`) is a **separate** tray
opt-in, off by default. File, screen, app-launch, and UI-automation
endpoints are still powerful — enabling the bridge is not a read-only mode.

## Step 3 — Reach it from your Muse (SSH tunnel)

The token never needs to travel. The reliable pattern:

1. Put this PC and your Muse's machine on the same private network
   (for example Tailscale: https://tailscale.com/download/windows).
2. Your Muse connects to this PC over **SSH** through that network
   (Windows' built-in OpenSSH Server + an authorized key).
3. On the PC itself, it reads the token file and calls
   `http://127.0.0.1:8765` locally.

Never paste the token into plain chat, a screenshot, or a public note.
Never port-forward 8765. If a call is rejected, Bridge status (double-click
the tray icon) shows the reason category and a safe token fingerprint —
never the token itself.

## Controls you keep

- **Pause / disable:** tray icon → *Pause bridge*, *Disable bridge*, or quit
  the app. The bridge only runs while the app runs and you enabled it.
- **Rotate token:** tray → *Rotate bridge token* — the old token stops
  working immediately.
- **Audit log:** every call is appended to
  `%LocalAppData%\MuseDesktop\bridge-log.jsonl` (token redacted).
- **Destructive calls** (permanent delete, kill process) require an explicit
  `"confirm": true`; normal file removal goes to the Recycle Bin.
- **Uninstall** removes token, settings, and logs.

## Troubleshooting

- **Blank window:** check your internet connection; close and reopen the app.
  The app needs the Microsoft Edge WebView2 Runtime (preinstalled on
  Windows 11).
- **Bridge not reachable:** Bridge status should say *running* and list
  `http://127.0.0.1:8765`. If it says OFF, enable it from the tray (Step 2).
  Remote calls must arrive through your SSH tunnel — a direct connection
  from another machine will not work, by design.
- **Auth failures in the log:** see Step 3 — use the SSH route and read the
  token on the PC; don't keep re-sending it.
