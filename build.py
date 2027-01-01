"""Build one reader profile with the common Latin outlines."""
import json
import sys
from pathlib import Path
from fontTools import subset
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph


def build(profile):
    p = json.loads(Path(profile).read_text())
    font = TTFont("GentiumPlus-Italic.ttf", recalcTimestamp=False)
    options = subset.Options()
    options.glyph_names = True
    options.drop_tables += ["GSUB", "GPOS", "GDEF", "Silt"]
    options.name_IDs = [0, 13, 14]
    subsetter = subset.Subsetter(options)
    subsetter.populate(unicodes=[u for u in font.getBestCmap()
                                if u < 0x370 or 0x1E00 <= u < 0x2070])
    subsetter.subset(font)
    family = p["family"]
    stem = family.replace(" ", "") + "-Italic"
    for key, value in {1:family, 2:"Italic", 3:"0.200;NVAL;"+stem,
                       4:family+" Italic", 5:"Version 0.200", 6:stem,
                       8:"Nava Lipi", 9:"Dileep Miriyala",
                       11:"https://github.com/miriyald/nava-lipi",
                       10:"Created by Dileep Miriyala with development assistance from Astra. " "Telugu Unicode reader derived from Gentium Plus Italic"}.items():
        font["name"].setName(value, key, 3, 1, 0x409)
    font["head"].fontRevision = 0.2
    font["OS/2"].achVendID = "NVAL"
    font["OS/2"].usMaxContext = 2
    cmap = font.getBestCmap()

    def latin(s):
        return " ".join(cmap[ord(c)] for c in s) or "NULL"

    def token(c):
        return "rts%04X" % ord(c)

    for char in [*p["consonants"], *p["signs"], *p["symbols"], None]:
        name = token(char) if char else "inherent"
        font["glyf"][name] = Glyph()
        font["hmtx"][name] = (0, 0)
        if char:
            for table in font["cmap"].tables:
                if table.isUnicode():
                    table.cmap[ord(char)] = name
    # Keep the implicit vowel distinct from Latin 'a' and independent అ.
    rules = ["languagesystem DFLT dflt; languagesystem tel2 dflt; languagesystem telu dflt;",
             "feature ccmp {"]
    rules.append("lookup Expand {")
    for c, s in p["consonants"].items():
        rules.append(f"sub {token(c)} by {latin(s)} inherent;")
    rules.append("} Expand; lookup JoinAI { sub rts0C46 rts0C56 by rts0C48; } JoinAI; lookup Override {")
    for c in p["signs"]:
        rules.append(f"sub inherent {token(c)} by {token(c)};")
    rules.append("} Override; lookup Resolve {")
    rules.append(f"sub inherent by {latin(p['inherent'])};")
    for c, s in (p["signs"] | p["symbols"]).items():
        if c == "ం" and p.get("nasal_n_before"):
            continue
        rules.append(f"sub {token(c)} by {latin(s)};")
    rules.append("} Resolve; } ccmp;")
    # HarfBuzz processes ccmp per syllable. Read the next onset after shaping.
    if p.get("nasal_n_before"):
        initials = sorted({p["consonants"][c][0] for c in p["nasal_n_before"]})
        following = latin(initials)
        rules.append("feature rlig {")
        rules.append(f"lookup Nasal {{ sub {token('ం')}' [{following}] by n; }} Nasal;")
        rules.append(f"sub {token('ం')} by m;")
        rules.append("} rlig;")
    addOpenTypeFeaturesFromString(font, "\n".join(rules))
    font["OS/2"].recalcUnicodeRanges(font)
    font["OS/2"].recalcAvgCharWidth(font)
    font.save(stem + ".ttf")


if __name__ == "__main__":
    for profile in sys.argv[1:] or ["classic.json", "easy.json", "phonetic.json"]:
        build(profile)
