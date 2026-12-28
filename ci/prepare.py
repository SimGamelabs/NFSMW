"""CI only: drop the native build (it needs code translated from a player's own game) and add the preview screen."""
import pathlib, re, shutil, sys

root = pathlib.Path(sys.argv[1])
gradle = root / "android/app/build.gradle"
text = gradle.read_text(encoding="utf-8")
text, outer = re.subn(r"(?m)^    externalNativeBuild \{ cmake \{ path .*$\n", "", text)
text, inner = re.subn(r"(?ms)^        externalNativeBuild \{ cmake \{ arguments .*?\} \}\n", "", text)
assert outer == 1 and inner == 1, (outer, inner)
gradle.write_text(text, encoding="utf-8")

java = root / "android/app/src/debug/java/com/nfsmw/androidevolved"
java.mkdir(parents=True)
shutil.copy(pathlib.Path(__file__).with_name("Preview.java"), java / "PreviewActivity.java")
(root / "android/app/src/debug/AndroidManifest.xml").write_text(
    '<manifest xmlns:android="http://schemas.android.com/apk/res/android"><application>'
    '<activity android:name=".PreviewActivity" android:exported="true" android:screenOrientation="sensorLandscape"/>'
    '</application></manifest>\n', encoding="utf-8")
