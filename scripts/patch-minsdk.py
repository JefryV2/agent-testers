"""Move expo.android.minSdkVersion into expo-build-properties, where prebuild reads it.

Some apps declare minSdkVersion inside expo.android in app.json, a field Expo ignores:
a fresh `expo prebuild` then emits the default (24) and the manifest merger fails against
libraries that need 26 (androidx.health.connect). Usage:

    python3 scripts/patch-minsdk.py <project dir>
"""
import json
import pathlib
import sys


def main() -> int:
    target = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    path = target / "app.json"
    if not path.exists():
        print("patch-minsdk: no app.json, nothing to do")
        return 0
    data = json.loads(path.read_text(encoding="utf-8"))
    expo = data.get("expo") or data
    android = expo.get("android") or {}
    want = android.get("minSdkVersion")
    if want is None:
        print("patch-minsdk: no expo.android.minSdkVersion, nothing to do")
        return 0
    android.pop("minSdkVersion", None)
    plugins = list(expo.get("plugins") or [])
    kept, entry = [], None
    for item in plugins:
        if isinstance(item, list) and item and item[0] == "expo-build-properties":
            entry = item
        else:
            kept.append(item)
    if entry is None:
        entry = ["expo-build-properties"]
    settings = entry[1] if len(entry) > 1 and isinstance(entry[1], dict) else {}
    settings.setdefault("android", {})["minSdkVersion"] = want
    entry = ["expo-build-properties", settings]
    kept.append(entry)
    expo["plugins"] = kept
    data["expo"] = expo
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"patch-minsdk: expo-build-properties android.minSdkVersion={want}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())