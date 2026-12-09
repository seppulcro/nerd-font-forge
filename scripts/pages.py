#!/usr/bin/env python3
"""Generate the Jekyll catalog from source definitions; release previews are downloaded into docs/assets."""
from pathlib import Path
from urllib.parse import quote
import yaml

ROOT = Path(__file__).resolve().parents[1]
repo = "seppulcro/nerd-font-forge"
template = (ROOT / "templates/source.yaml").read_text()
add_source = f"https://github.com/{repo}/new/main/sources?filename=my-font.yaml&value={quote(template)}"
lines = [
    "---",
    "layout: default",
    "title: Nerd Fonts Forge",
    "---",
    "",
    "Automated [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts) builds from versioned custom sources.",
    "Add any OTF, TTF or BDF font repository, pin the versions you want, and get patched fonts,",
    "dependency previews and a release bundle.",
    "",
    f"**[Download the latest nerd-font-forge-fonts bundle](https://github.com/{repo}/releases/latest)** · **[Add a source font with a PR]({add_source})**",
    "",
    "## Source catalog",
    "",
]
for path in sorted((ROOT / "sources").glob("*.yaml")):
    config = yaml.safe_load(path.read_text())
    name = path.stem
    lines += [
        f"### [{name}]({config['source'].get('url', 'https://github.com/' + config['source']['repo'])}) <small>{config['version']}</small>",
        "",
        f"![{name} and its glyph dependencies, with versions](assets/{name}-preview.png)",
        "",
        f"[{name} source archive](https://github.com/{repo}/releases/latest/download/{name}-v{config['version']}.zip)",
        "",
    ]
(ROOT / "docs" / "index.md").write_text("\n".join(lines))
