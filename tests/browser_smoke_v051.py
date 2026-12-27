"""Offline landing-page smoke; no map renderer or external actions."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]

def browser_checks():
    landing=(ROOT/"index.html").read_text(encoding="utf-8")
    css=(ROOT/"landing.css").read_text(encoding="utf-8")
    js=(ROOT/"landing.js").read_text(encoding="utf-8")
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width in (320,390,768,1280):
            page=browser.new_page(viewport={"width":width,"height":844})
            page.route("**/*",lambda route:route.abort())
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            # Use local assets/scripts and abort network; no real clipboard or new tabs.
            page.set_content(landing,wait_until="domcontentloaded")
            page.add_style_tag(content=css)
            page.add_script_tag(content=js)
            buttons=page.locator("[data-start-rolevow]")
            assert buttons.count()>0
            for i in range(buttons.count()):
                buttons.nth(i).click()
                assert page.locator("#prompt-modal").is_visible()
                assert page.locator("#generated-prompt").input_value()=="https://github.com/massimilianobanini/rolevow\n\nLet's begin."
                assert page.locator("#prompt-modal a[href*='forms']").count()==0
                page.keyboard.press("Escape")
                assert not page.locator("#prompt-modal").is_visible()
            # Simulate permitted clipboard and blocked popup.
            page.evaluate("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async()=>{}}});window.open=()=>null")
            buttons.first.click()
            page.locator("#copy-and-open").click()
            page.wait_for_function("document.getElementById('copy-status').textContent.includes('blocked the new tab')")
            page.keyboard.press("Escape")
            # Simulate clipboard failure and confirm explicit fallback.
            page.evaluate("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async()=>{throw Error('denied')}}});document.execCommand=()=>false;window.open=()=>null")
            buttons.first.click()
            page.locator("#copy-and-open").click()
            page.wait_for_function("document.getElementById('copy-status').textContent.includes('Copying failed')")
            page.keyboard.press("Escape")
            # Clipboard access itself can throw (e.g. restricted browser context).
            # Both failure and working legacy fallback must cleanly finish the attempt.
            for fallback in (False, True):
                page.evaluate("""fallback=>{window.__closedTabs=0;window.__navigations=0;
                    Object.defineProperty(navigator,'clipboard',{configurable:true,get(){throw Error('clipboard unavailable')}});
                    document.execCommand=()=>fallback;
                    window.open=()=>({closed:false,opener:null,close(){if(!this.closed){window.__closedTabs++;this.closed=true;}},location:{replace(url){if(url==='https://chatgpt.com/')window.__navigations++;}}});}""", fallback)
                buttons.first.click()
                page.locator("#copy-and-open").click()
                page.wait_for_function("document.getElementById('copy-and-open').disabled===false")
                assert page.evaluate("window.__closedTabs")==int(not fallback)
                assert page.evaluate("window.__navigations")==int(fallback)
                assert ("Message copied" if fallback else "Copying failed") in page.locator("#copy-status").inner_text()
                page.keyboard.press("Escape")
            # Closing the dialog while copying cancels the pending blank tab.
            page.evaluate("""window.__cancelledTabs=0;window.__navigations=0;
                Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:()=>new Promise(resolve=>window.__resolveCopy=resolve)}});
                window.open=()=>({closed:false,opener:null,close(){if(!this.closed){window.__cancelledTabs++;this.closed=true;}},location:{replace(){window.__navigations++;}}});""")
            buttons.first.click()
            page.locator("#copy-and-open").click()
            page.keyboard.press("Escape")
            assert not page.locator("#prompt-modal").is_visible()
            assert page.evaluate("window.__cancelledTabs")==1
            page.evaluate("window.__resolveCopy()")
            page.wait_for_function("document.getElementById('copy-and-open').disabled===false")
            assert page.evaluate("window.__navigations")==0
            # A clipboard promise may never settle (permissions or browser failure).
            # Bound the wait and handle both legacy fallback outcomes; late replies
            # must not navigate a second time or affect a subsequent attempt.
            for fallback in (False, True):
                page.evaluate("""fallback=>{window.__closedTabs=0;window.__navigations=0;
                    Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:()=>new Promise(resolve=>window.__lateCopy=resolve)}});
                    document.execCommand=()=>fallback;
                    window.open=()=>({closed:false,opener:null,close(){if(!this.closed){window.__closedTabs++;this.closed=true;}},location:{replace(url){if(url==='https://chatgpt.com/')window.__navigations++;}}});}""", fallback)
                buttons.first.click()
                page.locator("#copy-and-open").click()
                page.wait_for_function("document.getElementById('copy-and-open').disabled===false", timeout=4000)
                assert page.evaluate("window.__closedTabs")==int(not fallback)
                assert page.evaluate("window.__navigations")==int(fallback)
                assert ("Message copied" if fallback else "Copying failed") in page.locator("#copy-status").inner_text()
                page.evaluate("window.__lateCopy()")
                page.wait_for_timeout(50)
                assert page.evaluate("window.__navigations")==int(fallback)
                page.keyboard.press("Escape")
            assert not errors,errors
            page.close()
            print(f"PASS browser viewport {width}: landing modal, clipboard and popup fallback",flush=True)
        browser.close()
if __name__=="__main__":
    browser_checks()
