# Bitwarden Patched

[![Downloads](https://img.shields.io/github/downloads/mkalmousli/BitwardenPatched/total?style=flat-square&color=175ddc)](../../releases) [![Build](https://img.shields.io/github/actions/workflow/status/mkalmousli/BitwardenPatched/build.yml?style=flat-square)](../../actions) [![License](https://img.shields.io/badge/license-GPL--3.0-lightgrey?style=flat-square)](LICENSE)

**Patched, automatically updated builds of the official Bitwarden apps for every platform:**

- **Android**: per-CPU APKs and an F-Droid repository
- **Desktop**: Windows, Linux and macOS (installers, portable builds, AppImage, deb, rpm, dmg)
- **Browsers**: Firefox, Chrome, Edge and Brave extensions

## What is this?

Bitwarden's clients are open source (GPL-3.0), but several features in the official apps are switched on only for
accounts the client considers "premium", most notably **built-in TOTP / authenticator codes** (the one-time codes
for two-factor login). Bitwarden Patched takes the official source, changes the client-side check so these features are
available, builds it, and publishes the result on the [Releases](../../releases) page.

- It is a **patch layer, not a copy of the source**. This repo holds no Bitwarden code, only patch modules and build automation.
- It **stays current by itself**. A GitHub Actions workflow checks for new official releases every 6 hours,
  patches and builds them, and publishes the new version.
- If an upstream change breaks a patch, the build fails loudly.

**Website:** https://mkalmousli.github.io/BitwardenPatched (one-click install links and latest downloads)

## Status

Live badges. A red **FAILING** badge means the last build broke and the published version is the last good one. A client is up to date when **built** matches **upstream**; a new upstream release can take about 6 hours plus build time.

| Client | Build | Official release | Published here | Updates itself |
|---|---|---|---|---|
| Android | [![android build](https://img.shields.io/endpoint?style=flat-square&url=https%3A%2F%2Fmkalmousli.github.io%2FBitwardenPatched%2Fdata%2Fbadge-android.json)](../../actions/workflows/build.yml) | ![upstream](https://img.shields.io/github/v/release/bitwarden/android?filter=*-bwpm&label=upstream&style=flat-square) | ![built](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fmkalmousli.github.io%2FBitwardenPatched%2Fdata%2Fversions.json&query=%24.android%5B0%5D.tag&label=built&color=0f766e&style=flat-square) | Yes, through the F-Droid repository |
| Desktop | [![desktop build](https://img.shields.io/endpoint?style=flat-square&url=https%3A%2F%2Fmkalmousli.github.io%2FBitwardenPatched%2Fdata%2Fbadge-desktop.json)](../../actions/workflows/build.yml) | ![upstream](https://img.shields.io/github/v/release/bitwarden/clients?filter=desktop-v*&label=upstream&style=flat-square) | ![built](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fmkalmousli.github.io%2FBitwardenPatched%2Fdata%2Fversions.json&query=%24.desktop%5B0%5D.tag&label=built&color=0f766e&style=flat-square) | Only through the [APT channel](docs/linux.md), where enabled |
| Chrome, Chromium, Brave, Edge | [![browser build](https://img.shields.io/endpoint?style=flat-square&url=https%3A%2F%2Fmkalmousli.github.io%2FBitwardenPatched%2Fdata%2Fbadge-browser.json)](../../actions/workflows/build.yml) | ![upstream](https://img.shields.io/github/v/release/bitwarden/clients?filter=browser-v*&label=upstream&style=flat-square) | ![built](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fmkalmousli.github.io%2FBitwardenPatched%2Fdata%2Fversions.json&query=%24.browser%5B0%5D.tag&label=built&color=0f766e&style=flat-square) | Yes on Linux with the command below. No on Windows and macOS |
| Firefox | [![browser build](https://img.shields.io/endpoint?style=flat-square&url=https%3A%2F%2Fmkalmousli.github.io%2FBitwardenPatched%2Fdata%2Fbadge-browser.json)](../../actions/workflows/build.yml) | ![upstream](https://img.shields.io/github/v/release/bitwarden/clients?filter=browser-v*&label=upstream&style=flat-square) | ![built](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fmkalmousli.github.io%2FBitwardenPatched%2Fdata%2Fversions.json&query=%24.browser%5B0%5D.tag&label=built&color=0f766e&style=flat-square) | Yes on Linux with the command below. On Windows and macOS after a one-time install of the signed `.xpi` |

## Install the browser extension (Linux)

One command per browser. It adds a browser policy (asks for `sudo`), then the browser downloads the extension and keeps it updated. Restart the browser afterwards.

```sh
# Chrome
curl -fsSL https://mkalmousli.github.io/BitwardenPatched/install.sh | sh -s -- chrome
```

```sh
# Chromium
curl -fsSL https://mkalmousli.github.io/BitwardenPatched/install.sh | sh -s -- chromium
```

```sh
# Brave
curl -fsSL https://mkalmousli.github.io/BitwardenPatched/install.sh | sh -s -- brave
```

```sh
# Edge
curl -fsSL https://mkalmousli.github.io/BitwardenPatched/install.sh | sh -s -- edge
```

```sh
# Firefox
curl -fsSL https://mkalmousli.github.io/BitwardenPatched/install.sh | sh -s -- firefox
```

```sh
# What is published, and what is set up on this machine
curl -fsSL https://mkalmousli.github.io/BitwardenPatched/install.sh | sh -s -- status
```

To uninstall, use `sh -s -- remove brave` (or another browser name). The browser will say it is "managed by your organization"; that is this policy. Flatpak browsers are not supported. [Read the script](docs/install.sh) before running it.

**Windows and macOS:** Chrome-family browsers do not accept policy installs from outside their store on unmanaged computers. Download the zip from [Releases](../../releases), unzip it and use **Load unpacked**; it will not update itself. Firefox users download the Mozilla-signed `.xpi` and open it with Firefox, which then keeps it updated.

## F-Droid repository (Android)

Add this repository to F-Droid, Droidify, Neo Store or any F-Droid client, and updates arrive automatically:

```
https://mkalmousli.github.io/BitwardenPatched/repo?fingerprint=B1D78FEC2A8513EFD0EF78AE2C73887DFDC84F4CE6C786C61D524E1D4B43821B
```

(F-Droid → Settings → Repositories → **+**, or open the link on your phone.) The fingerprint pins the signing key.

The first F-Droid screenshot explains this patch; remaining images are [original upstream screenshots](fdroid/SCREENSHOTS.md).

## Website and state

- `state.json` (committed by the workflow after every build) records the last 7 builds per target: tag, build time, patch hash, and each file's size and SHA-256.
- `sitegen.py` turns that into the website on `gh-pages`: everything in `docs/` at `/`, `data/versions.json`, the F-Droid repo (`repo/`, holding the per-ABI APKs of the **last 2 Android versions**, oldest rotated out; with a 600 MiB APK budget) and the browser update manifests.
- It runs after every build **and on every commit** to `main` (`site.yml`), so the site is never stale. `gh-pages` is always a single commit with no history, pushed with a lease so concurrent jobs cannot overwrite each other.
- The workflow switches Pages on for that branch (by hand: Settings → Pages → Deploy from branch → `gh-pages` / root).

Website download buttons always link to release assets. Pages stores only static files, metadata,
update manifests and the bounded F-Droid APK set. Signed APT packages and indices live in a
[rolling release](docs/linux.md); RPM, AppImage and tar.gz support other Linux distributions.

## Browser extension publishing

Update manifests are served from the website and point at release assets: a `.crx` for the Chrome family, and a Mozilla-signed `.xpi` for Firefox. Signing for Firefox uses Mozilla's unlisted channel and needs the repo secrets `AMO_KEY` and `AMO_SECRET`; without them only the zips and the CRX are produced. After adding them, run the build workflow with `force=true`.

## Branding

So it is clearly not the official app, builds carry their own identity: the name **Bitwarden Patched**, our own logo (a green shield with a patch), a **green theme** in place of the blue, a green bar across the top of the desktop and browser windows and a **PATCHED** tag in the extension's titles. The Android application id is `com.x8bit.bitwarden.patched`, so it installs *next to* the official app.

## Downloads

Go to [Releases](../../releases). Each release has notes with a file table (size, checksum, who each file is for), live download badges, and the patched source (`*-source.tar.gz`) next to GitHub's own source archives. The [website](https://mkalmousli.github.io/BitwardenPatched) shows per-file download counts.

| Target | File | Install |
|---|---|---|
| `android` | `*-arm64-v8a.apk`, `*-armeabi-v7a.apk`, `*-x86_64.apk`, `*-x86.apk`, `*-universal.apk` | One APK per CPU architecture (most phones: `arm64-v8a`); universal works everywhere but is larger. Sideload on Android 8+, or use the F-Droid repo above for automatic updates |
| `desktop` | `*-windows-x64-*`, `*-windows-arm64-*`, `*-linux-x64-*`, `*-linux-arm64-*`, `*-macos-x64-*`, `*-macos-arm64-*` | Windows: Setup installer or Portable exe. Linux: AppImage, deb, rpm or tar.gz. macOS: dmg. Pick the arm64 build on Apple Silicon or ARM Linux; not code-signed, so the OS warns on first launch |
| `browser` | `*.crx`, `*chrome*.zip`, `*firefox*.zip` (`*.xpi`, signed by Mozilla) | On Linux use the [one-line install](#install-the-browser-extension-linux). Manually: Chrome/Edge/Brave: `chrome://extensions` → Developer mode → Load unpacked (unzip first). Firefox: `about:debugging` → Load Temporary Add-on |

Log in with your normal Bitwarden account (cloud or self-hosted).

## Patches

Every change is listed here; there are no others. Rules find their file by a snippet of text, not a path, and a rule that matches nothing fails the build.

| # | Target | Patch | Why | Where (rule) |
|---|---|---|---|---|
| 1 | Android | `isPremium` is always `true` | Opens the client-side premium gate (built-in TOTP codes and other local features) | `build_targets.py` `android()` |
| 2 | Browser | `hasPremiumPersonally$` / `hasPremiumFromAnySource$` always `true` | Same gate in the extension | `build_targets.py` `clients_premium()` |
| 3 | Android | App name `Bitwarden Patched`, application id `com.x8bit.bitwarden.patched` | Installs next to the official app, never replaces it | `brand_android.py` `android()` |
| 4 | Browser | Extension name `Bitwarden Patched` and an "unofficial build" description | Cannot be mistaken for the official extension | `brand.py` `browser()` |
| 5 | All | Own logo, green theme (same contrast as upstream), green top bar and PATCHED tag | Cannot be mistaken for the official app | `brand_images.py`, `theme.py` |
| 6 | Browser | Own Firefox add-on id and update URL, own Chrome update URL | Lets the fork self-update without colliding with the official add-on | `brand.py`, `ext.py` |
| 7 | Android | One APK per ABI (`splits`), ABI digit appended to the version code | Smaller downloads, each indexable by F-Droid | `brand_android.py` `android()` |
| 8 | All | About screens identify the patch and link to its repository | Clear attribution to upstream and the patch | `brand_about.py` |

Not changed: encryption, networking, login and sync code. Anything the **server** enforces (attachment uploads, emergency access, Send files) still follows your account's plan.

## Versioning

Releases carry the **same version number and tag as upstream Bitwarden** (for example `v2026.10.0-bwpm` for Android and `browser-v2026.10.0` for the extension). If only the patches change, the release for that version is rebuilt in place.

## Development

See [code organization and checks](docs/development.md) and [Linux/APT publishing](docs/linux.md).

## Legal

GPL-3.0. Unofficial and not affiliated with Bitwarden Inc.
See [license, source offer and service terms](docs/legal.md).
