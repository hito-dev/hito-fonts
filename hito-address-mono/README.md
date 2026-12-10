# Hito Address Mono — 0.2

A fixed-width ASCII font combining **Hito Mono letters and punctuation** with **Hito Sans digits**.

## Included

- Nine upright weights: Thin 100, ExtraLight 200, Light 300, Regular 400, Medium 500, Semibold 600, Bold 700, ExtraBold 800, Black 900.
- 27 files in `fonts/`: TTF, WOFF, WOFF2 for each weight.
- `hito-address-mono.css`, an interactive `specimen.html`, and rendered `proofs/`.
- Build, validation and rendering scripts; design records, source hashes and export checksums.

## Characters and spacing

Exactly 95 encoded characters: **U+0020–U+007E** (A–Z, a–z, 0–9, all ASCII punctuation and space), plus an unencoded missing-glyph symbol. No accented letters or other scripts are included.

Letters, punctuation and space retain Hito Mono's outlines and positioning. Digits come from the corresponding Hito Sans weight, with the baseline and cap height matched to Mono. All digits share a horizontal scale at each weight and are centered individually; Bold through Black are narrowed enough to retain at least 20 units of sidebearing. The zero is Hito Sans's **unslashed zero**.

Every glyph advances **600 units at 1000 units/em (0.6 em)**. Kerning, ligatures and alternate substitutions are absent from the font itself, so equal-width behavior does not depend on CSS. Out-of-range characters use the application's fallback fonts and are not guaranteed to match this grid.

## Use

Install the TTF files for desktop applications. Regular and Bold are style-linked; all weights share the **Hito Address Mono** typographic family.

For websites, keep the stylesheet beside its `fonts/` directory:

```html
<link rel="stylesheet" href="hito-address-mono.css">
<code class="hito-address-mono">0xAbCdEf0123456789</code>
```

```css
.address {
  font-family: "Hito Address Mono", ui-monospace, monospace;
  font-weight: 400;
  font-synthesis: none;
}
```

Open `specimen.html` locally to try all weights, reading sizes and light/dark backgrounds.

## Validation

`validation.json` checks all nine weights in all three formats:

- Exact ASCII coverage and 600-unit advances, including space.
- Preserved Mono outlines for all 85 non-digit characters.
- All ten transformed Sans digit outlines, centering and cap-height scale.
- Horizontal and vertical outline bounds.
- Font names, weight classes, fixed-pitch flags, attribution and style linking.
- **243,675 ASCII-pair shaping checks** with kerning, ligature and tabular-number features requested.
- Export outline parity and input hashes.

`proofs/all-weights.png` shows all nine weights; `proofs/digits-and-grid.png` compares the source digits, cell alignment and 12–36 px samples. Proofs use HarfBuzz and FreeType. These are unhinted development fonts; native macOS/Windows installation has not been tested.

## Rebuild

Use the Python 3.12 environment described in the [root README](../README.md#build-and-validate). The root build command builds both source families first:

```sh
python build.py --validate --proofs
```

Or, after rebuilding Sans and Mono, run from this directory:

```sh
python build.py
python validate.py
python render.py
```

The builder reads the sibling families' TTF files and writes the fonts, CSS, design records and checksums. Keep the repository structure when rebuilding.

## Licence

SIL Open Font License 1.1. [OFL.txt](OFL.txt) retains the Geist and Inter copyright notices. Hito Mono derives from Geist Mono; Hito Sans derives from GroundState Sans and Inter. Upstream provenance is recorded in the sibling families' `source/` directories.
