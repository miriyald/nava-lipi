"""Editable Word test sheet. Set the complex-script face explicitly."""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.oxml.ns import qn

doc=Document()
doc.core_properties.author='Dileep Miriyala'
doc.core_properties.title='Nava Lipi Learn • first proof'
section=doc.sections[0]
section.top_margin=section.bottom_margin=Inches(.5)
section.left_margin=section.right_margin=Inches(.85)

def line(text, size, font='Liberation Sans', color='18443B', after=6):
    p=doc.add_paragraph()
    p.paragraph_format.space_after=Pt(after)
    if font == 'Nava Lipi Learn POC':
        # The proof sheet uses only the verified, standard-depth samples.
        p.paragraph_format.line_spacing = 0.9
    r=p.add_run(text)
    r.font.name=font
    r.font.size=Pt(size)
    r.font.color.rgb=RGBColor.from_string(color)
    props=r._element.get_or_add_rPr()
    props.rFonts.set(qn('w:cs'),font)
    from docx.oxml import OxmlElement
    cs=OxmlElement('w:szCs')
    cs.set(qn('w:val'),str(size*2))
    props.append(cs)

def label(text):
    line(text,10,color='A4421D',after=3)

def learn(text,size=24):
    line(text,size,'Nava Lipi Learn POC',after=4)

label('N A V A   L I P I     /     L E A R N                                     P R O O F   0 3')
line('One word, two scripts',27,'Liberation Serif')
line('The small italic letters show the Classic RTS reading of each Telugu unit.',11,after=9)
label('01    SAME SENTENCE   /   FIRST IN TIRO TELUGU, THEN IN LEARN')
line('అమ్మ నాకు కథ చెప్పింది.',24,'Tiro Telugu')
learn('అమ్మ నాకు కథ చెప్పింది.')
label('02    VOWELS')
learn('అ ఆ ఇ ఈ ఉ ఊ ఋ ఎ ఏ ఐ ఒ ఓ ఔ',22)
label('03    VOWEL SIGNS')
learn('క కా కి కీ కు కూ కృ కె కే కై కొ కో కౌ క్',22)
label('04    JOINED LETTERS')
learn('శ్రీ   క్ష   క్ష్మీ   లక్ష్మీ   స్త్రీ   విద్యార్థి',22)
label('05    TWO LINES AT 20 PT')
learn('నమస్కారం. నా పేరు సీత.\nనాకు తెలుగు పుస్తకం ఇష్టం.',20)
line('Created by Dileep Miriyala  ·  Development assistance by Astra',10)
doc.add_page_break()
label('N A V A   L I P I     /     L E A R N                                     P R O O F   0 3')
line('Joined letters in context',27,'Liberation Serif')
line('Follow the reading above each unit, then read the Telugu line on its own.',11,after=14)
label('06    CONSONANT PAIRS')
learn('భక్తి   జ్ఞానం   శక్తి   శ్రద్ధ   పుష్పం',22)
learn('విద్య   పక్షి   మిత్రుడు   అక్షరం',22)
label('07    LONGER CLUSTERS')
learn('క్ష్మీ   లక్ష్మీ   శ్రీలక్ష్మీ   స్త్రీ',22)
learn('రాష్ట్రం   తత్త్వం   స్వాతంత్ర్యం',22)
label('08    VEMANA   /   SELECTED LINES')
learn('గంగిగోవు పాలు గరిటడైనను చాలు',20)
learn('విశ్వదాభిరామ వినుర వేమ',20)
label('09    READING PRACTICE')
learn('లక్ష్మీ పాఠశాలకు వెళ్ళింది.\nఅక్కడ ఒక పుస్తకం చదివింది.',19)
line('Created by Dileep Miriyala  ·  Development assistance by Astra',10)
doc.save(Path(__file__).with_name('Learn-Sample.docx'))
