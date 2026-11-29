import asyncio
from playwright.async_api import async_playwright
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for w,h in [(390,844),(320,640)]:
      pg=await b.new_page(viewport={"width":w,"height":h});await pg.goto("http://localhost:8765/",wait_until="networkidle")
      await pg.add_style_tag(content="html{scroll-behavior:auto!important}")
      for s in ['raboty','uslugi','zavod']:
        await pg.evaluate(f"document.getElementById('{s}').scrollIntoView()");await pg.wait_for_timeout(700)
        await pg.screenshot(path=f"m{w}_{s}.png",full_page=False)
        print(w,s,await pg.evaluate(f"(()=>{{const s=document.getElementById('{s}');return [s.offsetHeight,s.scrollHeight]}})()"))
    await b.close()
asyncio.run(m())
