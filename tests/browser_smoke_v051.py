"""Offline real-browser smoke test of landing and optional PEE. No external actions."""
from pathlib import Path
import sys
from copy import deepcopy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"modules/pee_v04d"))
from pee import SceneCombat
from pee.player_html import render
from playwright.sync_api import sync_playwright

def map_html():
    s=SceneCombat(kind="square",size=1.5,unit="m")
    for x in range(3):
        for y in range(3):
            s.apply(f"c{x}-{y}","cell_set",authorized=True,at=[x,y,0],height_m=0)
    s.apply("A","actor_set",authorized=True,id="A",label="Explorer",at=[1,1,0],height_m=0)
    s.apply("observe","observe_precise",authorized=True,id="A")
    v=s.query("view",observer="A");before=deepcopy(v)
    html=render(v,{})
    assert v==before and "terreno" not in html
    return html
def browser_checks():
    html=map_html()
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
            page.set_content(html,wait_until="domcontentloaded")
            assert "Select two points" in page.locator("#measurement").inner_text()
            page.locator("#tool").select_option("measure")
            for c in ("0,0,0","0,1,0"):
                page.locator(f'section:not([hidden]) [data-cell="{c}"]').first.click(force=True)
            assert "1.5 m" in page.locator("#measurement").inner_text()
            for mode in ("spell","move","ping","inspect"):
                page.locator("#tool").select_option(mode)
                assert "Select two points" in page.locator("#measurement").inner_text()
                assert page.locator("#map .selected-cell").count()==0
                assert page.locator("#draft").input_value()==""
            # Keyboard/select path: never accept B before A; changing B replaces only B.
            page.locator("#tool").select_option("measure")
            page.locator("#to").select_option("1")
            assert page.locator("#to").input_value()==""
            page.locator("#from").select_option("0")
            page.locator("#to").select_option("1")
            assert "1.5 m" in page.locator("#measurement").inner_text()
            page.locator("#to").select_option("2")
            assert page.locator("#from").input_value()=="0"
            assert page.locator("#to").input_value()=="2"
            page.locator("#tool").select_option("move")
            page.locator("#actor-choice").select_option("1")
            page.locator("#to").select_option("0")
            assert "do not execute movement yet" in page.locator("#draft").input_value()
            page.locator("#to").select_option("1")
            draft=page.locator("#draft").input_value()
            assert "do not execute movement yet" in draft
            page.locator("#actor-choice").select_option("")
            assert page.locator("#draft").input_value()==""
            assert page.locator("#from").input_value()==""
            page.locator("#clear-selection").click()
            assert page.locator("#draft").input_value()==""
            page.locator("#tool").select_option("spell")
            page.locator("#from").select_option("0")
            page.locator("#to").select_option("1")
            page.locator("#spell-name").fill("Test spell")
            assert "Do not cast the spell yet" in page.locator("#draft").input_value()
            page.locator("#tool").select_option("inspect")
            assert page.locator("#draft").input_value()==""
            page.locator("#grid").click()
            assert page.locator("#grid").get_attribute("aria-pressed")=="true"
            page.locator("#grid").click()
            page.locator("#plus").click();page.locator("#reset").click()
            assert not errors,errors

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
            assert not errors,errors
            page.close()
            print(f"PASS browser viewport {width}: map selection, draft, reset, modal, clipboard and popup fallback",flush=True)
        browser.close()
if __name__=="__main__":
    browser_checks()
