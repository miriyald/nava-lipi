# Nava Lipi Writer 0.2 preview

[Try Writer](https://miriyald.github.io/nava-lipi/writer/) · [Download the font](https://miriyald.github.io/nava-lipi/writer/NavaLipiWriter-Regular.ttf)

Created by Dileep Miriyala with development assistance from Astra.

Install NavaLipiWriter-Regular.ttf, restart your editor and apply Nava Lipi Writer to a Roman RTS passage. Try typing `amma`, `telugu`, `namaskAraM`, `SrI`, `strI` and `kRshNa`. Use an English keyboard with automatic capitalization and smart punctuation disabled. Switch to your regular font for English words.

The original characters stay Roman for copying and searching. Use **Copy Telugu** on the preview page to get Telugu Unicode for messaging, searching and sharing without installing the font. **Copy RTS** returns the typed source. Both operate locally.

## Development phases

1. Parse the shared Chandam-compatible RTS tokens in rts.js and shape individual vowel forms with HarfBuzz.
2. Build composite glyphs for consonant pairs and selected longer clusters. Use Tiro's spacing classes to position consecutive syllables. Verify glyph components, offsets and advances against native shaping of the keyboard's Unicode output.
3. Test the installable font in Chromium, publish the comparison page and automate the build.
4. Add 13 longer conjuncts from Chandam samples, handle explicit joining with ^ and carry Tiro spacing across subjoined marks. Verify the Writer preview in Chromium and DOCX rendering through LibreOfficeDev 26.8 headless on Linux. Microsoft Word, macOS and mobile editors remain untested.

## Literature checks

The optional test reads five files from [Chandam.Samples at c0f1206](https://github.com/miriyald/chandam/tree/c0f1206fc97cb3cfcf2b5ce4ae965c9e3e900181/Chandam.Samples). Pass that directory to the test after building Writer.

    python writer/test_writer.py /path/to/chandam/Chandam.Samples

The check extracts distinct runs of Telugu characters from Vemana, Sumati, Bhaskara, SriKalaHadteeswara and Kumara. It includes source metadata and fragments. It verifies each reading against the original Unicode text and compares glyph components, positions and advances with Tiro Telugu. At this revision, 4,184 strings passed. Eleven require explicit separators to disambiguate the Classic spelling. For example, type `an^ka` for అన్క and `anka` for అంక. Type `a_i` for అఇ and `ai` for ఐ. The normal offline build tests 51 focused examples as well as the generated cases.

Writer requires OpenType ccmp support and consistent styling across a word. Selected longer conjuncts are listed in build_writer.py. Other long sequences can split into smaller groups. Text engines may separate punctuation, split runs or disable features. Control characters such as #, _, ^ and & are RTS instructions. The font does not distinguish English prose from RTS. Some spacing pairs can differ from native Telugu. Tests use a generated sample, including artificial inputs, and suppress diagnostic dotted circles on isolated marks.

## Build from the repository root

Use Node.js and Python 3.12 with fonttools 4.61.1 and uharfbuzz 0.52.0. Install uharfbuzz in a separate environment for Writer or after building the Reader fonts, since it changes fontTools packing.

    python writer/build_writer.py
    python writer/test_writer.py

For the optional browser checks, run python writer/browser_check.py with Playwright and /usr/bin/chromium. Clipboard operations use a test double.

The source is [Tiro Telugu Regular](https://github.com/google/fonts/tree/main/ofl/tirotelugu) from the Indigo Project. Copyright 2020 The Indigo Project Authors. Writer uses the original outlines with new composite glyphs, character mapping and OpenType tables. Both fonts and the Writer font sources are licensed under the SIL Open Font License 1.1. Include writer/OFL.txt with redistributed fonts.
