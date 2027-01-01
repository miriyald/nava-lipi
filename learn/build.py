"""Small akshara-level Learn prototype. Build from the repository root."""
import json
from itertools import product
from collections import defaultdict
from fontTools.otlLib.builder import buildLigatureSubstSubtable, buildLookup
from pathlib import Path
import sys
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / 'writer'))
from build_writer import BASE, Shaper

OUT = HERE/'NavaLipiLearn-POC.ttf'
profile = json.loads((ROOT/'classic.json').read_text())
consonants = profile['consonants']
pairs = [a+'్'+b for a,b in product(consonants,repeat=2)]
# Longer forms shared with the Writer 0.3 inventory, plus common loanwords.
longer = 'స్త్ర స్క్ర క్ష్మ క్ష్య క్ష్ణ క్ష్ర జ్ఞ్య ష్ట్ర శ్ర్వ ద్ధ్య త్త్వ న్త్ర న్ద్ర ర్థ్య ర్మ్య ర్ష్ట ర్క్ష ర్గ్య ర్చ్య ర్జ్య ర్త్య ర్ద్య ర్వ్య ర్శ్య ర్ష్య ర్త్ర ర్స్వ ర్ష్ణ త్స్య త్య్ర న్న్య ద్భ్య ద్భ్ర ద్ర్య వ్య్ర స్ప్ర స్మ్య స్త్య స్వ్య ష్ట్య శ్చ్య న్ద్య ర్ష్ట్ర న్మ్ర త్స్థ ర్త్వ ద్ప్ర ల్ప్ర ష్ఠ్య త్మ్య చ్ఛ్ర ద్య్ర త్క్ర ష్క్ర త్త్ర త్ప్ర క్త్ర జ్జ్వ క్ష్మ్య శ్చ్ర స్ఫ్ర న్త్య స్క్య స్ట్ర స్ట్య స్ప్ల న్త్ర్య త్ర్య'.split()
assert len(set(longer)) == len(longer)
conjuncts = pairs + longer
# Less frequent marks on joined letters seen in the five Chandam collections.
special = 'క్కఁ గ్గుఁ చ్చుఁ జ్ఞుఁ ట్టఁ డ్కిఁ డ్లుఁ త్తఁ త్ముఁ త్రుఁ త్సఁ ద్యః న్నఁ న్నుఁ ప్పఁ ప్పుఁ య్యఁ ర్కిఁ ర్ణుఁ ర్తుఁ ర్పఁ ల్గఁ ల్లఁ వ్రాఁ స్థుఁ'.split()
vowels = 'అఆఇఈఉఊఋఌఎఏఐఒఓఔౠౡ'


def examples():
    joined = set(conjuncts)
    special_bases = {t[:3] for t in special}
    for mark, tail in [('', ''), ('ం','M'), ('ఁ','@M'), ('ః','@h')]:
        for v in vowels:
            yield v+mark, profile['symbols'][v]+tail
        for c in [*consonants, *conjuncts]:
            if mark in ('ఁ','ః') and c in joined and c not in special_bases:
                continue
            initial = ''.join(profile['consonants'][ch] for ch in c if ch!='్')
            for sign, roman in {'':'a', **profile['signs']}.items():
                if mark in ('ఁ','ః') and c in joined and c+sign+mark not in special:
                    continue
                if mark and sign=='్' and c in joined:
                    continue
                yield c+sign+mark, initial+roman+tail


def build():
    f = TTFont(BASE,recalcTimestamp=False)
    shaper = Shaper(BASE)
    cmap = f.getBestCmap()
    glyf = f['glyf']
    latin = TTFont(ROOT/'GentiumPlus-Italic.ttf')
    outlines = latin.getGlyphSet()
    # Import only the Roman hint letters, as unhinted outlines in Tiro units.
    scale = 590 / latin['head'].unitsPerEm
    def add(name,pen,width):
        g = pen.glyph()
        glyf.glyphs[name] = g
        glyf.glyphOrder.append(name)
        g.recalcBounds(glyf)
        f['hmtx'][name] = (width,g.xMin)
        return name

    for ch in sorted(set(''.join(label for _,label in examples()))):
        source = outlines[latin.getBestCmap()[ord(ch)]]
        pen = TTGlyphPen(None)
        source.draw(TransformPen(pen,(scale,0,0,scale,0,0)))
        add('hint'+str(ord(ch)),pen,round(source.width*scale))

    def compose(text,label,index):
        width, native = shaper.shape(text,'Telu')
        body = [(f.getGlyphName(g),x,y) for g,x,y in native if glyf[f.getGlyphName(g)].numberOfContours]
        hints = []
        advance = 0
        for ch in label:
            name = 'hint'+str(ord(ch))
            hints.append((name,advance,0))
            advance += f['hmtx'][name][0]
        def bounds(parts):
            return (min(x+glyf[name].xMin for name,x,y in parts),
                    max(x+glyf[name].xMax for name,x,y in parts))
        lo,hi = bounds(hints)
        left,right = bounds(body)
        top = max(y+glyf[n].yMax for n,x,y in body)
        hint_base = max(950,top+80-min(glyf[n].yMin for n,x,y in hints))
        size = max(width, right-left+40, hi-lo+150)
        pen = TTGlyphPen(glyf)
        for parts,dx,dy in [(body,(size-left-right)//2,0),(hints,(size-lo-hi)//2,hint_base)]:
            for name,x,y in parts:
                pen.addComponent(name,(1,0,0,1,x+dx,y+dy))
        return add('learn'+str(index),pen,size)

    def seq(s):
        return ' '.join(cmap[ord(ch)] for ch in s)
    rules = {'Four':[], 'Long':[], 'Pair':[], 'Basic':[]}
    buckets = defaultdict(dict)
    for index,(text,label) in enumerate(examples()):
        dest = compose(text,label,index)
        # Count internal joins only. A final virama suppresses the vowel.
        joins = text.rstrip('ఁంః').removesuffix('్').count('్')
        group = ('Basic', 'Pair', 'Long', 'Four')[joins]
        for variant in dict.fromkeys([text,text.replace('ై','ై')]):
            if group == 'Pair':
                buckets[variant[0]][tuple(seq(variant).split())] = dest
            else:
                rules[group].append(f'sub {seq(variant)} by {dest};')
    f.setGlyphOrder(glyf.glyphOrder)
    # Compile a placeholder for the large pair lookup. Replace it below with
    # one extension subtable per first consonant to keep offsets under 64 KiB.
    rules['Pair'] = [f"sub {seq('క్క')} by learn0;"]

    # Keep Tiro's original layout for unsupported conjuncts. Do not annotate
    # either half of a longer cluster as an isolated consonant.
    fea = ['@C = ['+seq(''.join(profile['consonants']))+'];',
           '@B = ['+seq(''.join(profile['consonants'])+vowels)+'];',
           ]
    for group,lines in rules.items():
        fea += [f'lookup {group} {{', *lines, f'}} {group};']
    vir = seq('్')
    fea.append('feature ccmp {')
    for group,count in [('Four',3),('Long',2),('Pair',1),('Basic',0)]:
        prefix = (vir+' @C ')*count
        fea += [f'lookup Guard{group} {{',
                f"ignore sub {vir} @B';",
                f"ignore sub @B' {prefix}{vir} @C;",

                f"sub @B' lookup {group};", f'}} Guard{group};']
    fea.append('} ccmp;')
    scratch = TTFont()
    scratch.setGlyphOrder(f.getGlyphOrder())
    addOpenTypeFeaturesFromString(scratch,'\n'.join(fea))
    table = f['GSUB'].table
    extra = scratch['GSUB'].table
    pair_index = list(rules).index('Pair')
    assert extra.LookupList.Lookup[pair_index].LookupType==4
    extra.LookupList.Lookup[pair_index] = buildLookup(
        [buildLigatureSubstSubtable(sub) for sub in buckets.values()],
        table='GSUB',extension=True)
    offset = len(table.LookupList.Lookup)
    for lookup in extra.LookupList.Lookup:
        if lookup.LookupType==6:
            for st in lookup.SubTable:
                assert st.Format==3
                for action in st.SubstLookupRecord:
                    action.LookupListIndex += offset
        table.LookupList.Lookup.append(lookup)
    table.LookupList.LookupCount = len(table.LookupList.Lookup)
    # Register only in tel2. Latin and existing native features remain intact.
    tel = next(s.Script for s in table.ScriptList.ScriptRecord if s.ScriptTag=='tel2')
    record = extra.FeatureList.FeatureRecord[0]
    record.Feature.LookupListIndex = [offset+i for i in record.Feature.LookupListIndex]
    tel.DefaultLangSys.FeatureIndex.append(len(table.FeatureList.FeatureRecord))
    tel.DefaultLangSys.FeatureCount += 1
    table.FeatureList.FeatureRecord.append(record)
    table.FeatureList.FeatureCount += 1
    # Feature records must be sorted by tag.
    order = sorted(range(table.FeatureList.FeatureCount),key=lambda i:table.FeatureList.FeatureRecord[i].FeatureTag)
    table.FeatureList.FeatureRecord = [table.FeatureList.FeatureRecord[i] for i in order]
    for script in table.ScriptList.ScriptRecord:
        lang = script.Script.DefaultLangSys
        lang.FeatureIndex = [order.index(i) for i in lang.FeatureIndex]
    names = f['name']
    names.names = [r for r in names.names if r.nameID in (13,14)]
    for i,value in {0:'Copyright 2020 The Indigo Project Authors. Copyright 2003-2022 SIL International.',
                    1:'Nava Lipi Learn POC',2:'Regular',3:'0.030;NVAL;NavaLipiLearnPOC',
                    4:'Nava Lipi Learn POC',5:'Version 0.030',6:'NavaLipiLearnPOC',
                    8:'Nava Lipi',9:'Dileep Miriyala',
                    10:'Learn prototype by Dileep Miriyala with assistance from Astra. Tiro Telugu and Gentium Plus Italic outlines.'}.items():
        names.setName(value,i,3,1,0x409)
    f['head'].fontRevision = 0.03
    os2 = f['OS/2']
    os2.achVendID = 'NVAL'
    os2.usMaxContext = max(os2.usMaxContext,10)
    # Reserve enough room for deep stacked forms without scaling the hints.
    os2.sTypoAscender = f['hhea'].ascent = 1680
    os2.sTypoDescender = f['hhea'].descent = -1380
    os2.sTypoLineGap = f['hhea'].lineGap = 40
    os2.usWinAscent,os2.usWinDescent = 1680,1380
    f['hmtx']['space'] = (430,0)
    f.save(OUT)
    print(index+1,'forms',OUT.stat().st_size,'bytes')


if __name__ == '__main__':
    build()
