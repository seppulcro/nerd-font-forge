---
name: Add or update a source font
about: Point the forge at another font repository or release
labels: font-source
---

## Source definition

- `sources/<name>.yaml` added or updated:
- Font repository and release tag:
- Reason / notes:

## Checklist

- [ ] The YAML lists every source font file to patch (OTF/TTF or BDF).
- [ ] `icon_source.repo` and `icon_source.tag` are pinned if extra icons are used.
- [ ] I reviewed the build artifact and `dist/<name>-preview.png` from this PR.

Merging to `main` builds and publishes the release automatically.
