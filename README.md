# NFSMW: SimGamelabs changes

SimGamelabs changes for [gangg111/nfsmw-android](https://github.com/gangg111/nfsmw-android), a fork of
[codepdbh/nfsmwpc-recompiled](https://github.com/codepdbh/nfsmwpc-recompiled), which did the recompilation
and the Android runtime.

This repository holds a patch and a setup script. It contains no game files and no game art.

![Play menu](docs/screenshots/play.png)

## Screenshots
Taken on an Android emulator with empty stand-in files, not the game.

| First start | Settings |
| --- | --- |
| ![First start](docs/screenshots/first-start.png) | ![Settings](docs/screenshots/settings.png) |
| **Controls** | **Credits** |
| ![Controls](docs/screenshots/controls.png) | ![Credits](docs/screenshots/credits.png) |

SimGamelabs touch layout:

![Touch layout](docs/screenshots/touch-layout.png)

## What the patch changes
- SimGamelabs intro (tap to skip), logo and a street-racing background (both drawn for this project)
- First start: "Select your game folder". The picked folder is moved to `nfsmw` (a rename, no copy) and
  the screen does not come back while the files are there
- Main menu with Play, Settings, Controls and Credits tabs, instead of starting the game directly
- SimGamelabs touch layout (the default): two large steering arrows, gas, brake and handbrake.
  Classic, Xbox and PlayStation stay available
- Graphics presets: Performance, Balanced, Quality; 480p default on phones with 4 GB RAM or less
- The game's own icon, read on the phone from your `Speed.exe`, and your own background picture

The engine is the upstream one (the game statically recompiled from your own `speed.exe`, Direct3D 9 on
Vulkan through DXVK). This patch does not contain a new engine.

## Download
The [releases](../../releases) have:
- **Source code (zip)**: the patch and setup script, used to build the game (below).
- **SimGamelabs-NFSMW-menu-preview-*.apk**: only the menu, to see it on a phone. **It cannot run the game**
  (PLAY says so). Its folder screen really moves the folder you pick to `nfsmw`.

A ready game APK is not offered: it would contain code translated from the game.

## Build the game (Windows)
You need [Git](https://git-scm.com/download/win), 13 GB free, your own PC copy of the game
(`speed.exe` 1.3), and `NFSMW-Android-Builder.exe` from the
[upstream releases](https://github.com/gangg111/nfsmw-android/releases).

1. Download the source zip and extract it.
2. Optional: put your own `sim_icon.png` (square) and `sim_background.jpg` in the extracted folder. They
   become the home screen icon, logo and background of your APK.
3. In PowerShell, inside the extracted folder:

       powershell -ExecutionPolicy Bypass -File .\setup.ps1

4. In the folder holding the builder:

       .\NFSMW-Android-Builder.exe --source C:\nfs-src --ref simgamelabs

5. Pick your game folder, work folder `C:\NFSBuild`, **Game data in APK: No**, leave the icon empty, Build.
6. Install the APK, copy your game folder anywhere in the phone's internal storage, open the app and
   select that folder. If the menu preview is installed, it is a separate app and can be removed.

The same two pictures can instead be put in the game folder on the phone (logo and background only).

Keep the built APK to yourself: it contains code translated from your copy of the game.

## Status
The [check workflow](../../actions/workflows/check.yml) builds the Java app and walks through the menu on an
emulator. The game itself, the Windows build steps and a real phone have **not** been tested.

Need for Speed is a trademark of Electronic Arts. This project is not affiliated with EA.
