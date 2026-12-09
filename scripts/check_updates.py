#!/usr/bin/env python3
"""Check configured source repositories for newer releases and update their YAML definitions."""
from pathlib import Path
import json
import re
import urllib.request
import yaml

ROOT = Path(__file__).resolve().parents[1]


def latest(repo: str) -> str:
    request = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases/latest", headers={"Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(request) as response:
        return json.load(response)["tag_name"]


changed = []
for path in sorted((ROOT / "sources").glob("*.yaml")):
    config = yaml.safe_load(path.read_text())
    current = str(config["version"])
    latest_version = latest(config["source"]["repo"]).lstrip("v")
    text = path.read_text()
    if latest_version != current:
        text = re.sub(r"^version:.*$", f"version: {latest_version}", text, count=1, flags=re.M)
        changed.append(f"{path.stem}: {current} -> {latest_version}")
    icon_source = config.get("icon_source")
    if icon_source:
        latest_tag = latest(icon_source["repo"])
        if latest_tag != icon_source["tag"]:
            text = text.replace(f"  tag: {icon_source['tag']}", f"  tag: {latest_tag}", 1)
            changed.append(f"{path.stem} icons: {icon_source['tag']} -> {latest_tag}")
    path.write_text(text)
print("\n".join(changed))
