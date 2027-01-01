"""Exercise the actual exported TTF, including native fallback and stacked hints."""
import re
import sys
from pathlib import Path
from build import consonants, pairs, longer, BASE, OUT, Shaper, TTFont, examples

font = TTFont(OUT)
native = Shaper(BASE)
learn = Shaper(OUT)
glyf = font['glyf']
labels = {}
def names(text):
    return [font.getGlyphName(i) for i,x,y in learn.shape(text,'Telu')[1]]

for i,(text,label) in enumerate(examples()):
    name = 'learn'+str(i)
    assert names(text)==[name],text
    assert names(text.replace('ై','ై'))==[name],text
    parts = glyf[name].components
    body, hints = parts[:-len(label)], parts[-len(label):]
    assert ''.join(chr(int(p.glyphName[4:])) for p in hints)==label
    assert max(glyf[p.glyphName].yMax+p.y for p in body)+80 <= min(
        glyf[p.glyphName].yMin+p.y for p in hints)
    assert glyf[name].yMax <= font['hhea'].ascent
    assert glyf[name].yMin >= font['hhea'].descent
    labels[name]=label
for text,expected in [('క్ష్మీ','kshmI'),('లక్ష్మీ','la kshmI'),('లక్ష్మి','la kshmi'),
                      ('క్ష్మ','kshma'),('క్ష','ksha'),('శ్రీలక్ష్మీ','SrI la kshmI'),
                      ('అమ్మ','a mma'),('తెలుగు','te lu gu'),('చెప్పింది','che ppiM di'),
                      ('విద్యార్థి','vi dyA rthi'),('నమస్కారం','na ma skA raM'),
                      ('పుస్తకం','pu sta kaM'),('స్త్రీ','strI'),('ఇష్టం','i shTaM')]:
    assert [labels[n] for n in names(text)]==expected.split(),text
assert len(pairs)==35**2 and set(pairs)=={a+'్'+b for a in consonants for b in consonants}
for text in ['క్ల','క్తి','క్త్రి','గ్నం','కః','కంఠం','రాష్ట్రం','విశ్వదాభిరామ','శక్తి','జ్ఞానం']:
    assert all(n in labels for n in names(text)), text
for text in ['క్ల్మ','క్క్క్కి','గ్న్తం']:
    assert learn.shape(text,'Telu')==native.shape(text,'Telu'), text
print(len(labels),'annotated forms passed, plus word and fallback tests')

# Independently segment each full word, then check its actual glyph sequence.
expected = {t:'learn'+str(i) for i,(t,_) in enumerate(examples())}
def check_words(words):
    for word in sorted(words):
        units = re.findall(r'[క-హ](?:్[క-హ])*[ా-్ౢౣ]?[ఁంః]?|[అ-ఔౠౡ][ఁంః]?|.',word)
        assert names(word)==[expected.get(t) for t in units], (word, units, names(word))
    print(len(words), 'whole strings passed')

check_words(set('''తత్త్వం పుత్రోత్సాహము స్వాతంత్ర్యం విద్యార్థి దృష్టి రాష్ట్రం
గంగిగోవు పాలు గరిటడైనను చాలు విశ్వదాభిరామ వినుర వేమ భక్తి
విద్య ప్రతిభ పుస్తకం విజ్ఞానం శ్రద్ధ క్ష్మీదారిద్ర్యులు దారిద్య్రంబున్
లక్ష్మీ పాఠశాలకు వెళ్ళింది'''.split()))
if len(sys.argv)>1:
    words = set()
    for name in ['Vemana','Sumati','Bhaskara','SriKalaHadteeswara','Kumara']:
        data = (Path(sys.argv[1])/(name+'.cs')).read_text(encoding='utf8')
        words.update(re.findall('[ఀ-౿]+',data))
    assert words
    check_words(words)
