# Nava Lipi Learn · Proof 03

Proof 03 includes all 1,225 ordered pairs of the 35 RTS consonants and 68 selected longer clusters, including క్ష్మీ. Replace the earlier POC font and restart your editor. The offline preview uses the new font automatically.

Created by Dileep Miriyala with development assistance from Astra.

Open Try-Learn.html in a modern browser to test the actual embedded font offline. The preview contains only the original Telugu string. Classic RTS hints are part of the font glyphs.

Install NavaLipiLearn-POC.ttf and restart your editor. Select existing Telugu Unicode text and choose **Nava Lipi Learn POC** as the complex-script or Telugu font. Start at 20–24 pt with automatic line spacing. The editable sample uses regular Tiro Telugu on its first comparison line. If Tiro is unavailable, your system may substitute another Telugu font there.

The hints follow written units. For example, అమ్మ reads a + mma. They do not represent spoken syllable boundaries. This proof uses Gentium Plus Italic at 59% of the Tiro Telugu em. It includes independent vowels, consonants, vowel signs, anusvara and 1,293 conjuncts. Chandrabindu and visarga are supported on simple letters and selected conjuncts. Automatic line height is larger to accommodate deep forms. The sample document uses 90% line spacing for the displayed examples. It requires Telugu OpenType shaping with tel2 and ccmp. Unlisted combinations may remain unannotated, or render incorrectly. Apps and fixed line heights can affect results. Microsoft Word compatibility is unverified.

The proof and the font sources are distributed under SIL Open Font License 1.1. Keep both included licenses with the font. The original Tiro Telugu outlines are copyright 2020 The Indigo Project Authors. The original Gentium Plus Italic outlines are copyright 2003–2022 SIL International.

## Rebuild from the repository root

Use Python 3.12 with fonttools 4.61.1, uharfbuzz 0.52.0 and python-docx 1.2.0.

    python learn/build.py
    python learn/test_learn.py
    python learn/preview.py
    python learn/sample.py

Optional browser checks require Playwright and Chromium at /usr/bin/chromium. Run python learn/browser_test.py.

## Coverage checks

The automated build checks 45,138 forms and includes word-level and native fallback tests. For an optional check against the five literature collections, use [Chandam.Samples at c0f1206](https://github.com/miriyald/chandam/tree/c0f1206fc97cb3cfcf2b5ce4ae965c9e3e900181/Chandam.Samples).

    python learn/test_learn.py /path/to/Chandam.Samples

This compares actual font output with the independently segmented Telugu source across 4,184 unique Telugu strings including fragments and metadata. It checks written units and their Classic RTS mappings. It does not establish the spoken pronunciation of each word.
