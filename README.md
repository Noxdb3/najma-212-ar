
# Najma 212

<img width="2560" height="1280" alt="01-banner" src="https://github.com/user-attachments/assets/fa21582c-98e0-4f9d-a798-7e50308301c6" />

<img width="2560" height="1280" alt="05-arabic-banner" src="https://github.com/user-attachments/assets/55daeb42-ed56-4a65-8b6b-3dbb8f5ce4bd" />


**One star. Four letters. A whole typeface.**

Najma 212 is a Moroccan variable display typeface inspired by the star on the national flag. It began with four letters drawn from that star (M, O, R and C) and grew into a family for Latin, Arabic and Tifinagh, the script of Amazigh.

*Najma* means “star” in Arabic, and *212* is Morocco’s dialling code. With sharp angles, pointed terminals and weights from 300 to 700, it is made for posters, headlines, logos and anything else that should feel unmistakably Moroccan.

[Try the typeface](https://najma.lachkar.me/#tester) · [Explore glyphs](https://najma.lachkar.me/#glyphs) · [Website repository](https://github.com/artpumpkin/najma-212-site) · [Specimen PDF](https://najma.lachkar.me/assets/Najma-212.pdf)

## New in version 1.1

- Arabic: all letter forms, tachkil (vowel marks), numbers and punctuation, plus پ چ ژ ڤ ڨ ڭ گ.
- Shorter R, M and W, so stacked lines no longer collide. The long versions are in Stylistic Set 2 (`ss02`), or use the `long` class.
- A lighter Regular for everyday text, and a new SemiBold at about the weight of the old Regular.
- Every letter redrawn to sit on the same lines.
- 34 new symbols, including ₿ ₹ № √ ∑ π ↔ ✓ ♥ and ۞.
- 682 characters. Nothing from version 1.0 was removed.
- A matching monospace family for code, terminals and aligned text.

Updating will change how existing designs look, because letter shapes, weights and spacing are different.

## Weights

<img width="2560" height="1600" alt="02-weights" src="https://github.com/user-attachments/assets/0214b052-6d2a-4395-ae3f-e0325b5fe5a4" />

<img width="2560" height="1600" alt="06-arabic-weights" src="https://github.com/user-attachments/assets/cefc5c15-136b-4faf-9129-2e56e824ff8a" />


## Characters

### Latin

<img width="2560" height="1600" alt="03-latin" src="https://github.com/user-attachments/assets/9c35b23f-f59d-4886-86ac-3f6ab9387b2e" />


### Arabic

<img width="2560" height="1600" alt="07-arabic-alphabet" src="https://github.com/user-attachments/assets/d02b6351-4c17-4769-b26b-b75c80211998" />


<img width="2560" height="1600" alt="08-arabic-harakat" src="https://github.com/user-attachments/assets/1f728106-a39a-4afa-8ebd-c8a5c5106e97" />



### Tifinagh

<img width="2560" height="1600" alt="04-tifinagh" src="https://github.com/user-attachments/assets/79f8c4f8-33d1-4a18-a9f4-d526fc451c7b" />

## Monospace version available only in releases 

<img width="2560" height="1280" alt="najma212-mono-banner" src="https://github.com/user-attachments/assets/5da1f898-87d5-4ff7-a7d0-b198de01b1fb" />

## Install

[Download the variable TTF](https://github.com/artpumpkin/najma-212/raw/refs/heads/main/release/Najma212-Variable.ttf) and open it in your system font manager. Choose **Najma 212 Variable** in your application. The [release directory](release/) also includes static Light, Regular, SemiBold and Bold fonts.

## Web specimen

Keep [najma.css](release/najma.css) beside [the variable WOFF2](release/Najma212-Variable.woff2). Load the stylesheet and apply the `najma` class. The `signature` class activates the joined MOROCCO lettering.
### Najma 212:
```html
<link rel="stylesheet" href="release/najma.css">
<h1 class="najma signature">MOROCCO</h1>
<p class="najma" lang="zgh">ⵜⴰⵎⴰⵣⵉⵖⵜ</p>
<p class="najma" lang="ar" dir="rtl">مرحبا بكم</p>
```
### Najma 212 mono:
```html
<link rel="stylesheet" href="fonts/najma-mono.css">

<pre><code>const country = "Morocco";</code></pre>
```

## Build from source

Use Python 3.13 in a virtual environment. Run `python -m pip install -r requirements.txt` followed by these commands in this directory:

```sh
python build.py
python najma_mono.py release/Najma212-Variable.ttf
python -m unittest discover -s tests -v
```

The build writes the variable and static fonts to `release/`, the masters to `masters/` and generates the designspace at the repository root. The mono builder writes its fonts to `fonts/`. To check Arabic shaping and mark placement, install the HarfBuzz command-line tools (including `hb-shape`) and run `python testmarks.py`; missing glyphs fail the check, while mark-overlap findings are reported for review.

## Credits and use

Original MOROCCO lettering (M, O, R and C) by [Fahim Islam](https://x.com/Fah1m_1slam). Typeface extension and motion by [Salah Eddine Lachkar](https://www.instagram.com/artpumpkin/). [Project on Behance](https://www.behance.net/gallery/260264849/Najma-212-A-Moroccan-Typeface-for-Latin-and-Tifinagh).

Monospace lettering by [Noxdb3](https://github.com/Noxdb3).

Najma 212 is **free for personal and commercial use**, including logos, merchandise and web embedding. No credit is required. Please link to this repository instead of sharing the files. See the [Najma 212 Free Use License](LICENSE.txt) for restrictions on resale, redistribution and modification of the fonts.
