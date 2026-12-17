"""Install the optional cleat-fgo update UI in the decoded APK before signing."""
import re
import shutil
from pathlib import Path


def main():
    dex = Path("lib/updates.dex")
    if not dex.is_file():
        # Older module releases ship only a shared library.
        return
    root = Path("build/apktool_main")
    manifest = root / "AndroidManifest.xml"
    xml = manifest.read_text(encoding="utf-8")
    permission = "android.permission.REQUEST_INSTALL_PACKAGES"
    if permission not in xml:
        if "<application" not in xml:
            raise ValueError("Missing application in AndroidManifest.xml")
        xml = xml.replace(
            "<application",
            f'<uses-permission android:name="{permission}"/>\n    <application',
            1,
        )
        manifest.write_text(xml, encoding="utf-8")

    # apktool emits smali/ for the first DEX and smali_classesN/ for the rest.
    numbers = [1]
    for entry in root.iterdir():
        if entry.is_file() and entry.suffix == ".dex" and entry.read_bytes() == dex.read_bytes():
            print(f"Android update UI already installed as {entry.name}")
            return
        match = re.fullmatch(r"(?:smali_classes(\d+)|classes(\d+)\.dex)", entry.name)
        if match:
            numbers.append(int(match.group(1) or match.group(2)))
    output = root / f"classes{max(numbers) + 1}.dex"
    shutil.copyfile(dex, output)
    print(f"Packaged the Android update UI as {output.name}")


if __name__ == "__main__":
    main()
