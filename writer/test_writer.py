"""Check Writer against real Telugu shaping, independently of the build."""
from build_writer import BASE, OUT, HERE, Shaper, keyboard, TTFont
import json

native = Shaper(BASE)
writer = Shaper(OUT)
font = TTFont(OUT)
assert font['name'].getDebugName(1)=='Nava Lipi Writer'
assert font['name'].getDebugName(9)=='Dileep Miriyala'
base_count = len(TTFont(BASE).getGlyphOrder())
glyf = font['glyf']

def unpack(roman):
    width, glyphs = writer.shape(roman, 'Latn')
    result = []
    for gid, x, y in glyphs:
        if gid < base_count:
            result.append((gid,x,y))
        else:
            g = glyf[font.getGlyphName(gid)]
            for part in getattr(g, 'components', []):
                result.append((font.getGlyphID(part.glyphName),x+part.x,y+part.y))
    return width, result

def check(roman, telugu):
    actual = unpack(roman)
    expected = native.shape(telugu,'Telu')
    assert actual == expected, (roman,telugu,actual,expected)

keys = keyboard('console.log(JSON.stringify([...rtsKeys]))')
profile = json.loads((HERE.parent/'classic.json').read_text())
initials = list(profile['consonants'].values())
vowels = ['a']+[v for v in profile['signs'].values() if v]
samples = ['telugu','amma','namaskAraM','manchi','rAmuDu','SrI','kRshNa','strI','xa','vidyArthi','lakshmi','pustakaM','sIta','kathalu','padyaM','anTE','ksha','aksharaM','svAgataM','rAshTraM','a@h','aM','k','kA','123']
cases = keyboard('''
const examples = new Set('''+json.dumps(samples)+''');
for (const [key, token] of rtsKeys) {
  examples.add('a'+(key.startsWith('a')?'_':'')+key+(token.pending?'a':''));
}
const initials = '''+json.dumps(initials)+''';
for (const a of ['',...initials])
  for (const b of initials)
    for (const v of '''+json.dumps(vowels)+''') examples.add(a+b+v);
console.log(JSON.stringify([...examples].map(s=>[s,fromRTS(s)])));
''')
errors=[]
for roman,telugu in cases:
    try:
        check(roman,telugu)
    except AssertionError as err:
        errors.append(err.args[0])
print(len(cases), 'comparisons,',len(errors),'differences')
for err in errors[:8]:
    print(err)
assert not errors
