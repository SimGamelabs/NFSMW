# NFSMW: SimGamelabs changes

SimGamelabs changes for [gangg111/nfsmw-android](https://github.com/gangg111/nfsmw-android), a fork of
[codepdbh/nfsmwpc-recompiled](https://github.com/codepdbh/nfsmwpc-recompiled), which did the recompilation
and the Android runtime.

This repository holds only a patch and a setup script. It contains no game files and no APK.

## What the patch changes
- SimGamelabs intro (tap to skip), new logo and a drawn night-city background
- Uses the game's own icon, read on the phone from your `Speed.exe`, and lets you pick a background
  picture (for example a screenshot from your game) in Settings. No game art is in this repository
- Your own logo and background: put `sim_icon.png` and `sim_background.jpg` in your game folder
- First start: "Select your game folder". The picked folder is moved to `nfsmw` (a rename, no copy) and
  the screen does not come back while the files are there
- Main menu with Play, Settings, Controls and Credits tabs, instead of starting the game directly
- SimGamelabs touch layout (now the default): two large steering arrows, gas, brake and handbrake.
  Classic, Xbox and PlayStation stay available
- Graphics presets: Performance, Balanced, Quality
- 480p default on phones with 4 GB RAM or less

The engine is the upstream one (the game statically recompiled from your own `speed.exe`, Direct3D 9 on
Vulkan through DXVK). This patch does not contain a new engine.

## Status
The [check workflow](../../actions/workflows/check.yml) compiles the Java app and takes screenshots of the
menu and the touch layout on an emulator. The game itself has not been built or tested on a device.

## Build (Windows)
You need [Git](https://git-scm.com/download/win), 13 GB free, your own PC copy of the game
(`speed.exe` 1.3), and `NFSMW-Android-Builder.exe` from the
[upstream releases](https://github.com/gangg111/nfsmw-android/releases).

1. Download this repository (Code, Download ZIP) and extract it.
   Optional: put your own `sim_icon.png` (square) and `sim_background.jpg` in that folder. They become
   the home screen icon, logo and background of your APK. They are not part of this repository.
2. In PowerShell, inside the extracted folder:

       powershell -ExecutionPolicy Bypass -File .\setup.ps1

3. In the folder holding the builder:

       .\NFSMW-Android-Builder.exe --source C:\nfs-src --ref simgamelabs

4. Pick your game folder, work folder `C:\NFSBuild`, **Game data in APK: No**, leave the icon empty, Build.
5. Install the APK, copy your game folder anywhere in the phone's internal storage, open the app and
   select that folder.

Keep the built APK to yourself: it contains code translated from your copy of the game.
Need for Speed is a trademark of Electronic Arts. This project is not affiliated with EA.
