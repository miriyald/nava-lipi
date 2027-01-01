"""Compile the shared RTS keyboard into a Latin-script OpenType display font."""
from pathlib import Path
import json
import subprocess
import string
from itertools import product

import uharfbuzz as hb
from fontTools.ttLib import TTFont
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
        glyphs[name] = glyph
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
            dest = cmap.get(ord(text)) if text else None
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
    # A vowel-less consonant normally ends in virama. A following mark or
    # separator instead leaves the inherent vowel intact.
    lookup('BeforeMark', [f"sub {name}' [{' '.join(sorted(marks))}] by {draw(c)};"
                          for c,name in consonants.items()])
    syllables = []
    for c,name in consonants.items():
        for v,sign in vowels.items():
            syllables.append(f'sub {name} {v} by {draw(c+sign)};')
    lookup('Vowels',syllables)
    rules.append('} ccmp;')
    addOpenTypeFeaturesFromString(font,'\n'.join(rules))
    font['OS/2'].recalcUnicodeRanges(font)
    font['OS/2'].recalcCodePageRanges(font)
    font['OS/2'].usMaxContext = 3
    font.save(OUT)
    print(len(rendered), 'Writer forms', OUT.stat().st_size, 'bytes')


if __name__ == '__main__':
    build()
