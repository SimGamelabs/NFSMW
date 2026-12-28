"""Opens every menu tab and the touch layout on the emulator, saves screenshots and fails on a crash."""
import os, re, subprocess, time

PKG = "com.nfsmw.androidevolved.pl"
NS = "com.nfsmw.androidevolved"


def adb(*args, binary=False):
    out = subprocess.run(["adb", *args], check=True, capture_output=True).stdout
    return out if binary else out.decode(errors="replace")


def shot(name):
    with open(f"shots/{name}.png", "wb") as f:
        f.write(adb("exec-out", "screencap", "-p", binary=True))


def ui():
    adb("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return adb("shell", "cat", "/sdcard/ui.xml")


def tap(text):
    for _ in range(5):
        match = re.search(r'text="%s[^"]*"[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"' % re.escape(text), ui(), re.I)
        if match:
            break
        time.sleep(2)
    assert match, "not on screen: " + text
    x1, y1, x2, y2 = map(int, match.groups())
    adb("shell", "input", "tap", str((x1 + x2) // 2), str((y1 + y2) // 2))
    time.sleep(2)


os.makedirs("shots", exist_ok=True)
adb("install", "-r", "nfs-src/android/app/build/outputs/apk/debug/app-debug.apk")
adb("shell", "appops", "set", PKG, "MANAGE_EXTERNAL_STORAGE", "allow")
adb("shell", "settings", "put", "secure", "immersive_mode_confirmations", "confirmed")
adb("logcat", "-c")
try:
    adb("shell", "am", "start", "-n", f"{PKG}/{NS}.LauncherActivity")
    time.sleep(1.2)
    shot("0-intro")
    time.sleep(6)
    # First run: no game files, so only the folder screen.
    assert "Select your game folder" in ui()
    shot("1-select-folder")
    # A stand-in game folder (empty files, not the game), picked through the system folder picker.
    for folder in ["GLOBAL", "TRACKS", "CARS", "FRONTEND", "LANGUAGES"]:
        adb("shell", "mkdir", "-p", f"/sdcard/MyNFS/{folder}")
    adb("shell", "touch", "/sdcard/MyNFS/Speed.exe", "/sdcard/MyNFS/LANGUAGES/English.bin")
    tap("SELECT GAME FOLDER")
    time.sleep(3)
    shot("1b-picker")
    tap("MyNFS")
    tap("USE THIS FOLDER")
    tap("ALLOW")
    time.sleep(8)
    shot("1b2-after-allow")
    print(re.findall(r'text="([^"]+)"', ui()))
    print(adb("shell", "ls", "-R", "/sdcard/nfsmw", "/sdcard/MyNFS", "||", "true"))
    print(adb("shell", "ls", "/sdcard/"))
    print("\n".join(l for l in adb("logcat", "-d").splitlines() if "nfsmw" in l.lower() or "documentsui" in l.lower())[-4000:])
    assert "Select your game folder" not in ui(), "still on the folder screen"
    assert "Speed.exe" in adb("shell", "ls", "/sdcard/nfsmw"), "not moved"
    shot("1c-play")
    # The next start goes straight to the menu.
    adb("shell", "am", "force-stop", PKG)
    adb("shell", "am", "start", "-n", f"{PKG}/{NS}.LauncherActivity")
    time.sleep(7)
    assert "Select your game folder" not in ui()
    shot("1d-second-start")
    for number, tab in enumerate(["SETTINGS", "CONTROLS", "CREDITS"], 2):
        tap(tab)
        shot(f"{number}-{tab.lower()}")
    tap("CONTROLS")
    tap("Touch layout")
    tap("Xbox")
    assert "Xbox" in ui(), "the chosen layout is not shown"
    tap("Touch layout")
    tap("SimGamelabs")
    adb("shell", "am", "start", "-n", f"{PKG}/{NS}.PreviewActivity")
    time.sleep(4)
    shot("5-touch-layout")
finally:
    log = adb("logcat", "-d")
    open("shots/logcat.txt", "w", encoding="utf-8").write(log)
assert "FATAL EXCEPTION" not in log, log[log.index("FATAL EXCEPTION"):][:3000]
