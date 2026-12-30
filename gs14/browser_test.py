"""Optional interface tests. Uses Playwright with a local Chrome or Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,shutil
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),
                              headless=True)
    page=browser.new_page(viewport={'width':1160,'height':1010})
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.goto(Path('decoder.html').resolve().as_uri())
    assert not errors,errors
    assert page.locator('#signature').inner_text()=='01111000010'
    if os.getenv('SHOTS'):page.screenshot(path=os.environ['SHOTS']+'/desktop.png',full_page=True)
    print(page.evaluate("""() => {
        let hits=0;
        for(let i=0;i<rows.length;i++)for(let k=0;k<2;k++){
            let [a,b]=seed(i,k);
            for(let j=0;j<2;j++){
                for(let m=0;m<2;m++){
                    const z=code(a,b,m);
                    if(z!==rows[i][m]||map[m].get(z)!==i)throw Error('Pair '+i);
                    hits++;
                }
                const r=certify(i,a,b);
                if(r[0]!==k||r[1]!==j*17)throw Error('Wrong start');
                for(let t=0;t<17;t++) [a,b]=[b,18n*b-a];
            }
        }
        return hits+' valid signatures from two starts at two offsets in two modes.';
    }"""))
    page.evaluate("loadPair(0)")
    page.select_option('#mode','1')
    assert page.locator('#tests button').count()==10
    page.click('#answersTab')
    assert len(page.input_value('#answer'))==10 and 'Pair 1 ' in page.inner_text('#pair')
    page.click('#termsTab')
    page.click('#reset')
    page.click('#shift')
    assert 'index 17' in page.inner_text('#status')
    page.click('#reflect')
    assert 'start B' in page.inner_text('#status')
    assert page.inner_text('#signature')=='01111000010'
    page.select_option('#mode','1')
    assert page.inner_text('#signature')=='01111000001'
    page.click('#answersTab')
    page.fill('#answer','01111000011')
    assert 'No verified match' in page.inner_text('#pair')
    page.fill('#answer','01111000001')
    assert '1,002' in page.inner_text('#pair')
    page.select_option('#mode','0')
    assert page.input_value('#answer')=='01111000010'
    page.click('#termsTab')
    page.fill('#x','9')
    page.fill('#y','10')
    page.click('#run')
    assert 'No verified match' in page.inner_text('#pair')
    page.click('#reset')
    for w in [320,390,768,860,1200]:
        page.set_viewport_size({'width':w,'height':840})
        if os.getenv('SHOTS') and w==390:page.screenshot(path=os.environ['SHOTS']+'/mobile.png',full_page=True)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),w
    assert not errors,errors
    print('Shift, reflection, adaptive choice, manual flags, invalid flags, input checks and five viewport checks passed.')
    browser.close()
