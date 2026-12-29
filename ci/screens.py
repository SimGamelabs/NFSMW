"""Opens every menu tab and the touch layout on the emulator, saves screenshots and fails on a crash."""
import os, re, struct, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mkpe

PKG = os.environ.get("PKG", "com.nfsmw.androidevolved.pl")
NS = "com.nfsmw.androidevolved"
DOCS = os.environ.get("DOCS") == "1"


def adb(*args, binary=False):
    out = subprocess.run(["adb", *args], check=True, capture_output=True).stdout
    return out if binary else out.decode(errors="replace")


def shot(name):
    with open(f"shots/{name}.png", "wb") as f:
        f.write(adb("exec-out", "screencap", "-p", binary=True))


def ui():
    adb("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return adb("shell", "cat", "/sdcard/ui.xml")


def picture(w, h, colour):
    """A plain BMP; Android decodes by content, so the file name may say .png or .jpg."""
    rows = bytes(colour[::-1]) * w
    rows = (rows + bytes(-len(rows) % 4)) * h
    return b"BM" + struct.pack("<IHHIIiiHHIIiiII", 54 + len(rows), 0, 0, 54, 40, w, h, 1, 24, 0, len(rows), 0, 0, 0, 0) + rows


def tap(text):
    for _ in range(5):
        screen = ui()
        match = (re.search(r'text="%s"[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"' % re.escape(text), screen, re.I)
                 or re.search(r'text="%s[^"]*"[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"' % re.escape(text), screen, re.I))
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
    adb("shell", "touch", "/sdcard/MyNFS/LANGUAGES/English.bin")
    if DOCS:
        adb("shell", "touch", "/sdcard/MyNFS/Speed.exe")
    else:
        # Speed.exe stand-in with one icon of our own (a green square), to see that the app shows the exe's icon.
        with tempfile.TemporaryDirectory() as temp:
            exe = os.path.join(temp, "Speed.exe")
            open(exe, "wb").write(mkpe.build())
            adb("push", exe, "/sdcard/MyNFS/Speed.exe")
            # The player's own logo and backdrop, travelling inside the game folder: plain red and plain purple.
            for name, content in [("sim_icon.png", picture(64, 64, (220, 20, 30))),
                                  ("sim_background.jpg", picture(320, 180, (110, 40, 160)))]:
                path = os.path.join(temp, name)
                open(path, "wb").write(content)
                adb("push", path, f"/sdcard/MyNFS/{name}")
    tap("SELECT GAME FOLDER")
    time.sleep(3)
    shot("1b-picker")
    tap("MyNFS")
    tap("USE THIS FOLDER")
    tap("ALLOW")
    time.sleep(8)
    assert "Select your game folder" not in ui(), "still on the folder screen"
    assert "Speed.exe" in adb("shell", "ls", "/sdcard/nfsmw"), "not moved"
    shot("1c-play")
    # The next start goes straight to the menu.
    adb("shell", "am", "force-stop", PKG)
    adb("shell", "am", "start", "-n", f"{PKG}/{NS}.LauncherActivity")
    time.sleep(7)
    assert "Select your game folder" not in ui()
    shot("1d-second-start")
    if not DOCS:
        # A picked background (put where the picker would save it): a plain blue-to-orange picture.
        w, h = 320, 180
        rows = b"".join(bytes((200 - 200 * x // w, 90, 40 + 200 * x // w)) * 1 for _ in range(h) for x in range(w))
        bmp = b"BM" + struct.pack("<IHHIIiiHHIIiiII", 54 + len(rows), 0, 0, 54, 40, w, h, 1, 24, 0, len(rows), 0, 0, 0, 0) + rows
        with tempfile.TemporaryDirectory() as temp:
            path = os.path.join(temp, "bg.bmp")
            open(path, "wb").write(bmp)
            adb("push", path, "/data/local/tmp/bg.bmp")
        adb("shell", "run-as", PKG, "cp", "/data/local/tmp/bg.bmp", "files/background.img")
        adb("shell", "am", "force-stop", PKG)
        adb("shell", "am", "start", "-n", f"{PKG}/{NS}.LauncherActivity")
        time.sleep(7)
        shot("1e-own-background")
        tap("SETTINGS")
        tap("Background picture")
        shot("1f-background-dialog")
        tap("Default")
        assert "Default" in ui()
        tap("PLAY")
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
    if DOCS:   # the release's menu APK: PLAY must say there is no game, not crash
        adb("shell", "am", "force-stop", PKG)
        adb("shell", "am", "start", "-n", f"{PKG}/{NS}.LauncherActivity")
        time.sleep(7)
        # "PLAY" is on the tab and on the button below it: the button comes last.
        found = re.findall(r'text="PLAY"[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', ui())
        assert len(found) == 2, found
        x1, y1, x2, y2 = map(int, found[-1])
        adb("shell", "input", "tap", str((x1 + x2) // 2), str((y1 + y2) // 2))
        time.sleep(2)
        assert "Menu preview" in ui()
        shot("6-menu-apk-play")
finally:
    log = adb("logcat", "-d")
    open("shots/logcat.txt", "w", encoding="utf-8").write(log)
assert "FATAL EXCEPTION" not in log, log[log.index("FATAL EXCEPTION"):][:3000]
