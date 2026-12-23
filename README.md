# Najma 212

A Moroccan variable display typeface for Latin, Arabic and Tifinagh. The weight axis runs from 300 to 700.

[Try the typeface](https://najma.lachkar.me/#tester) · [Explore glyphs](https://najma.lachkar.me/#glyphs) · [Website repository](https://github.com/artpumpkin/najma-212-site) · [Specimen PDF](https://najma.lachkar.me/assets/Najma-212.pdf)

## Install

[Download the variable TTF](https://github.com/artpumpkin/najma-212/raw/refs/heads/main/release/Najma212-Variable.ttf) and open it in your system font manager. Choose **Najma 212 Variable** in your application. The [release directory](release/) also includes static Light, Regular, SemiBold and Bold fonts.

## New in version 1.1

- Arabic: all letter forms, tachkil (vowel marks), numbers and punctuation, plus پ چ ژ ڤ ڨ ڭ گ.
- Shorter R, M and W, so stacked lines no longer collide. The long versions are in Stylistic Set 2 (`ss02`), or use the `long` class.
- A lighter Regular for everyday text, and a new SemiBold at about the weight of the old Regular.
- Every letter redrawn to sit on the same lines.
- 34 new symbols, including ₿ ₹ № √ ∑ π ↔ ✓ ♥ and ۞.
- 682 characters. Nothing from version 1.0 was removed.

Updating will change how existing designs look, because letter shapes, weights and spacing are different.

## Web specimen

Keep [najma.css](release/najma.css) beside [the variable WOFF2](release/Najma212-Variable.woff2). Load the stylesheet and apply the `najma` class. The `signature` class activates the joined MOROCCO lettering.

```html
<link rel="stylesheet" href="release/najma.css">
<h1 class="najma signature">MOROCCO</h1>
<p class="najma" lang="zgh">ⵜⴰⵎⴰⵣⵉⵖⵜ</p>
<p class="najma" lang="ar" dir="rtl">مرحبا بكم</p>
```

## Build from source

Use Python 3.13 in a virtual environment. Run `python -m pip install -r requirements.txt` followed by `python build.py` in this directory. The build writes the variable and static fonts to `release/`, the masters to `masters/` and generates the designspace at the repository root.

## Credits and use

Original MOROCCO lettering (M, O, R and C) by [Fahim Islam](https://x.com/Fah1m_1slam). Typeface extension and motion by [Salah Eddine Lachkar](https://www.instagram.com/artpumpkin/). [Project on Behance](https://www.behance.net/gallery/260264849/Najma-212-A-Moroccan-Typeface-for-Latin-and-Tifinagh).

Najma 212 is **free for personal and commercial use**, including logos, merchandise and web embedding. No credit is required. Please link to this repository instead of sharing the files. See the [Najma 212 Free Use License](LICENSE.txt) for restrictions on resale, redistribution and modification of the fonts.
