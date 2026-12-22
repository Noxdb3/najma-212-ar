# Najma 212

<img width="2560" height="1280" alt="MOROCCO in Najma 212, red on black" src="https://github.com/user-attachments/assets/fd5aa9dd-e1c1-42df-ac9e-0cc4bde51dbc" />

**One star. Four letters. A whole typeface.**

Najma 212 is a Moroccan variable display typeface inspired by the star on the national flag. It began with four letters drawn from that star (M, O, R and C) and grew into a family for both Latin and Tifinagh, the script of Amazigh.

*Najma* means “star” in Arabic, and *212* is Morocco’s dialling code. With sharp angles, pointed terminals and weights from 300 to 700, it is made for posters, headlines, logos and anything else that should feel unmistakably Moroccan.

[Try the typeface](https://najma.lachkar.me/#tester) · [Explore glyphs](https://najma.lachkar.me/#glyphs) · [Website repository](https://github.com/artpumpkin/najma-212-site) · [Specimen PDF](https://najma.lachkar.me/assets/Najma-212.pdf)

## Weights

<img width="2560" height="1600" alt="02-weights" src="https://github.com/user-attachments/assets/2aa6d80c-5bf5-4a1e-abba-48247e03a01b" />

## Characters

<img width="2560" height="1600" alt="04-tifinagh" src="https://github.com/user-attachments/assets/b9fecf9c-c0e3-4b4a-949d-e8904661f8b7" />

<img width="2560" height="1600" alt="03-latin" src="https://github.com/user-attachments/assets/ab59484e-b96f-453a-b2a8-75cd0e5a6d25" />

## Install

[Download the variable TTF](https://github.com/artpumpkin/najma-212/raw/refs/heads/main/release/Najma212-Variable.ttf) and open it in your system font manager. Choose **Najma 212 Variable** in your application. The [release directory](release/) also includes the font ttf file.
## Web specimen

Keep [najma.css](release/najma.css) beside [the variable WOFF2](release/Najma212-Variable.woff2). Load the stylesheet and apply the `najma` class. The `signature` class activates the joined MOROCCO lettering.

```html
<link rel="stylesheet" href="release/najma.css">
<h1 class="najma signature">MOROCCO</h1>
<p class="najma" lang="zgh">ⵜⴰⵎⴰⵣⵉⵖⵜ</p>
```

## Build from source

Use Python 3.13 in a virtual environment. Run `python -m pip install -r requirements.txt` followed by `python build.py` in this directory. The build writes the masters, variable fonts and static exports to `release/` and generates the designspace at the repository root.

## Credits and use

Original MOROCCO lettering (M, O, R and C) by [Fahim Islam](https://x.com/Fah1m_1slam). Typeface extension and motion by [Salah Eddine Lachkar](https://x.com/lachkarme). [Project on Behance](https://www.behance.net/gallery/260264849/Najma-212-A-Moroccan-Typeface-for-Latin-and-Tifinagh).

Najma 212 is **free for personal and commercial use**, including logos, merchandise and web embedding. No credit is required. Please link to this repository instead of sharing the files. See the [Najma 212 Free Use License](LICENSE.txt) for restrictions on resale, redistribution and modification of the fonts.
