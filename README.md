# Hito Fonts

Hito Sans, Hito Mono and Hito Address Mono for Hito apps, websites and documents. This repository contains font files, source inputs, build tools, specimens and validation reports.

| Family | Weights | Formats | Package |
| --- | --- | --- | --- |
| Hito Sans 0.2 | 100–900 | TTF, WOFF, WOFF2 | [hito-sans](hito-sans/) |
| Hito Mono 0.2 | 100–900 | TTF, WOFF, WOFF2 | [hito-mono](hito-mono/) |
| Hito Address Mono 0.202 | 100–900 | TTF, WOFF, WOFF2 | [hito-address-mono](hito-address-mono/) |

Each family includes nine upright weights: **Thin 100, ExtraLight 200, Light 300, Regular 400, Medium 500, Semibold 600, Bold 700, ExtraBold 800, Black 900**. There are 81 distributable font files in total.

Address Mono contains printable ASCII (U+0020–U+007E) plus U+202F NARROW NO-BREAK SPACE: English letters, punctuation and regular space from Hito Mono, with tabular (`tnum`) digits from Hito Sans, including the bottom-bar 1. Text uses 0.6-em cells; periods, commas and U+202F use half-width 0.3-em cells for compact numeric formatting.

These are development releases. The family READMEs describe design changes, checks and known limitations. No GitHub release or version tag has been created by this import.

## Address Mono preview

Hito Sans tabular digits, including the bottom-bar **1**, combined with Hito Mono letters.

![Hito Address Mono tabular digits, source comparison and character grid](hito-address-mono/proofs/digits-and-grid.png)

[All nine weights](hito-address-mono/proofs/all-weights.png) · [Half-width number separators](hito-address-mono/proofs/number-separators.png)

## Use

Install TTF files from each package's `fonts/` folder for desktop use, or bundle them in applications. Use WOFF2 for websites. Copy the relevant fonts and their OFL notice into consuming projects and record the version used.

For websites, keep each stylesheet beside its `fonts/` directory:

```html
<link rel="stylesheet" href="hito-sans/hito-sans.css">
<link rel="stylesheet" href="hito-mono/brand-mono.css">
<link rel="stylesheet" href="hito-address-mono/hito-address-mono.css">
```

```css
body { font-family: "Hito Sans", system-ui, sans-serif; }
code, pre { font-family: "Hito Mono", ui-monospace, monospace; }
.address { font-family: "Hito Address Mono", ui-monospace, monospace; }
```

Open each family's `specimen.html` to inspect all nine weights locally. Sans includes outlined and editable wordmarks. Address Mono includes digit-source and fixed-grid proofs. GroundState fonts are maintained in the separate [GroundState repository](https://github.com/herbstephens/GroundState); its Sans transformations are retained here as a build stage.

## Build and validate

From the repository root, using Python 3.12:

```sh
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python build.py --validate --proofs
```

The root command builds Sans, Mono, then Address Mono. Omit the flags for fonts only. Keep the repository structure when rebuilding: the family scripts use shared `font_utils.py` and `proof_utils.py`. Build inputs are pinned locally; no download is needed. Family-specific commands:

- [Hito Sans build and validation](hito-sans/README.md#rebuild)
- [Hito Mono build and validation](hito-mono/README.md#rebuild)
- [Hito Address Mono build and validation](hito-address-mono/README.md#rebuild)

The scripts use the variable inputs in `source/` and regenerate static references, fonts, CSS and SHA256 manifests. Proofs use bundled Hito Sans for labels, HarfBuzz for shaping and FreeType for rasterization on every platform. Validation reports cover all 27 faces, including 330,057 character-pair grid checks across Mono and Address Mono.

## Licence

Font software is licensed under **SIL Open Font License 1.1**; see [LICENSE](LICENSE). Retain each family's copyright and licence notices when redistributing:

- Hito Sans derives from [GroundState Sans](https://github.com/herbstephens/GroundState) and [Inter by Rasmus Andersson and the Inter Project Authors](https://github.com/rsms/inter). See [hito-sans/OFL.txt](hito-sans/OFL.txt).
- Hito Mono derives from Geist Mono. See [hito-mono/OFL.txt](hito-mono/OFL.txt) and the upstream notices in `hito-mono/source/`.
- Hito Address Mono combines both derivatives. Its [OFL notice](hito-address-mono/OFL.txt) retains both upstream attributions.
- Mono's original build/validation scripts and specimen have the separate MIT terms in [hito-mono/LICENSE-BUILD.txt](hito-mono/LICENSE-BUILD.txt). The root font licence does not replace that notice.
