# Nava Lipi Learn · Proof 02

Proof 02 adds క్ష్మీ and related forms. Replace the earlier POC font and restart your editor. The offline preview uses the new font automatically.

Created by Dileep Miriyala with development assistance from Astra.

Open Try-Learn.html in a modern browser to test the actual embedded font offline. The preview contains only the original Telugu string. Classic RTS hints are part of the font glyphs.

Install NavaLipiLearn-POC.ttf and restart your editor. Select existing Telugu Unicode text and choose **Nava Lipi Learn POC** as the complex-script or Telugu font. Start at 20–24 pt with automatic line spacing. The editable sample uses regular Tiro Telugu on its first comparison line. If Tiro is unavailable, your system may substitute another Telugu font there.

The hints follow written units. For example, అమ్మ reads a + mma. They do not represent spoken syllable boundaries. This proof uses Gentium Plus Italic at 59% of the Tiro Telugu em. It includes independent vowels, consonants, vowel signs, anusvara and a small selection of conjuncts. It requires Telugu OpenType shaping with tel2 and ccmp. Unlisted combinations may remain unannotated, or render incorrectly. Apps and fixed line heights can affect results. Microsoft Word compatibility is unverified.

The proof and the font sources are distributed under SIL Open Font License 1.1. Keep both included licenses with the font. The original Tiro Telugu outlines are copyright 2020 The Indigo Project Authors. The original Gentium Plus Italic outlines are copyright 2003–2022 SIL International.

## Rebuild from the repository root

Use Python 3.12 with fonttools 4.61.1, uharfbuzz 0.52.0 and python-docx 1.2.0.

    python learn/build.py
    python learn/test_learn.py
    python learn/preview.py
    python learn/sample.py

Optional browser checks require Playwright and Chromium at /usr/bin/chromium. Run python learn/browser_test.py.
