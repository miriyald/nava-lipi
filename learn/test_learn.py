"""Exercise the actual exported TTF, including native fallback and stacked hints."""
from build import BASE, OUT, Shaper, TTFont, examples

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
for text in ['క్ల','క్తి','క్త్రి','గ్నం','కః']:
    assert learn.shape(text,'Telu')==native.shape(text,'Telu'), text
print(len(labels),'annotated forms passed, plus word and fallback tests')
