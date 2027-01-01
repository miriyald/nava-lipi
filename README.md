# Nava Lipi · Reader 0.3

Created by **Dileep Miriyala** with development assistance from **Astra**.

[Learn dual-script font](https://miriyald.github.io/nava-lipi/learn/) · [Blog post](https://miriyald.github.io/nava-lipi/blog/) · [Technical preprint](https://miriyald.github.io/nava-lipi/paper/)

[Try the live reader](https://miriyald.github.io/nava-lipi/) · [Download the offline reader](https://raw.githubusercontent.com/miriyald/nava-lipi/main/Try-Nava-Lipi.html)

Paste Telugu once, then switch styles. Each font uses the same Gentium Plus Italic letterforms. The original Unicode stays intact for search and copying.

| Download | రాముడు | సీత | ఇష్టం | మంచి |
| --- | --- | --- | --- | --- |
| [Classic](https://miriyald.github.io/nava-lipi/NavaLipi-Italic.ttf) | rAmuDu | sIta | ishTaM | maMchi |
| [Easy](https://miriyald.github.io/nava-lipi/NavaLipiEasy-Italic.ttf) | raamuḍu | seeta | ishṭam | manchi |
| [Phonetic](https://miriyald.github.io/nava-lipi/NavaLipiPhonetic-Italic.ttf) | rāmuḍu | sīta | iṣṭaṁ | maṁci |

Open Try-Nava-Lipi.html locally to use all three styles offline. For desktop use, install the desired TTF, restart your editor and choose Nava Lipi (Classic), Nava Lipi Easy or Nava Lipi Phonetic for the Telugu text. Switch back to a Telugu font to see the original script.

Easy simplifies long vowels to aa, ee and oo, merges శ and ష as sh and uses n for ం before selected consonants such as చ and ట, otherwise m. Phonetic uses vowel length marks and distinguishes ś and ṣ. These are experimental reading conventions. Neither edition predicts every spoken pronunciation.

## Writer preview

[Try Writer](https://miriyald.github.io/nava-lipi/writer/) · [Download Writer](https://miriyald.github.io/nava-lipi/writer/NavaLipiWriter-Regular.ttf) · [Build and limitations](writer/README.md)

Select Roman RTS text and apply Nava Lipi Writer to display Telugu while retaining the original Roman text. The comparison page also offers **Copy Telugu** for Unicode output.

## Learn on the web or offline

In Learn, Roman hints appear above Telugu words. Choose Classic, Easy or Phonetic to change the hints. Turn on **Hide hints**, then tap a word or focus it and press Enter to reveal just that reading. Roman only restores the original single-script view. Learn is a page feature. The three downloadable fonts remain at 0.2.

**RTS typing** is on by default. Switch it off for a native keyboard. With RTS on, use an English keyboard to type `amma`, `telugu` or `namaskAraM`. The box holds real Telugu Unicode. Backspace revises the active RTS word. Moving the cursor ends that word. Native keyboard composition is left to the operating system.

Paste inserts plain text at the cursor or replaces the selection. To transliterate pasted Roman text, select the RTS portion and use **Chandam RTS guide → Convert RTS to Telugu**. Without a selection the whole box is converted, including English words. Clear empties the box and Undo restores it. Text processing runs locally.

The independent Telugu input implementation in [rts.js](rts.js) follows the [Chandam beta RTS table and input rules](https://github.com/miriyald/chandam/tree/beta/Chandam.Wasm/Client/src/transliteration). Use the on-screen switch to change keyboards. Run `node rts_test.cjs` for input checks. The offline build embeds rts.js and learn.js.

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
