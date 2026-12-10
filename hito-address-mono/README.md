# Hito Address Mono — 0.202

A font combining **Hito Mono letters and punctuation** with **Hito Sans tabular (`tnum`) digits**, with monospaced letters and digits and half-width numeric separators.

## Preview

![Hito Address Mono tabular digits, source comparison and character grid](proofs/digits-and-grid.png)

[All nine weights](proofs/all-weights.png) · [Half-width number separators](proofs/number-separators.png)

## Included

- Nine upright weights: Thin 100, ExtraLight 200, Light 300, Regular 400, Medium 500, Semibold 600, Bold 700, ExtraBold 800, Black 900.
- 27 files in `fonts/`: TTF, WOFF, WOFF2 for each weight.
- `hito-address-mono.css`, an interactive `specimen.html`, and rendered `proofs/`.
- Build, validation and rendering scripts; design records, source hashes and export checksums.

## Characters and spacing

Exactly 96 encoded characters: **U+0020–U+007E** (A–Z, a–z, 0–9, all ASCII punctuation and space) plus **U+202F NARROW NO-BREAK SPACE**, and an unencoded missing-glyph symbol. No accented letters or other scripts are included.

Letters, punctuation and regular space retain Hito Mono's shapes. Period and comma are recentered into half-width cells without shrinking their shapes. Digits come from the corresponding Hito Sans weight's **tabular (`tnum`) glyphs**, with the baseline and cap height matched to Mono. All digits share a horizontal scale at each weight and are centered individually; heavy weights are narrowed as needed to retain at least 20 units of sidebearing. The zero is Hito Sans's **unslashed zero** and the **1 has a bottom bar**. These shapes are baked into the default digits; consumers do not need to enable `tnum`.

At 1000 units/em, letters, digits, regular space and other punctuation advance **600 units (0.6 em)**. Period `.`, comma `,`, and U+202F advance **300 units (0.3 em)**. Font metadata identifies the mixed advances rather than claiming fixed pitch. Kerning, ligatures and alternate substitutions are absent from the font itself. Out-of-range characters use the application's fallback fonts.

Use the new space for number grouping: **`1 234 567.89`** or **`1 234 567,89`**. In HTML write `1&#x202F;234&#x202F;567.89`; in JavaScript use `"1\u202F234\u202F567.89"`. It is exactly half the regular space width. Its Unicode no-break behavior is interpreted by the host application's text layout.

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

- Exact ASCII-plus-U+202F coverage; 600-unit text advances and 300-unit separator advances.
- Preserved Mono outlines and placement for 83 non-digit ASCII characters; translated period/comma shapes.
- Empty narrow-space glyph and an exact 1:2 narrow/regular-space width ratio.
- All ten transformed Sans tabular digit outlines, actual `tnum` source selection, centering and cap-height scale; the 1 is verified to differ from the proportional form.
- Horizontal and vertical outline bounds.
- Font names, weight classes, mixed-pitch flags, attribution and style linking.
- **248,832 character-pair shaping checks**, including U+202F, with kerning, ligature and tabular-number features requested, plus 108 formatted-number sample checks.
- Export outline parity and input hashes.

`proofs/all-weights.png` shows all nine weights; `proofs/digits-and-grid.png` compares the source digits, cell alignment and 12–36 px samples. `proofs/number-separators.png` compares regular and narrow number grouping across all nine weights. Proofs use HarfBuzz and FreeType. These are unhinted development fonts; native macOS/Windows installation has not been tested.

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
