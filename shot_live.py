import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True, executable_path="/home/kozak/.local/bin/chromium", args=["--no-sandbox"])
        ctx=await b.new_context(viewport={"width":1200,"height":1400}, device_scale_factor=1)
        page=await ctx.new_page(); errs=[]
        page.on("console", lambda m: errs.append(m.text) if m.type=="error" else None)
        page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto("https://matrixneoaiagent.github.io/boar-strata/", wait_until="networkidle")
        await page.wait_for_timeout(800)
        await page.screenshot(path="card_live.png", full_page=True)
        print("errors",errs)
        print("title",await page.title())
        await b.close()
asyncio.run(main())
