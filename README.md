# RTS Telugu Classic 0.1

Open Try-RTS.html in a modern browser. It includes the font and runs offline. Paste Telugu or select a sample. The dark panel contains the same Unicode characters. The browser uses OpenType ccmp to display their RTS readings.

For desktop use, open RTSTeluguClassic-Italic.ttf and choose Install. Restart your editor, select existing Unicode Telugu text and choose RTS Telugu Classic (Italic) for the Telugu or complex-script font. Try అమ్మ → amma, తెలుగు → telugu, శ్రీ → SrI. Switch back to a normal Telugu font to see the original. Search and copy use the source characters. This reader does not convert English input into Telugu.

## Coverage

Classic uses case-sensitive spellings based on the reverse mappings at https://github.com/miriyald/chandam/blob/beta/Chandam.Indic/Transliteration/RtsTable.cs . Anusvara is M even when pronounced n or m. Telugu digits use ASCII shapes. The rare vocalic vowel extensions use Ru, ~l and ~L. This is a spelling aid, not a pronunciation dictionary. Historical letters, special marks, joiner sequences and apps without appropriate shaping support may display incorrectly.

## Build

Use Python 3.10+ and fonttools (tested with 4.61.1). From this directory run:

    python build.py classic.json
    python test.py
    python package_demo.py

The glyph tests require Linux libharfbuzz.so.0. The optional browser_test.py uses Playwright and /usr/bin/chromium. Generated combinations test shaping and are not a corpus of real words. For another reader edition copy classic.json, change its family and spellings, then pass that file to build.py. The same Latin outlines are reused. The demo and regression tests target Classic.

## Font credits

Gentium Plus Italic from https://github.com/google/fonts/tree/main/ofl/gentiumplus
Copyright (c) 2003-2022 SIL International, with Reserved Font Names "Gentium" and "SIL".
This project subsets the Latin outlines, replaces the layout rules, and adds Telugu mappings under a new name. Both fonts and the font build sources are distributed under the SIL Open Font License 1.1. Keep OFL.txt with redistributed fonts.
