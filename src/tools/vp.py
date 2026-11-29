import sys, asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
        for name,w,h,anchor in [("h1440",1440,900,""),("h390",390,844,""),("h1024",1024,768,""),("r1440",1440,900,"#raboty"),("a1440",1440,900,"#obo-mne"),("f1440",1440,900,"#faq")]:
            pg=await b.new_page(viewport={"width":w,"height":h})
            pg.on("console", lambda m: print("console:", m.text) if m.type=="error" else None)
            await pg.goto("http://localhost:8765/"+anchor, wait_until="load"); await pg.wait_for_timeout(2500)
            await pg.screenshot(path=f"/home/claude/work/{name}.png")
        await b.close()
asyncio.run(main())
