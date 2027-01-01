from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium')
    page = browser.new_page(viewport={'width':900,'height':800})
    page.set_content(Path(__file__).with_name('Try-Learn.html').read_text())
    page.evaluate('document.fonts.ready')
    assert page.evaluate("document.fonts.check('38px Learn')")
    page.locator('section').screenshot(path='/tmp/Learn-Preview.png')
    for i in range(8):
        page.select_option('#sample',index=i)
        assert page.locator('#proof').evaluate('e=>{let s=getSelection();s.selectAllChildren(e);return s.toString()}')==page.input_value('#source')
    page.fill('#source','క్ష్మీ లక్ష్మీ శ్రీలక్ష్మీ')
    page.locator('section').screenshot(path='/tmp/Learn-Kshmi.png')
    page.fill('#source','భక్తి జ్ఞానం క్ష్మీ రాష్ట్రం స్వాతంత్ర్యం')
    page.locator('section').screenshot(path='/tmp/Learn-03.png')
    page.click('#clear')
    page.fill('#source','తెలుగు')
    assert page.text_content('#proof')=='తెలుగు'
    page.set_viewport_size({'width':360,'height':760})
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    browser.close()
