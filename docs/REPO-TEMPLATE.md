# Repo Dress-Up Template — maintainer copy

Reuse for every repo we maintain. Whoever maintains our repos updates this file first, then applies it. Goal: a stranger lands, knows in 10 seconds what it is, whether to trust it, and where the download is.

## Checklist

- [ ] **Name HUGE first:** `# PRODUCT NAME` H1 at very top, before art — obvious things must not go invisible. Then centered icon/logo (width ~120), one-line tagline in bold
- [ ] **Badges row:** latest release · CI · CodeQL · license · platform · unofficial/status if applicable
- [ ] **Download HUGE + blue:** H1 `# ⬇️ [DOWNLOAD THE .EXE](<direct asset URL>)` (or .APK/.ZIP as applicable) directly under badges, filename as H2 link under it — direct asset, not just Releases page; plus most-recent release tag/date + All releases link
- [ ] **Hash next to download:** SHA-256 of the asset, size, unsigned/SmartScreen warning if applicable
- [ ] **What it is / isn't:** ✅/❌ list, affiliation disclaimer, who it's not for
- [ ] **Install in ≤4 steps**, known installer quirks stated (occupied destination, no auto-launch…)
- [ ] **Safety model table:** defaults first (off/loopback/opt-in), known limits honestly (unsigned, plaintext token, untested OS)
- [ ] **Requirements, build-from-source, docs links, credits, license**
- [ ] **Support / tip section:** open source, not paid/sponsored, no ads; tip welcome never required. Add `.github/FUNDING.yml` + Sponsor link ONLY after verifying GitHub Sponsors is enabled on the account — until then an honest placeholder, never a fake/dead tip link
- [ ] **No sponsored-product clutter:** don't feature third-party products in README/UI unless they're a real, maintained feature Gregg approved
- [ ] **Minimize fork footprint:** a fork that is no longer the same app carries no upstream branding, channel links, or unused upstream features/code/assets/docs. Keep only what the licence requires — the copyright/permission notice in `LICENSE` is the attribution of record; README credits stay one neutral line pointing there. Grep for upstream names/products/links before claiming done
- [ ] **Topics (tags):** set in repo About ⚙️ — e.g. `windows`, `desktop-app`, `ai-agent`, `bridge`, `dotnet`, `winforms`, `tailscale`, `local-first`
- [ ] **About description + website** filled in repo sidebar
- [ ] **Labels:** `bug`, `enhancement`, `security`, `docs`, `ci`, `release`, `blocked`, `good first issue` (Settings → Labels; connector has no label-create — UI or `gh label create`)
- [ ] **Release hygiene:** tag `vX.Y.Z[-review]`, notes = download + hash + what's in it + warnings; prerelease flag honest
- [ ] **CI fails closed:** no "no tests yet" green; CodeQL on public repos; actions SHA-pinned via Renovate `pinDigests` before merge
- [ ] **Verify before claiming:** download URL returns the asset, hash matches release notes, badges resolve, every internal link exists

## Download block (copy-paste)

```markdown
# ⬇️ [DOWNLOAD THE .EXE](https://github.com/<OWNER>/<REPO>/releases/download/<TAG>/<ASSET>)

## [<ASSET>](https://github.com/<OWNER>/<REPO>/releases/download/<TAG>/<ASSET>)

**Most recent release: [<TAG>](https://github.com/<OWNER>/<REPO>/releases/tag/<TAG>)** (<date>) · [All releases](https://github.com/<OWNER>/<REPO>/releases)

SHA-256: `<HASH>`
```

## Badge block (copy-paste)

```markdown
[![Latest release](https://img.shields.io/github/v/release/<OWNER>/<REPO>?include_prereleases&label=latest%20release&color=1f6feb)](https://github.com/<OWNER>/<REPO>/releases)
[![CI](https://github.com/<OWNER>/<REPO>/actions/workflows/ci.yml/badge.svg)](https://github.com/<OWNER>/<REPO>/actions/workflows/ci.yml)
[![CodeQL](https://github.com/<OWNER>/<REPO>/actions/workflows/codeql.yml/badge.svg)](https://github.com/<OWNER>/<REPO>/actions/workflows/codeql.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
```

## Rules

- Never claim tested/verified/signed that isn't. Prerelease means prerelease.
- Download link updates every release — stale download link is a bug, file it.
- Art: real icon/avatar, no AI faces of real people, faces untouched.
- One face to users; agents prep behind the curtain.
