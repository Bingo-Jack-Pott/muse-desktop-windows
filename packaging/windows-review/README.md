# Muse Desktop x64: private Windows installer review

No binary is published in this pull request. This is an unofficial, unsigned review candidate for an isolated test machine, not an update to any existing installation.

## Build

1. Use a clean checkout, a current .NET 10 SDK, Python 3.11+, and a verified Inno Setup 6.3+ compiler on Windows (or NSIS 3.11 for the alternative build). Publish with:
   `dotnet publish MuseDesktop.csproj -c Release -r win-x64 --self-contained true -p:DebugType=None -p:DebugSymbols=false -p:TreatWarningsAsErrors=true -o <isolated-publish-folder>`
2. Review source and payload provenance. Include the upstream project license and the license and notices for .NET, WindowsDesktop, and WebView2. Never package a live installation, logs, secrets, credentials, or machine/user configuration.
3. Run `python packaging/windows-review/Build-Muse.py inventory <isolated-publish-folder> <review-manifest.json>`. Review the manifest before building. Use `python packaging/windows-review/Build-Muse.py package <isolated-publish-folder> <review-manifest.json> LICENSE <ISCC.exe> <Muse-Setup-x64-REVIEW.exe>` for the Inno build. For NSIS with makensis and its standard includes on PATH, run `python packaging/windows-review/nsis/build_review.py package <isolated-publish-folder> <review-manifest.json> <Muse-Setup-x64-REVIEW.exe>`.
4. Record the source revision, tool/runtime versions, SHA-256 and file size. Do not publish the artifact from an unmerged source PR.

## Test on Windows before anyone relies on it

Use a clean standard-user Windows 10 x64 or Windows 11 x64 snapshot, no existing Muse session and no shared bridge state. [Microsoft's .NET support table](https://learn.microsoft.com/en-us/dotnet/core/install/windows#supported-versions) distinguishes supported Windows 10 releases. A cloud compile, or a test on Windows 11 alone, does not establish Windows 10 compatibility.

Verify missing WebView2 stops setup before copying files; an installed [Evergreen WebView2 Runtime](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/distribution) allows install without administrator privileges. Check there is no automatic launch or replacement of existing files. Launch and test pairing only in the isolated test environment, then uninstall and confirm unrelated files and settings are untouched. Do not publish or distribute the unsigned candidate outside the internal review.
