"""Small akshara-level Learn prototype. Build from the repository root."""
import json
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
conjuncts = 'మ్మ న్న క్క ల్ల ప్ప న్ద స్క క్ర క్ష శ్ర ద్య ర్థ స్త్ర త్ర స్త ష్ణ ష్ట చ్చ శ్వ క్ష్మ'.split()
vowels = 'అఆఇఈఉఊఋఌఎఏఐఒఓఔౠౡ'


def examples():
    for mark, tail in [('', ''), ('ం','M')]:
        for v in vowels:
            yield v+mark, profile['symbols'][v]+tail
        for c in [*profile['consonants'], *conjuncts]:
            initial = ''.join(profile['consonants'][ch] for ch in c if ch!='్')
            for sign, roman in {'':'a', **profile['signs']}.items():
                if mark and sign=='్':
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
        glyf[name] = g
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
    rules = {'Long':[], 'Pair':[], 'Basic':[]}
    for index,(text,label) in enumerate(examples()):
        dest = compose(text,label,index)
        # Count internal joins only. A final virama suppresses the vowel.
        joins = text.removesuffix('్').count('్')
        group = ('Basic', 'Pair', 'Long')[joins]
        for variant in dict.fromkeys([text,text.replace('ై','ై')]):
            rules[group].append(f'sub {seq(variant)} by {dest};')

    # Keep Tiro's original layout for unsupported conjuncts. Do not annotate
    # either half of a longer cluster as an isolated consonant.
    fea = ['@C = ['+seq(''.join(profile['consonants']))+'];',
           '@B = ['+seq(''.join(profile['consonants'])+vowels)+'];',
           '@sign = ['+seq(''.join(profile['signs'])+'ౖ')+'];',
           '@other = ['+seq('ఁః')+'];']
    for group,lines in rules.items():
        fea += [f'lookup {group} {{', *lines, f'}} {group};']
    vir = seq('్')
    fea.append('feature ccmp {')
    for group,count in [('Long',2),('Pair',1),('Basic',0)]:
        prefix = (vir+' @C ')*count
        fea += [f'lookup Guard{group} {{',
                f"ignore sub {vir} @B';",
                f"ignore sub @B' {prefix}{vir} @C;",
                f"ignore sub @B' {prefix}@other;",
                f"ignore sub @B' {prefix}@sign @other;",
                f"sub @B' lookup {group};", f'}} Guard{group};']
    fea.append('} ccmp;')
    scratch = TTFont()
    scratch.setGlyphOrder(f.getGlyphOrder())
    addOpenTypeFeaturesFromString(scratch,'\n'.join(fea))
    table = f['GSUB'].table
    extra = scratch['GSUB'].table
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
                    1:'Nava Lipi Learn POC',2:'Regular',3:'0.020;NVAL;NavaLipiLearnPOC',
                    4:'Nava Lipi Learn POC',5:'Version 0.020',6:'NavaLipiLearnPOC',
                    8:'Nava Lipi',9:'Dileep Miriyala',
                    10:'Learn prototype by Dileep Miriyala with assistance from Astra. Tiro Telugu and Gentium Plus Italic outlines.'}.items():
        names.setName(value,i,3,1,0x409)
    f['head'].fontRevision = 0.02
    os2 = f['OS/2']
    os2.achVendID = 'NVAL'
    os2.usMaxContext = max(os2.usMaxContext,8)
    os2.sTypoAscender = f['hhea'].ascent = 1650
    os2.sTypoDescender = f['hhea'].descent = -1080
    os2.sTypoLineGap = f['hhea'].lineGap = 40
    os2.usWinAscent,os2.usWinDescent = 1650,1080
    f['hmtx']['space'] = (430,0)
    f.save(OUT)
    print(index+1,'forms',OUT.stat().st_size,'bytes')


if __name__ == '__main__':
    build()
