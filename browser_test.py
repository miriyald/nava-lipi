"""Check the offline reader in Chromium, including the actual downloaded bytes."""
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium')
    page = browser.new_page(viewport={'width':960,'height':920})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content(Path("Try-Nava-Lipi.html").read_text())
    page.evaluate("document.fonts.ready")
    for index in range(4):
        page.select_option('#sample', index=index)
        assert page.locator('#source').input_value() == page.locator('#output').text_content()
    page.locator('#source').fill('రాముడు సీత ఇష్టం మంచి')
    for name, expected in [('Classic','rAmuDu sIta ishTaM maMchi'),
                           ('Easy','raamuḍu seeta ishṭam manchi'),
                           ('Phonetic','rāmuḍu sīta iṣṭaṁ maṁci')]:
        page.locator('button').filter(has_text=name).click()
        assert page.locator('#output').evaluate('e=>getComputedStyle(e).fontFamily') == name
        widths = page.evaluate("""([name,expected])=>{
          const c=document.createElement('canvas').getContext('2d');
          c.font='italic 38px '+name;
          return [document.querySelector('#output').textContent,expected].map(t=>c.measureText(t).width)
        }""",[name,expected])
        print(name, widths)
        assert abs(widths[0]-widths[1]) < 0.1
        with page.expect_download(timeout=4000) as result:
            page.click('#download')
        filename = 'NavaLipi'+('' if name=='Classic' else name)+'-Italic.ttf'
        assert result.value.suggested_filename == filename
        assert result.value.path().read_bytes() == Path(filename).read_bytes()
    page.set_viewport_size({'width':375,'height':900})
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.screenshot(path='/tmp/nava-mobile.png',full_page=True)
    assert not errors, errors
    browser.close()
