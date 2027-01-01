"""Compile the shared RTS keyboard into a Latin-script OpenType display font."""
from pathlib import Path
import json
from copy import deepcopy
import subprocess

from itertools import product

import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.otlLib.builder import buildLigatureSubstSubtable, buildLookup, buildPairPosGlyphsSubtable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

HERE = Path(__file__).resolve().parent
BASE = HERE / "TiroTelugu-Regular.ttf"
OUT = HERE / "NavaLipiWriter-Regular.ttf"
VIRAMA = '్'


def keyboard(js):
    code = (HERE.parent/'rts.js').read_text() + '\n' + js
    return json.loads(subprocess.check_output(['node'], input=code.encode()))


class Shaper:
    def __init__(self, path):
        self.font = hb.Font(hb.Face(path.read_bytes()))

    def shape(self, text, script):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.flags = hb.BufferFlags.DO_NOT_INSERT_DOTTED_CIRCLE
        buf.script = script
        buf.guess_segment_properties()
        hb.shape(self.font, buf)
        x = 0
        parts = []
        for glyph, position in zip(buf.glyph_infos, buf.glyph_positions):
            if not glyph.codepoint:
                raise ValueError(f"Missing glyph in {text!r}")
            parts.append((glyph.codepoint, x + position.x_offset, position.y_offset))
            x += position.x_advance
        return x, parts


def rename(font):
    name = font['name']
    name.names = [r for r in name.names if r.nameID in (0,13,14)]
    for key, value in {
        1:'Nava Lipi Writer', 2:'Regular', 3:'0.100;NVAL;NavaLipiWriter-Regular',
        4:'Nava Lipi Writer Regular', 5:'Version 0.100', 6:'NavaLipiWriter-Regular',
        8:'Nava Lipi', 9:'Dileep Miriyala',
        10:'RTS display font by Dileep Miriyala with development assistance from Astra. '
           'Tiro Telugu outlines by John Hudson and Fiona Ross.',
        11:'https://github.com/miriyald/nava-lipi'
    }.items():
        name.setName(value,key,3,1,0x409)
    font['head'].fontRevision = 0.1
    font['OS/2'].achVendID = 'NVAL'


def build():
    tokens = keyboard('console.log(JSON.stringify(Object.fromEntries(rtsKeys)))')
    native = Shaper(BASE)
    font = TTFont(BASE, recalcTimestamp=False)
    rename(font)
    # The pinned Tiro face stores Telugu inter-syllable spacing in dist.
    distances = font["GPOS"].table.LookupList.Lookup[8].SubTable
    spacing = distances[-1].ExtSubTable
    assert spacing.Format==2 and spacing.ValueFormat1==4 and spacing.ValueFormat2==0
    for table in ('GSUB','GDEF','GPOS'):
        del font[table]
    # Keep the component outlines private. Native Telugu runs use system fallback.
    for table in font['cmap'].tables:
        table.cmap = {u:g for u,g in table.cmap.items() if 32 <= u <= 126}
    cmap = font.getBestCmap()
    glyphs = font['glyf']
    rendered = {}

    def draw(text):
        if text in rendered:
            return rendered[text]
        advance, parts = native.shape(text,'Telu') if text else (0,[])
        pen = TTGlyphPen(glyphs)
        for gid,x,y in parts:
            pen.addComponent(font.getGlyphName(gid), (1,0,0,1,x,y))
        name = 'w' + str(len(rendered))
        glyph = pen.glyph()
        glyphs.glyphs[name] = glyph
        glyphs.glyphOrder.append(name)
        glyph.recalcBounds(glyphs)
        font['hmtx'][name] = (advance,glyph.xMin)
        rendered[text] = name
        return name

    # Match multi-key tokens in a single greedy pass, then single letters.
    multi, single, expand = [], [], {}
    consonants, vowels, marks = {}, {}, set()
    for key, item in tokens.items():
        text = item['standalone']
        if item['pending']:
            if text.startswith('ం') or key=='x':
                dest = 'token'+str(len(expand))
                glyphs[dest] = TTGlyphPen(glyphs).glyph()
                font['hmtx'][dest] = (0,0)
                expand[dest] = text
            else:
                dest = consonants[text] = draw(text+VIRAMA)
        elif item['attached']==VIRAMA:
            dest = draw('')
        elif text and text[0] in 'అఆఇఈఉఊఋౠఌౡఎఏఐఒఓఔ':
            dest = draw(text)
            vowels[dest] = item['attached']
        else:
            # Shape marks after a carrier, then use the mark alone.
            if text:
                dest = font.getGlyphName(native.shape('అ'+text,'Telu')[1][-1][0])
            else:
                dest = 'separator'
                glyphs[dest] = TTGlyphPen(glyphs).glyph()
                font['hmtx'][dest] = (0,0)
            marks.add(dest)
        src = ' '.join(cmap[ord(ch)] for ch in key)
        (multi if len(key)>1 else single).append(f'sub {src} by {dest};')
    rules = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;', 'feature ccmp {']
    def lookup(label, lines):
        rules.extend([f'lookup {label} useExtension {{', *lines, f'}} {label};'])
    lookup('Multi',multi)
    lookup('Single',single)
    expanded = []
    for name, value in expand.items():
        parts = [draw('క'+VIRAMA),draw('ష'+VIRAMA)] if value=='క్ష' else [font.getGlyphName(native.shape('అం','Telu')[1][-1][0]), consonants[value[1:]]]
        expanded.append(f"sub {name} by {' '.join(parts)};")
    lookup('Expand',expanded)
    # Form the longest matching onset before applying the following vowel.
    # Every pair is supported. Include common longer conjuncts explicitly.
    longer = "స్త్ర స్క్ర క్ష్మ క్ష్య క్ష్ణ క్ష్ర జ్ఞ్య ష్ట్ర శ్ర్వ ద్ధ్య త్త్వ న్త్ర న్ద్ర ర్థ్య ర్మ్య ర్ష్ట ర్క్ష ర్గ్య ర్చ్య ర్జ్య ర్త్య ర్ద్య ర్వ్య ర్శ్య ర్ష్య ర్త్ర ర్స్వ ర్ష్ణ త్స్య త్య్ర న్న్య ద్భ్య ద్భ్ర ద్ర్య వ్య్ర స్ప్ర స్మ్య స్త్య స్వ్య ష్ట్య శ్చ్య న్ద్య ర్ష్ట్ర".split()
    clusters = longer + [a+VIRAMA+b for a,b in product(consonants,repeat=2)]
    pairs = []
    onsets = dict(consonants)
    for cluster in clusters:
        src = ' '.join(consonants[c] for c in cluster.split(VIRAMA))
        onsets[cluster] = draw(cluster+VIRAMA)
        pairs.append(f"sub {src} by {onsets[cluster]};")
    lookup('Clusters',pairs)
    # Use parallel classes so the context rule stays small.
    rules.append("@closed = ["+' '.join(onsets.values())+"];")
    rules.append("@open = ["+' '.join(draw(c) for c in onsets)+"];")
    lookup('BeforeMark', [f"sub @closed' [{' '.join(sorted(marks))}] by @open;"])
    rules.append('} ccmp;')
    # Create a Latin kerning feature, then install the remapped class pairs.
    rules.append('feature kern { pos A V -1; } kern;')
    font.setGlyphOrder(glyphs.glyphOrder)
    addOpenTypeFeaturesFromString(font,'\n'.join(rules))
    # Partition by first glyph to keep each LigatureSubst below 64 KiB.
    chunks = []
    entries = list(onsets.items())
    for i in range(0,len(entries),200):
        forms = {(name,v):draw(c+sign) for c,name in entries[i:i+200]
                 for v,sign in vowels.items()}
        chunks.append(buildLigatureSubstSubtable(forms))
    table = font['GSUB'].table
    lookup_list = table.LookupList.Lookup
    for record in table.FeatureList.FeatureRecord:
        if record.FeatureTag=='ccmp':
            record.Feature.LookupListIndex.append(len(lookup_list))
            record.Feature.LookupCount += 1
    lookup_list.append(buildLookup(chunks, table='GSUB', extension=True))
    table.LookupList.LookupCount = len(lookup_list)
    font.setGlyphOrder(glyphs.glyphOrder)
    # Use each composite's right and left edges for inter-syllable spacing.
    right, left, singletons = {}, {}, {}
    for name in [*rendered.values(), *sorted(marks)]:
        parts = getattr(glyphs[name], 'components', [])
        first = parts[0].glyphName if parts else name
        last = parts[-1].glyphName if parts else name
        if len(parts)==1 or name in marks:
            singletons[first] = name
        if last in spacing.ClassDef1.classDefs:
            right[name] = spacing.ClassDef1.classDefs[last]
        if first in spacing.ClassDef2.classDefs:
            left[name] = spacing.ClassDef2.classDefs[first]
    # Keep the coverage and first-side class definition within 16-bit offsets.
    subtables = []
    for source in distances[:-1]:
        pairs = {}
        original = source.ExtSubTable
        for first, row in zip(original.Coverage.glyphs, original.PairSet):
            if first not in singletons:
                continue
            for pair in row.PairValueRecord:
                if pair.SecondGlyph in singletons:
                    key = singletons[first], singletons[pair.SecondGlyph]
                    pairs[key] = pair.Value1, None
        if pairs:
            subtables.append(buildPairPosGlyphsSubtable(pairs,font.getReverseGlyphMap()))
    ordered = sorted(right,key=font.getGlyphID)
    for start in range(0,len(ordered),5000):
        sub = deepcopy(spacing)
        sub.Coverage.glyphs = ordered[start:start+5000]
        sub.ClassDef1.classDefs = {g:right[g] for g in sub.Coverage.glyphs}
        sub.ClassDef2.classDefs = left
        subtables.append(sub)
    font['GPOS'].table.LookupList.Lookup = [buildLookup(subtables,table='GPOS',extension=True)]
    font['OS/2'].recalcUnicodeRanges(font)
    font['OS/2'].recalcCodePageRanges(font)
    font['OS/2'].usMaxContext = 4
    font.save(OUT)
    print(len(rendered), 'Writer forms', OUT.stat().st_size, 'bytes')


if __name__ == '__main__':
    build()
