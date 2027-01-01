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

# Regression examples from Chandam's five poetry collections. With a local
# Chandam.Samples path, check the full corpus without vendoring the texts.
import re
import sys
from pathlib import Path

def romanize(word):
    signs = profile['signs']
    symbols = profile['symbols']
    result = []
    for i, char in enumerate(word):
        if char in profile['consonants']:
            result.append(profile['consonants'][char])
            if i+1 == len(word) or word[i+1] not in signs:
                result.append('a')
        else:
            result.append(signs.get(char, symbols.get(char, char)))
    return ''.join(result)

# Use unambiguous RTS input when the straight Classic reading is lossy.
spelling = {
'dechchiichchina':'dechchi_ichchina','nammichMchi':'nammich^Mchi','ningoluva@MDO':'nin^goluva@MDO',
'nMtakAlami@Mka':'n^MtakAlami@Mka','nbhasitaMbu@M':'n^bhasitaMbu@M','baTaMchunsamu':'baTaMchun^samu',
'bunkayuM':'bun^kayuM','manuj@M':'manuj^@M','modalanbhaktulakichchinA@MDavugadA':'modalan^bhaktulakichchinA@MDavugadA',
'venukM':'venuk^M','sIlansIla':'sIlan^sIla'}
words = set("""జతద్ప్రళయము జీవచ్ఛ్రాధ్ధముఁ దనపుత్త్రుని దారిద్య్రంబున్ దుష్కాల్ప్రమాణక్రియా
దోరంత్స్థలి నుపమోత్ప్రేక్షాధ్వనివ్యంగ్యశ నేతత్క్రీడలే న్మ్రింగిన మర్త్వులకట మర్త్వుల్
ష్క్రియతం ష్క్రియతన్ సద్గోష్ఠ్యె సుఖమైతాదాత్మ్యమున్ తుదనెవ్వరైన దనూసంఘర్షణాస్వాదమొం
ద్భాలవ్రాతము పుత్రోత్సాహంబు పుత్రోత్సాహము బల్లవాస్తరణముల్ య్యుదయాస్తాచలసంధి వ్యళవ్యాళవిరోధి
శ్రీలెవ్వారికిఁ గట్టిగా క్రూరల గ్రోలి గ్రాంగి దెచ్చిఇచ్చిన నమ్మిచ్ంచి నిన్గొలువఁడో న్ంతకాలమిఁక
న్భసితంబుఁ బటంచున్సము బున్కయుం మనుజ్ఁ మొదలన్భక్తులకిచ్చినాఁడవుగదా వెనుక్ం సీలన్సీల
ఒక చిన్న పక్షి నేల మీద పడింది సీత దానికి నీళ్ళు ఇచ్చింది మళ్ళీ ఎగిరింది""".split())
if len(sys.argv)>1:
    words = set()
    for name in ['Vemana','Sumati','Bhaskara','SriKalaHadteeswara','Kumara']:
        text = (Path(sys.argv[1]) / (name+'.cs')).read_text(encoding='utf8')
        words.update(re.findall('[ఀ-౿]+',text))
    assert words
expected = sorted(words)
plain = list(map(romanize,expected))
inputs = [spelling.get(key,key) for key in plain]
decoded = keyboard('console.log(JSON.stringify('+json.dumps(inputs)+'.map(fromRTS)))')
for roman, original, actual in zip(inputs, expected, decoded, strict=True):
    assert original == actual, (roman,original,actual)
    check(roman,original)
print(len(words),'literature and spelling comparisons passed')

# Check literal ASCII by glyph identity, including across word boundaries.
cmap = font.getBestCmap()
def ids(text):
    return [g for g,x,y in writer.shape(text,'Latn')[1]]

def literal(text):
    return [font.getGlyphID(cmap[ord(ch)]) for ch in text]

for text in ('Dileep','OpenAI','R&D','A_B','#Telugu','info+1@example.org',
             'https://example.com/a_2?q=1&lang=te','2026-08-12','₹2,500.00',
             '€25.50','“Hello!”','£30','USD$20'):
    assert ids('`'+text)==literal(text),text
    assert ids('amma `'+text+' telugu')==ids('amma')+literal(' '+text+' ')+ids('telugu'),text
for text in ('₹1,250.50','£50','€2','₹99 — 25%','&','#42','12:30','3+4=7'):
    assert ids(text)==literal(text),text
print('Mixed Latin, punctuation and currency checks passed')
