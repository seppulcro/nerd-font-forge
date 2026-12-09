#!/usr/bin/env python3
"""Build one configured source font with this checkout's Nerd Fonts patcher and icon sources."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
import yaml

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / "upstream" / "nerd-fonts"
sys.path.insert(0, str(ROOT / "scripts"))
from bdf_to_ttf import convert as bdf_to_ttf
from add_icons import make_icon_font
from fontTools.ttLib import TTFont


def download(url: str, target: Path):
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request(url, headers={"User-Agent": "nerd-font-forge/1.0"})
        with urllib.request.urlopen(request) as response, target.open("wb") as out:
            shutil.copyfileobj(response, out)


def normalize_names(path: Path, family: str):
    font = TTFont(path)
    full = f"{family} Regular"
    ps = f"{family.replace(' ', '')}-Regular"
    for record in font["name"].names:
        if record.nameID in (1, 16, 21):
            value = family
        elif record.nameID in (2, 17, 22):
            value = "Regular"
        elif record.nameID == 4:
            value = full
        elif record.nameID in (3, 6):
            value = ps
        else:
            continue
        record.string = value.encode(record.getEncoding(), errors="replace")
    font.save(path)


def build(source_name: str):
    config = yaml.safe_load((ROOT / "sources" / f"{source_name}.yaml").read_text())
    version = str(config["version"])
    source = config["source"]
    work = ROOT / ".build" / source_name
    work.mkdir(parents=True, exist_ok=True)
    asset_name = source["asset"].format(version=version)
    asset = work / asset_name
    tag = source.get("tag", "v{version}").format(version=version)
    download(f"https://github.com/{source['repo']}/releases/download/{tag}/{asset_name}", asset)
    extracted = work / "src"
    if extracted.exists():
        shutil.rmtree(extracted)
    extracted.mkdir()
    with tarfile.open(asset) as archive:
        archive.extractall(extracted, filter="data")
    roots = list(extracted.iterdir())
    source_root = roots[0] if len(roots) == 1 and roots[0].is_dir() else extracted
    out = work / "out"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()

    icons = []
    icon_source = config.get("icon_source", {})
    for icon in config.get("icons", []):
        target = work / "icons" / f"{icon['name']}.svg"
        if "url" in icon:
            url = icon["url"]
        else:
            url = f"https://raw.githubusercontent.com/{icon_source['repo']}/{icon_source['tag']}/packages/core/export-files/font/{icon['path']}"
        download(url, target)
        icons.append((icon, target))

    custom_font = work / "custom-icons.ttf"
    make_icon_font([(int(str(icon["codepoint"]), 0), icon["name"], svg) for icon, svg in icons], custom_font)

    outputs = []
    for entry in config["fonts"]:
        size = entry["size"]
        original = source_root / entry["file"]
        if original.suffix == ".bdf":
            prepared = work / f"{original.stem}.ttf"
            bdf_to_ttf(original, prepared)
            original = prepared
        family = f"{config.get('family', source_name.title())} Nerd Font {size}"
        before = set(out.iterdir())
        subprocess.run([
            "fontforge", "-script", str(UPSTREAM / "font-patcher"), "--complete", "--mono", "--makegroups", "0",
            "--extension", "ttf", "--custom", str(custom_font), "--name", family, "--outputdir", str(out), str(original),
        ], check=True, cwd=UPSTREAM)
        created = set(out.iterdir()) - before
        if len(created) != 1:
            raise RuntimeError(f"Expected one output for {size}, got {[p.name for p in created]}")
        target = out / f"{family.replace(' ', '')}-Regular.ttf"
        created.pop().rename(target)
        normalize_names(target, family)
        outputs.append(target)

    dist = ROOT / "dist" / source_name
    dist.mkdir(parents=True, exist_ok=True)
    zip_path = dist / f"{source_name}-v{version}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in outputs:
            archive.write(path, path.name)
        for license_path in source_root.glob("LICENSE*"):
            archive.write(license_path, license_path.name)
    metadata = {
        "source": source_name,
        "version": version,
        "patcher": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=UPSTREAM, text=True).strip(),
        "fonts": [p.name for p in outputs],
    }
    (dist / f"{source_name}-v{version}.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(zip_path)
    from preview import main as render_preview
    render_preview(source_name)


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "spleen")
