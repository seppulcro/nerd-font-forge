# Nerd Fonts Forge

Build custom [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts) from versioned source definitions.
Point at any OTF, TTF or BDF font repository, choose the patcher/glyph versions, and get reproducible builds,
previews and a single **`nerd-font-forge-fonts`** release bundle.

**[Browse the catalog](https://seppulcro.github.io/nerd-font-forge/)** ·
**[Latest bundle](https://github.com/seppulcro/nerd-font-forge/releases/latest)** ·
**[Add a source font](https://github.com/seppulcro/nerd-font-forge/new/main/sources?filename=my-font.yaml&value=name%3A%20my-font%0Aversion%3A%201.0.0%0Asource%3A%0A%20%20repo%3A%20owner/font-repo%0A%20%20tag%3A%20%22v%7Bversion%7D%22%0A%20%20asset%3A%20font-%7Bversion%7D.tar.gz%0Afonts%3A%0A%20%20-%20%7B%20size%3A%20Regular%2C%20file%3A%20Font-Regular.otf%20%7D%0A%20%20%23%20BDF%20sources%20are%20converted%20to%20outlines%20automatically%3A%0A%20%20%23%20-%20%7B%20size%3A%20Bitmap%2C%20file%3A%20Font-Bitmap.bdf%20%7D%0A%23%20Optional%20extra%20icons%2C%20pinned%20to%20a%20repository%20release%3A%0Aicon_source%3A%0A%20%20repo%3A%20vorillaz/devicons%0A%20%20tag%3A%20devicons-v2.4.0%0Aicons%3A%0A%20%20-%20%7B%20codepoint%3A%200xE90E%2C%20name%3A%20claude%2C%20path%3A%20claude-icon.svg%20%7D%0A)**

## Current sources

| Source | Version | Extra icons | Preview |
|---|---|---|---|
| [Spleen](https://github.com/fcambus/spleen) | 2.3.0 | `vorillaz/devicons` devicons-v2.4.0 | [dependency preview](https://github.com/seppulcro/nerd-font-forge/releases/latest/download/spleen-preview.png) |

Spleen includes all six sizes (5x8, 6x12, 8x16, 12x24, 16x32, 32x64), one **Regular** style per size, plus
Claude (`U+E90E`), Claude Code (`U+E90F`) and Kimi (`U+E91D`).

![Spleen and every glyph dependency, with versions](https://github.com/seppulcro/nerd-font-forge/releases/latest/download/spleen-preview.png)

## How it works

```mermaid
flowchart LR
    subgraph Sources["Versioned sources"]
        A["sources/*.yaml<br/>font repo + release"]
        B["icon_source<br/>repo + release"]
        C["upstream/nerd-fonts<br/>pinned submodule"]
    end
    A --> D["Forge builder<br/>BDF → outlines when needed"]
    B --> E["Custom icon TTF"]
    C --> F["Nerd Fonts patcher<br/>+ bundled glyph sets"]
    D --> F
    E --> F
    F --> G["Per-source fonts<br/>metadata + dependency preview"]
    G --> H["nerd-font-forge-fonts<br/>versioned release bundle"]
    H --> I["Jekyll Pages catalog<br/>built from release assets"]
```

- `upstream/nerd-fonts` is a submodule pinned to **v3.5.1**. Update it with a PR to change the patcher and all
  bundled glyph dependencies together.
- `VERSION` is the bundle's semantic version. Bump it with a PR to publish `v<VERSION>` and
  `nerd-font-forge-fonts-v<VERSION>.zip`; each source archive keeps its own upstream version.
- `sources/*.yaml` defines each source repository, release asset, font files and optional extra-icon release.
- Pull requests build every configured source and upload artifacts. Merging to `main` publishes one
  `nerd-font-forge-fonts` bundle containing all source archives, metadata and previews.
- Weekly automation opens PRs for new source-font releases, devicons releases and Nerd Fonts submodule releases.
- GitHub Pages lists the current sources and their previews and provides an **Add a source font** link.

## Build locally

Requires Python 3 and FontForge with Python bindings.

```sh
git clone --recurse-submodules https://github.com/seppulcro/nerd-font-forge.git
cd nerd-font-forge
./build.sh
```

`build.sh` builds every source by default and writes each archive, metadata and preview to `dist/<source>/`.
Pass one or more names to build only those, e.g. `./build.sh spleen`.

## Add a source font

Open a PR with `sources/<name>.yaml`:

```yaml
name: example
version: 1.2.3
source:
  repo: owner/example-font
  tag: "v{version}"        # omit if upstream uses v<version>
  asset: example-{version}.tar.gz
fonts:
  - { size: Regular, file: Example-Regular.otf }
  - { size: Large, file: Example-Large.bdf }  # BDF is converted to outlines automatically

# Optional: extra monochrome SVG icons from an exact repository release.
icon_source:
  repo: vorillaz/devicons
  tag: devicons-v2.4.0
icons:
  - { codepoint: 0xE90E, name: claude, path: claude-icon.svg }
```

No workflow edits are needed: the build discovers every YAML file in `sources/`. Review the PR artifact and its
`dist/<name>-preview.png`; merging publishes it in the next bundle.
