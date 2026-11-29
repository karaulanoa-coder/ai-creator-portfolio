import sys, asyncio
from playwright.async_api import async_playwright
SIZES=[("1440",1440,900),("1024",1024,768),("820",820,1180),("768",768,1024),("390",390,844),("320",320,640)]
async def main():
    path=sys.argv[1]; which=sys.argv[2].split(",") if len(sys.argv)>2 else [s[0] for s in SIZES]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for name,w,h in SIZES:
            if name not in which: continue
            pg=await b.new_page(viewport={"width":w,"height":h})
            await pg.goto("http://localhost:8765"+path, wait_until="networkidle"); await pg.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=400){scrollTo(0,y);await new Promise(r=>setTimeout(r,40))} scrollTo(0,0)}"); await pg.wait_for_timeout(600)
            fn=f"/home/claude/work/s-{name}.png"; await pg.screenshot(path=fn, full_page=True)
            # overflow + section fit checks
            info=await pg.evaluate("""()=>{const r={sw:document.documentElement.scrollWidth, w:innerWidth, secs:[]};
              document.querySelectorAll('main > section, body > section').forEach(s=>{const inner=s.firstElementChild; const cs=getComputedStyle(s);
                r.secs.push([s.id||s.className.split(' ')[0], Math.round(s.getBoundingClientRect().height), Math.round(inner.scrollHeight + parseFloat(cs.paddingTop)+parseFloat(cs.paddingBottom)), s.scrollHeight>s.clientHeight+2])}); return r}""")
            print(name, "hscroll" if info["sw"]>info["w"] else "ok", info["secs"])
        await b.close()
asyncio.run(main())
