# Najma 212

<img width="2560" height="1280" alt="01-banner" src="documentation/01-banner.png" />

<img width="2560" height="1280" alt="05-arabic-banner" src="documentation/05-arabic-banner.png" />


**One star. Four letters. A whole typeface.**

Najma 212 is a Moroccan variable display typeface inspired by the star on the national flag. It began with four letters drawn from that star (M, O, R and C) and grew into a family for Latin, Arabic and Tifinagh, the script of Amazigh.

*Najma* means “star” in Arabic, and *212* is Morocco’s dialling code. With sharp angles, pointed terminals and weights from 300 to 700, it is made for posters, headlines, logos and anything else that should feel unmistakably Moroccan.

[Try the typeface](https://najma.lachkar.me/#tester) · [Explore glyphs](https://najma.lachkar.me/#glyphs) · [Website repository](https://github.com/artpumpkin/najma-212-site) · [Specimen PDF](https://najma.lachkar.me/assets/Najma-212.pdf)

## New in version 1.2.1

- Cleaner sources. Accented and dotted letters are built from shared parts, so a change to one letter reaches every version of it. Kerning is in groups.
- The variable font is 41% smaller: 239 KB instead of 406 KB.
- Arabic vowel marks attach to a lone tatweel (ـَ), and marks above a letter no longer overlap when one below comes between them.
- The letters are the same as in version 1.2, and spacing between two letters differs by 10 units at most (0.6% of the letter size).
- **Najma 212 Mono v1.2.1:** updated monospace companion in [fonts/mono](fonts/mono) with a variable font (weight 300 to 700), five static weights (Light to Bold), coding ligatures (`<=` `>=` `!=` `->` `=>`), and proportional joined Arabic.

## New in version 1.2

- Five letters for Malay in Arabic script (Jawi): ڠ ݢ ۏ ڽ ٴ
- Letters for Hausa, Fulah, Yoruba, Bambara, Dyula and Akan (Twi and Fanti): Ɓɓ Ɗɗ Ƙƙ Ƴƴ Ɲɲ Ɔɔ Ǹǹ ʼ and the mark ◌̩
- Accents now stack correctly on letters that already carry one, such as ẹ́ and ą̃.
- Released under the SIL Open Font License, with editable UFO sources.
- Vietnamese: every letter, including ơ ư ả ế ộ ữ.
- Urdu: ٹ ڈ ڑ ں ھ ہ ۂ ۃ ے ۓ and the full stop ۔
- Persian and Urdu digits: ۰۱۲۳۴۵۶۷۸۹
- Naira, cedi and dong signs: ₦ ₵ ₫
- The Arabic letter ى now joins to a letter after it.
- 816 characters. The letters, widths and line height from version 1.1 have not changed, so existing layouts stay the same.

**Updating from version 1.1:** remove the old fonts first. The variable font used to appear in menus as "Najma 212 Variable" and is now "Najma 212", so choose it again in documents that used the old name. Font files moved from `release/` to `fonts/`. Links to the old files still work with the `v1.1` tag in place of `main`.

## New in version 1.1

- Arabic: all letter forms, tachkil (vowel marks), numbers and punctuation, plus پ چ ژ ڤ ڨ ڭ گ.
- Shorter R, M and W, so stacked lines no longer collide. The long versions are in Stylistic Set 2 (`ss02`), or use the `long` class.
- A lighter Regular for everyday text, and a new SemiBold at about the weight of the old Regular.
- Every letter redrawn to sit on the same lines.
- 34 new symbols, including ₿ ₹ № √ ∑ π ↔ ✓ ♥ and ۞.

Updating from version 1.0 will change how existing designs look, because letter shapes, weights and spacing are different.

## Weights

<img width="2560" height="1600" alt="02-weights" src="documentation/02-weights.png" />

<img width="2560" height="1600" alt="06-arabic-weights" src="documentation/06-arabic-weights.png" />


## Characters

### Latin

<img width="2560" height="1600" alt="03-latin" src="documentation/03-latin.png" />


### Arabic

<img width="2560" height="1600" alt="07-arabic-alphabet" src="documentation/07-arabic-alphabet.png" />


<img width="2560" height="1600" alt="08-arabic-harakat" src="documentation/08-arabic-harakat.png" />



### Tifinagh

<img width="2560" height="1600" alt="04-tifinagh" src="documentation/04-tifinagh.png" />

## Install

[Download the variable font](https://github.com/artpumpkin/najma-212/raw/refs/heads/main/fonts/variable/Najma212%5Bwght%5D.ttf) and open it in your system font manager, then choose **Najma 212**. Static Light, Regular, Medium, SemiBold and Bold fonts are in [fonts/ttf](fonts/ttf). Install either the variable font or the static ones, not both.

## Use on the web

Keep [najma.css](fonts/webfonts/najma.css) beside the variable WOFF2 in [fonts/webfonts](fonts/webfonts), load the stylesheet and apply the `najma` class. The `signature` class activates the joined MOROCCO lettering, and `long` gives the long R, M and W.

```html
<link rel="stylesheet" href="fonts/webfonts/najma.css">
<h1 class="najma signature">MOROCCO</h1>
<p class="najma" lang="zgh">ⵜⴰⵎⴰⵣⵉⵖⵜ</p>
<p class="najma" lang="ar" dir="rtl">مرحبا بكم</p>
```

## Najma 212 Mono

**Version:** 1.2.1 (`Version 1.201` in font metadata)

<img width="2560" height="1280" alt="09-mono" src="documentation/09-mono.png" />

A variable font and five static weights, Light to Bold, in [fonts/mono](fonts/mono). Latin, Tifinagh and signs sit on a 680-unit cell; `<=` `>=` `!=` `->` `=>` draw two cells wide (turn off with `calt`). **Arabic is not monospaced**: it keeps the widths, joining, vowel mark positions and kerning of Najma 212, thinned to match the Latin. Terminals force every character into cells, so Arabic will not look right there; use it in editors, documents and on the web.

The sources are in `sources/mono/`: `build_mono.py` writes one UFO per weight and builds the fonts. It overwrites the UFOs, so make lasting changes in the script or upstream. The variable font is in `fonts/mono/variable/` (weight 300 to 700). It is drawn point by point from three masters in `sources/mono/variable/`, so details differ slightly from the static fonts. Arabic is proportional in it too. Install either the variable font or the static ones, not both.

### Use Najma 212 Mono on the web

Keep [najma-mono.css](fonts/mono/webfonts/najma-mono.css) beside the WOFF2 files in [fonts/mono/webfonts](fonts/mono/webfonts), load the stylesheet and apply `najma-mono-variable` (for the variable font) or `najma-mono` (for the static weights).

```html
<link rel="stylesheet" href="fonts/mono/webfonts/najma-mono.css">
<pre class="najma-mono-variable"><code>const country = "Morocco"; // 0123456789</code></pre>
```

## Build from source

With Python 3.13:

```sh
python3 -m venv venv
. venv/bin/activate
pip install -r requirements.txt
./build.sh
```

The letters are drawn in Python, in `sources/drawing/`. The script writes one UFO per weight and a designspace to `sources/`, then [gftools builder](https://github.com/googlefonts/gftools) makes the fonts in `fonts/`. In the UFOs, accented and dotted letters are components with anchors, and kerning is in groups. `./build.sh` then runs `python3 sources/mono/build_mono.py` to generate the monospace UFOs in `sources/mono/` and build the monospace fonts in `fonts/mono/`. To build only from the UFOs, run `gftools builder sources/config.yaml`.

To check Arabic vowel marks, install HarfBuzz (`hb-shape`) and run `python sources/testmarks.py`. It lists marks that touch, for review.

To validate the built fonts, run:

```sh
python -m unittest discover -s tests -v
```

## Credits

Typeface by [Salah Eddine Lachkar](https://www.instagram.com/artpumpkin/). Original MOROCCO lettering (M, O, R and C) by Fahim Islam ([Instagram](https://www.instagram.com/fah1m_visuals/), [TikTok](https://www.tiktok.com/@fah1m_visuals)). [Project on Behance](https://www.behance.net/gallery/260264849/Najma-212-A-Moroccan-Typeface-for-Latin-and-Tifinagh). Monospace specimen and repository packaging by [Noxdb3](https://github.com/Noxdb3).

AI tools were used to help build this font.

## License

Najma 212 is free to use, study, change and share under the [SIL Open Font License, Version 1.1](OFL.txt).
