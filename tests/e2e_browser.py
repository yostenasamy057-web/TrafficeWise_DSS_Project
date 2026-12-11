"""Optional browser end-to-end test (needs: pip install playwright && playwright install chromium).
Start the app first:  streamlit run streamlit_app.py --server.port 8599
Then run:  python tests/e2e_browser.py   (prints a JSON log of what was verified)
Note: the grid commits an edit only when it loses focus, so the script clicks outside after Enter."""
import asyncio, json
from playwright.async_api import async_playwright
import pathlib; OUT=str(pathlib.Path(__file__).resolve().parents[1]/"screenshots")+"/"
async def reco(pg):
    await pg.get_by_role("tab", name="D. Results & Recommendation").click(); await pg.wait_for_timeout(1500)
    return (await pg.locator(".reco .big").first.inner_text()).replace("\U0001F3C6","").strip()
async def box(pg):
    g=pg.locator('[data-testid="stDataFrame"]').first; await g.scroll_into_view_if_needed(); return await g.bounding_box()
async def set_cell(pg,row,col,val):
    bb=await box(pg); x=bb["x"]+220+(bb["width"]-220)/5*(col+0.5); y=bb["y"]+36+35*row+17
    await pg.mouse.click(x,y); await pg.wait_for_timeout(400); await pg.mouse.click(x,y); await pg.wait_for_timeout(400)
    await pg.keyboard.type(str(val)); await pg.keyboard.press("Enter"); await pg.mouse.click(600,20); await pg.wait_for_timeout(2300)
async def crop(pg,name):
    bb=await box(pg); await pg.screenshot(path=name,clip={"x":bb["x"],"y":bb["y"],"width":bb["width"],"height":212})
async def main():
    log={}
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1400,"height":2300})
        errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto("http://localhost:8599"); await pg.wait_for_selector("text=Problem Definition"); await pg.wait_for_timeout(2500)
        log["1_baseline_best"]=await reco(pg)
        await pg.get_by_role("tab", name="B. Data Input").click(); await pg.wait_for_timeout(1500)
        for col,val in enumerate([10,30,20,10,30]): await set_cell(pg,3,col,val)
        await crop(pg,"/tmp/grid_after_D.png")
        await pg.screenshot(path=OUT+"03_data_input_edited.png")
        log["2_best_after_D_edit"]=await reco(pg)
        await pg.screenshot(path=OUT+"06_results_modified.png")
        log["2b_modified_flag"]=await pg.locator("text=Inputs modified vs baseline").count()
        # invalid input
        await pg.get_by_role("tab", name="B. Data Input").click(); await pg.wait_for_timeout(1000)
        await set_cell(pg,0,0,0); await crop(pg,"/tmp/grid_invalid.png")
        await pg.screenshot(path=OUT+"07_invalid_input.png")
        log["3_error_shown_in_B"]=await pg.locator("text=calculations are paused").count()
        await pg.get_by_role("tab", name="D. Results & Recommendation").click(); await pg.wait_for_timeout(1200)
        log["3b_results_blocked"]=await pg.locator("text=No results can be shown").count()
        await pg.get_by_role("tab", name="C. Apply Decision Techniques").click(); await pg.wait_for_timeout(1200)
        log["3c_techniques_blocked"]=await pg.locator("text=Calculations are unavailable").count()
        # restore
        await pg.get_by_role("tab", name="B. Data Input").click(); await pg.wait_for_timeout(800)
        await pg.locator('button:has-text("Restore baseline values")').first.dispatch_event("click"); await pg.wait_for_timeout(2500)
        await crop(pg,"/tmp/grid_restored.png")
        log["4_best_after_restore"]=await reco(pg)
        log["4b_baseline_verified"]=await pg.locator("text=reproduce the stored Stage 5").count()
        log["js_errors"]=errs
        await b.close()
    print(json.dumps(log,indent=1))
asyncio.run(main())
