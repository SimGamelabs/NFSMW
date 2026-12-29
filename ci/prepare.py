"""CI only: drop the native build (it needs code translated from a player's own game) and add the preview screen."""
import pathlib, re, shutil, sys

root = pathlib.Path(sys.argv[1])
# --menu-apk: the APK attached to releases. No game code, its own package name, and PLAY says so.
menu_apk = "--menu-apk" in sys.argv
gradle = root / "android/app/build.gradle"
text = gradle.read_text(encoding="utf-8")
text, outer = re.subn(r"(?m)^    externalNativeBuild \{ cmake \{ path .*$\n", "", text)
text, inner = re.subn(r"(?ms)^        externalNativeBuild \{ cmake \{ arguments .*?\} \}\n", "", text)
assert outer == 1 and inner == 1, (outer, inner)
if menu_apk:
    text, renamed = re.subn(r"(?m)^(        applicationId .*)$", r"\1\n        applicationIdSuffix '.menupreview'", text)
    assert renamed == 1
gradle.write_text(text, encoding="utf-8")

if menu_apk:
    launcher = root / "android/app/src/main/java/com/nfsmw/androidevolved/LauncherActivity.java"
    code = launcher.read_text(encoding="utf-8")
    start = "    private void launch() {\n"
    assert code.count(start) == 1
    code = code.replace(start, start + '''        if (!new File(getApplicationInfo().nativeLibraryDir, "libnfsmw_android.so").isFile()) {
            message("Menu preview", "This APK has only the menu, not the game. Build the game APK on a PC from your "
                    + "own copy (see the README).");
            return;
        }
''')
    launcher.write_text(code, encoding="utf-8")
    manifest = root / "android/app/src/main/AndroidManifest.xml"
    text = manifest.read_text(encoding="utf-8")
    assert text.count('android:label="NFS Most Wanted"') == 1
    manifest.write_text(text.replace('android:label="NFS Most Wanted"', 'android:label="NFSMW menu preview"'), encoding="utf-8")
    sys.exit(0)

java = root / "android/app/src/debug/java/com/nfsmw/androidevolved"
java.mkdir(parents=True)
shutil.copy(pathlib.Path(__file__).with_name("Preview.java"), java / "PreviewActivity.java")
(root / "android/app/src/debug/AndroidManifest.xml").write_text(
    '<manifest xmlns:android="http://schemas.android.com/apk/res/android"><application>'
    '<activity android:name=".PreviewActivity" android:exported="true" android:screenOrientation="sensorLandscape"/>'
    '</application></manifest>\n', encoding="utf-8")
