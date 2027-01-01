"""Compare three released proof artifacts. Requires Git history and Chandam.Samples."""
import json
import re
import subprocess
import sys
from collections import Counter
from io import BytesIO
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
REVISIONS = ['e571955c6fe5ed3b8481bb82182765bc02684b6c',
             '9d09d5a71937593c1e814342295d90941f3eab27',
             'd0f8cb679ca4a04b3c87229e64973566eb78f2f9']
profile = json.loads((ROOT/'classic.json').read_text())
words = Counter()
for name in ['Vemana','Sumati','Bhaskara','SriKalaHadteeswara','Kumara']:
    text = (Path(sys.argv[1])/(name+'.cs')).read_text(encoding='utf8')
    words.update(re.findall('[ఀ-౿]+',text))

def expected(word):
    units = re.findall(r'[క-హ](?:్[క-హ])*[ా-్ౢౣ]?[ఁంః]?|[అ-ఔౠౡ][ఁంః]?|.',word)
    assert ''.join(units)==word
    result = []
    for unit in units:
        body = unit.rstrip('ఁంః')
        result.append(''.join((profile['consonants']|profile['symbols']|profile['signs'])[ch]
                              for ch in body) +
                      ('a' if body[-1] in profile['consonants'] else '') +
                      ''.join(profile['symbols'][ch] for ch in unit[len(body):]))
    return result

print('Revision   distinct  total occurrences  bytes')
for revision in REVISIONS:
    binary = subprocess.check_output(['git','show',revision+':learn/NavaLipiLearn-POC.ttf'],cwd=ROOT)
    face = TTFont(BytesIO(binary))
    font = hb.Font(hb.Face(binary))
    def labels(word):
        buf = hb.Buffer()
        buf.add_str(word)
        buf.script = 'Telu'
        buf.guess_segment_properties()
        hb.shape(font,buf)
        output = []
        for info in buf.glyph_infos:
            glyph = face['glyf'][face.getGlyphName(info.codepoint)]
            output.append(''.join(chr(int(c.glyphName[4:])) for c in getattr(glyph,'components',[])
                                  if c.glyphName.startswith('hint')))
        return output
    passed = [w for w in words if labels(w)==expected(w)]
    print(revision[:7],f'{len(passed)}/{len(words)}',f'{sum(words[w] for w in passed)}/{words.total()}',len(binary))
