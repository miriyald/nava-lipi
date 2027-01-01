# Nava Lipi 0.2

Created by **Dileep Miriyala** with development assistance from **Astra**.

[Try the live reader](https://miriyald.github.io/nava-lipi/) · [Download the offline reader](https://raw.githubusercontent.com/miriyald/nava-lipi/main/Try-Nava-Lipi.html)

Paste Telugu once, then switch styles. Each font uses the same Gentium Plus Italic letterforms. The original Unicode stays intact for search and copying.

| Download | రాముడు | సీత | ఇష్టం | మంచి |
| --- | --- | --- | --- | --- |
| [Classic](https://miriyald.github.io/nava-lipi/NavaLipi-Italic.ttf) | rAmuDu | sIta | ishTaM | maMchi |
| [Easy](https://miriyald.github.io/nava-lipi/NavaLipiEasy-Italic.ttf) | raamuḍu | seeta | ishṭam | manchi |
| [Phonetic](https://miriyald.github.io/nava-lipi/NavaLipiPhonetic-Italic.ttf) | rāmuḍu | sīta | iṣṭaṁ | maṁci |

Open Try-Nava-Lipi.html locally to use all three styles offline. For desktop use, install the desired TTF, restart your editor and choose Nava Lipi (Classic), Nava Lipi Easy or Nava Lipi Phonetic for the Telugu text. Switch back to a Telugu font to see the original script.

Easy simplifies long vowels to aa, ee and oo, merges శ and ష as sh and uses n for ం before selected consonants such as చ and ట, otherwise m. Phonetic uses vowel length marks and distinguishes ś and ṣ. These are experimental reading conventions. Neither edition predicts every spoken pronunciation.

## Coverage

Classic uses case-sensitive spellings based on the reverse mappings at https://github.com/miriyald/chandam/blob/beta/Chandam.Indic/Transliteration/RtsTable.cs . Anusvara is M even when pronounced n or m. Telugu digits use ASCII shapes. The rare vocalic vowel extensions use Ru, ~l and ~L. This is a spelling aid, not a pronunciation dictionary. Historical letters, special marks, joiner sequences and apps without appropriate shaping support may display incorrectly.

## Build

Use Python 3.10+ and fonttools (tested with 4.61.1). From this directory run:

    python build.py
    python test.py
    python package_demo.py

The glyph tests require Linux libharfbuzz.so.0. The optional browser_test.py uses Playwright and /usr/bin/chromium. Generated combinations test shaping and are not a corpus of real words. For another reader edition copy classic.json, change its family and spellings, then pass that file to build.py. The same Latin outlines are reused. The regression suite checks all three profiles.

## Font credits

Gentium Plus Italic from https://github.com/google/fonts/tree/main/ofl/gentiumplus
Copyright (c) 2003-2022 SIL International, with Reserved Font Names "Gentium" and "SIL".
This project subsets the Latin outlines, replaces the layout rules, and adds Telugu mappings under a new name. All fonts and the font build sources are distributed under the SIL Open Font License 1.1. Keep OFL.txt with redistributed fonts.

## Builds and publishing

GitHub Actions builds and tests pull requests, pushes to main and version tags. Run the Nava Lipi workflow manually on main to redeploy the [reader](https://miriyald.github.io/nava-lipi/) after choosing GitHub Actions under Settings → Pages → Source. A pushed tag such as `v0.2.0` publishes a GitHub Release with the fonts, license and offline bundle. Update the font and reader version before tagging a new version.
