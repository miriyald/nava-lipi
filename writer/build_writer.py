"""Compile the shared RTS keyboard into a Latin-script OpenType display font."""
from pathlib import Path
import json
from copy import deepcopy
import subprocess

from itertools import product

import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from fontTools.otlLib.builder import buildLigatureSubstSubtable, buildLookup, buildValue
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
        1:'Nava Lipi Writer', 2:'Regular', 3:'0.300;NVAL;NavaLipiWriter-Regular',
        4:'Nava Lipi Writer Regular', 5:'Version 0.300', 6:'NavaLipiWriter-Regular',
        8:'Nava Lipi', 9:'Dileep Miriyala',
        10:'RTS display font by Dileep Miriyala with development assistance from Astra. '
           'Tiro Telugu outlines by John Hudson and Fiona Ross.',
        11:'https://github.com/miriyald/nava-lipi'
    }.items():
        name.setName(value,key,3,1,0x409)
    font['head'].fontRevision = 0.3
    font['OS/2'].achVendID = 'NVAL'


def kerning(font, distances, edges):
    """Apply Tiro pair exceptions and class values to both edges of every form."""
    base = distances[-1].ExtSubTable
    exceptions = {}
    for source in distances[:-1]:
        original = source.ExtSubTable
        for first, row in zip(original.Coverage.glyphs, original.PairSet):
            for pair in row.PairValueRecord:
                exceptions.setdefault((first, pair.SecondGlyph), pair.Value1.XAdvance)

    # A raw expansion of exception pairs needs millions of records. Group
    # identical rows and columns before writing class-based positioning.
    def compact(rows):
        indices = {}
        classes = {}
        for name, row in rows:
            classes[name] = indices.setdefault(tuple(row), len(indices))
        return classes, list(indices)

    starts = sorted({first for first,last in edges.values()})
    ends = sorted({last for first,last in edges.values()})
    def advances(last):
        row = base.Class1Record[base.ClassDef1.classDefs.get(last,0)]
        for first in starts:
            col = base.ClassDef2.classDefs.get(first,0)
            yield exceptions.get((last, first), row.Class2Record[col].Value1.XAdvance)

    right, rows = compact([(None,[0]*len(starts))]+[(last,advances(last)) for last in ends])
    left, columns = compact([(None,[0]*len(rows))]+list(zip(starts,zip(*rows))))
    left_classes = {name:left[first] for name,(first,_) in edges.items() if left[first]}
    records = []
    for values in zip(*columns):
        row = ot.Class1Record()
        row.Class2Record = []
        for value in values:
            cell = ot.Class2Record()
            cell.Value1 = buildValue({'XAdvance':value})
            cell.Value2 = None
            row.Class2Record.append(cell)
        records.append(row)

    # Bound each matrix and coverage so its 16-bit offsets remain valid.
    subtables = []
    by_class = {}
    for name,(_,last) in edges.items():
        if right[last]:
            by_class.setdefault(right[last],[]).append(name)
    batch = {}
    ids = {0:0}
    def emit():
        sub = deepcopy(base)
        sub.Coverage.glyphs = sorted(batch,key=font.getGlyphID)
        sub.ClassDef1.classDefs = batch
        sub.ClassDef2.classDefs = left_classes
        sub.Class1Record = [records[i] for i in ids]
        sub.Class1Count = len(ids)
        sub.Class2Count = len(columns)
        subtables.append(sub)
    for i, group in sorted(by_class.items()):
        if batch and (len(batch)+len(group)>3800 or (len(ids)+1)*len(columns)>13000):
            emit()
            batch, ids = {}, {0:0}
        ids[i] = len(ids)
        batch.update(dict.fromkeys(group,ids[i]))
    if batch:
        emit()
    return buildLookup(subtables,table='GPOS',extension=True)


def build():
    tokens = keyboard('console.log(JSON.stringify(Object.fromEntries(rtsKeys)))')
    native = Shaper(BASE)
    font = TTFont(BASE, recalcTimestamp=False)
    rename(font)
    # The pinned Tiro face stores Telugu inter-syllable spacing in dist.
    mark_names = {name for name, kind in font['GDEF'].table.GlyphClassDef.classDefs.items()
                  if kind == 3}
    distances = font["GPOS"].table.LookupList.Lookup[8].SubTable
    spacing = distances[-1].ExtSubTable
    assert spacing.Format==2 and spacing.ValueFormat1==4 and spacing.ValueFormat2==0
    for table in ('GSUB','GDEF','GPOS'):
        del font[table]
    # Keep the component outlines private. Native Telugu runs use system fallback.
    punctuation = set(map(ord,'₹€£¥¢©®°–—…‘’“”•×÷'))
    for table in font['cmap'].tables:
        table.cmap = {u:g for u,g in table.cmap.items() if 32 <= u <= 126 or u in punctuation}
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
    # A backtick protects a non-space run. Carry the state in private
    # glyphs, then restore Latin glyphs after all the Telugu substitutions.
    marker = cmap[ord('`')]
    originals = sorted({g for u,g in cmap.items() if u != 32} - {marker})
    protected = []
    for i, original in enumerate(originals):
        alias = 'literal'+str(i)
        glyphs[alias] = TTGlyphPen(glyphs).glyph()
        font['hmtx'][alias] = font['hmtx'][original]
        protected.append(alias)
    rules += ['@printable = ['+' '.join(originals)+'];',
              '@literal = ['+' '.join(protected)+'];']
    lookup('Escape', [f"sub {marker} @printable' by @literal;",
                      "sub @literal @printable' by @literal;"])
    # At a word boundary, preserve punctuation that is otherwise an RTS
    # separator. Use a separate lookup so it cannot start a literal word.
    punctuation_rules = []
    for ch in '#&^_':
        name = cmap[ord(ch)]
        alias = protected[originals.index(name)]
        punctuation_rules.extend([f"ignore sub @printable {name}';",
                                  f"sub {name}' by {alias};"])
    lookup('Punctuation', punctuation_rules)
    lookup('Multi',multi)
    lookup('Single',single)
    expanded = []
    for name, value in expand.items():
        parts = [draw('క'+VIRAMA),draw('ష'+VIRAMA)] if value=='క్ష' else [font.getGlyphName(native.shape('అం','Telu')[1][-1][0]), consonants[value[1:]]]
        expanded.append(f"sub {name} by {' '.join(parts)};")
    lookup('Expand',expanded)
    # Explicit halant breaks greedy nasal tokens (n^ka vs nka), but a
    # following consonant still joins the previous one in Telugu.
    rules.append("@initial = [" + " ".join(consonants.values()) + "];")
    lookup('ExplicitJoin', [f"sub @initial {draw('')}' @initial by NULL;"])
    # Form the longest matching onset before applying the following vowel.
    # Every pair is supported. Include common longer conjuncts explicitly.
    longer = "స్త్ర స్క్ర క్ష్మ క్ష్య క్ష్ణ క్ష్ర జ్ఞ్య ష్ట్ర శ్ర్వ ద్ధ్య త్త్వ న్త్ర న్ద్ర ర్థ్య ర్మ్య ర్ష్ట ర్క్ష ర్గ్య ర్చ్య ర్జ్య ర్త్య ర్ద్య ర్వ్య ర్శ్య ర్ష్య ర్త్ర ర్స్వ ర్ష్ణ త్స్య త్య్ర న్న్య ద్భ్య ద్భ్ర ద్ర్య వ్య్ర స్ప్ర స్మ్య స్త్య స్వ్య ష్ట్య శ్చ్య న్ద్య ర్ష్ట్ర".split()
    # Additional conjuncts in the Chandam poetry collections.
    longer += "న్మ్ర త్స్థ ర్త్వ ద్ప్ర ల్ప్ర ష్ఠ్య త్మ్య చ్ఛ్ర ద్య్ర త్క్ర ష్క్ర త్త్ర త్ప్ర".split()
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
    lookup('Restore', ["sub @literal by @printable;"])
    # Consume controls after syllable formation so spacing can cross them.
    lookup('Cleanup', [f"sub {marker} by NULL;", f"sub {draw('')} by NULL;", "sub separator by NULL;"])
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
            assert record.Feature.LookupListIndex[-1] == len(lookup_list)-1
            record.Feature.LookupListIndex.append(len(lookup_list))
            record.Feature.LookupCount += 1
    lookup_list.insert(-1,buildLookup(chunks, table='GSUB', extension=True))
    table.LookupList.LookupCount = len(lookup_list)
    font.setGlyphOrder(glyphs.glyphOrder)
    # Use each composite's right and left edges for inter-syllable spacing.
    edges = {}
    for name in [*rendered.values(), *sorted(marks)]:
        parts = getattr(glyphs[name], 'components', [])
        # Tiro's dist lookup skips GDEF marks such as subjoined ra.
        parts = [part for part in parts if part.glyphName not in mark_names]
        first = parts[0].glyphName if parts else name
        last = parts[-1].glyphName if parts else name
        edges[name] = first,last
    font['GPOS'].table.LookupList.Lookup = [kerning(font, distances, edges)]
    font['OS/2'].recalcUnicodeRanges(font)
    font['OS/2'].recalcCodePageRanges(font)
    font['OS/2'].usMaxContext = 4
    font.save(OUT)
    print(len(rendered), 'Writer forms', OUT.stat().st_size, 'bytes')


if __name__ == '__main__':
    build()
