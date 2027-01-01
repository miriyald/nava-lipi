"""Check actual glyph sequences with system HarfBuzz on Linux."""
import ctypes as c
import json
from itertools import product
from fontTools.ttLib import TTFont

path = "NavaLipi-Italic.ttf"
tt = TTFont(path)
latin = {v:chr(k) for k,v in tt.getBestCmap().items() if k < 128}
hb = c.CDLL("libharfbuzz.so.0")
ptr = c.c_void_p
for function in ("blob_create_from_file", "face_create", "font_create", "buffer_create"):
    getattr(hb, "hb_" + function).restype = ptr
blob = ptr(hb.hb_blob_create_from_file(path.encode()))
face = ptr(hb.hb_face_create(blob, 0))
font = ptr(hb.hb_font_create(face))
hb.hb_buffer_get_glyph_infos.restype = c.POINTER(c.c_uint32)


def shape(s):
    b = ptr(hb.hb_buffer_create())
    hb.hb_buffer_add_utf8(b, s.encode(), -1, 0, -1)
    hb.hb_buffer_guess_segment_properties(b)
    hb.hb_shape(font, b, None, 0)
    infos = hb.hb_buffer_get_glyph_infos(b, None)
    names = [tt.getGlyphName(infos[i*5]) for i in range(hb.hb_buffer_get_length(b))]
    hb.hb_buffer_destroy(b)
    return "".join(latin.get(n, "["+n+"]") for n in names)


assert tt["name"].getDebugName(1) == "Nava Lipi"
assert tt["name"].getDebugName(9) == "Dileep Miriyala"
assert "Astra" in tt["name"].getDebugName(10)
p = json.load(open("classic.json"))
cases = dict(zip("అమ్మ తెలుగు శ్రీ క్ష మనం నమస్కారం కై కృష్ణ విద్యార్థి పిల్లలు కథలు స్వాగతం భాష శక్తి స్త్రీ చంద్రుడు లక్ష్మి హృదయం పుస్తకం ఔను ఒకటి మంచి పాఠశాల".split(),
                 "amma telugu SrI ksha manaM namaskAraM kai kRshNa vidyArthi pillalu kathalu svAgataM bhAsha Sakti strI chaMdruDu lakshmi hRdayaM pustakaM aunu okaTi maMchi pAThaSAla".split(),strict=True))
cases.update({"కై":"kai", "తెలుగు ABC 123":"telugu ABC 123", "Hello!":"Hello!", "౧౨౩":"123", "ః":"@h"})
consonants = p["consonants"]
for a, b in product([""]+list(consonants), consonants):
    for sign, vowel in ({"":"a"} | p["signs"]).items():
        cases[(a+"్" if a else "")+b+sign] = consonants.get(a,"")+consonants[b]+vowel
errors = [(s,w,got) for s,w in cases.items() if (got:=shape(s)) != w]
print(len(cases), "cases,", len(errors), "errors", errors[:10])
assert not errors
