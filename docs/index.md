---
layout: default
title: Nerd Fonts Forge
---

Automated [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts) builds from versioned custom sources.
Add any OTF, TTF or BDF font repository, pin the versions you want, and get patched fonts,
dependency previews and a release bundle.

**[Download the latest nerd-font-forge-fonts bundle](https://github.com/seppulcro/nerd-font-forge/releases/latest)** · **[Add a source font with a PR](https://github.com/seppulcro/nerd-font-forge/new/main/sources?filename=my-font.yaml&value=name%3A%20my-font%0Aversion%3A%201.0.0%0Asource%3A%0A%20%20repo%3A%20owner/font-repo%0A%20%20tag%3A%20%22v%7Bversion%7D%22%0A%20%20asset%3A%20font-%7Bversion%7D.tar.gz%0Afonts%3A%0A%20%20-%20%7B%20size%3A%20Regular%2C%20file%3A%20Font-Regular.otf%20%7D%0A%20%20%23%20BDF%20sources%20are%20converted%20to%20outlines%20automatically%3A%0A%20%20%23%20-%20%7B%20size%3A%20Bitmap%2C%20file%3A%20Font-Bitmap.bdf%20%7D%0A%23%20Optional%20extra%20icons%2C%20pinned%20to%20a%20repository%20release%3A%0Aicon_source%3A%0A%20%20repo%3A%20vorillaz/devicons%0A%20%20tag%3A%20devicons-v2.4.0%0Aicons%3A%0A%20%20-%20%7B%20codepoint%3A%200xE90E%2C%20name%3A%20claude%2C%20path%3A%20claude-icon.svg%20%7D%0A)**

## Source catalog

### [spleen](https://github.com/fcambus/spleen) <small>2.3.0</small>

![spleen and its glyph dependencies, with versions](assets/spleen-preview.png)

[spleen source archive](https://github.com/seppulcro/nerd-font-forge/releases/latest/download/spleen-v2.3.0.zip)
