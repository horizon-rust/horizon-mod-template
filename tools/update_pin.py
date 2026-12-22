#!/usr/bin/env python3
"""Move this template to another Horizon build.

    python3 tools/update_pin.py            the current Nightly's build
    python3 tools/update_pin.py <commit>   a build with an sdk-<commit> release
    python3 tools/update_pin.py --check    the pins agree with the fetched SDK (after `cargo horizon-mod check`)

The game version, Horizon commit and mixins revision in horizon-mod.toml come from that build's sdk.json, and the
README's mentions follow. `cargo horizon-mod check` then fetches the SDK itself and verifies its signature.
"""
import json
import pathlib
import re
import sys
import tomllib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RELEASES = "https://github.com/horizon-rust/horizon/releases/download"


def pins(sdk):
    found = {"game": sdk["build"]["game"], "horizon": sdk["build"]["commit"], "mixins": sdk["mixins"]["rev"]}
    # The values reach files and a branch name, and this copy of sdk.json isn't verified yet.
    for key, form in {"game": r"[0-9][0-9A-Za-z.-]*", "horizon": r"[0-9a-f]{40}", "mixins": r"[0-9a-f]{40}"}.items():
        if not re.fullmatch(form, found[key]):
            sys.exit(f"sdk.json: unexpected {key} {found[key]!r}")
    return found


def main():
    manifest = ROOT / "horizon-mod.toml"
    text = manifest.read_text()
    native = tomllib.loads(text)["native"]
    old = {key: native[key] for key in ("game", "horizon", "mixins")}
    argument = sys.argv[1] if len(sys.argv) > 1 else None

    if argument == "--check":
        sdk = pins(json.loads((ROOT / ".horizon/sdk/sdk.json").read_text()))
        if sdk != old:
            sys.exit(f"horizon-mod.toml pins {old}, its SDK is {sdk}: run python3 tools/update_pin.py {sdk['horizon']}")
        if old["horizon"] not in (ROOT / "README.md").read_text():
            sys.exit(f"README.md doesn't name the pinned build: run python3 tools/update_pin.py {old['horizon']}")
        return

    if argument and not re.fullmatch(r"[0-9a-f]{40}", argument):
        sys.exit("write the build's full commit (40 hex digits)")
    release = f"sdk-{argument}" if argument else "nightly"
    with urllib.request.urlopen(f"{RELEASES}/{release}/sdk.json", timeout=60) as response:
        sdk = json.load(response)
    new = pins(sdk)
    for key, value in new.items():
        text = re.sub(rf'^{key} = ".*"$', f'{key} = "{value}"', text, count=1, flags=re.M)
    manifest.write_text(text)

    readme = ROOT / "README.md"
    line = (f"> **Pinned Horizon build:** `{new['horizon'][:7]}`, Minecraft {new['game']}, {sdk['build']['date']} "
            f"([SDK release](https://github.com/horizon-rust/horizon/releases/tag/sdk-{new['horizon']})).")
    text = re.sub(r"^> \*\*Pinned Horizon build:\*\*.*$", line, readme.read_text(), count=1, flags=re.M)
    text = re.sub(r"(rustup toolchain install) [0-9.]+", rf"\g<1> {sdk['toolchain']['rust']}", text)
    readme.write_text(text.replace(old["horizon"], new["horizon"]))
    print(f"{old['horizon'][:7]} ({old['game']}) -> {new['horizon'][:7]} ({new['game']})")


if __name__ == "__main__":
    main()
