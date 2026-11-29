import sys, asyncio, json
from playwright.async_api import async_playwright
SIZES=[("1440",1440,900),("1024",1024,768),("820",820,1180),("768",768,1024),("390",390,844),("320",320,640)]
JS="""()=>{const out=[]; document.querySelectorAll('main > section, body > section, main + section').forEach(s=>{
 });
 document.querySelectorAll('section.hero, section.screen').forEach(s=>{const r=s.getBoundingClientRect(); let maxB=0;
  s.querySelectorAll('*').forEach(e=>{if(e.closest('.film')) return; if(e.closest('details:not([open])') && e.tagName!=='SUMMARY' && e.tagName!=='DETAILS') return; const b=e.getBoundingClientRect(); if(b.height>0) maxB=Math.max(maxB,b.bottom)});
  const pb=parseFloat(getComputedStyle(s).paddingBottom); out.push([s.id||'final', Math.round(r.height), Math.round(maxB-r.top+pb)])}); return out}"""
async def main():
    path=sys.argv[1]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for name,w,h in SIZES:
            pg=await b.new_page(viewport={"width":w,"height":h})
            await pg.goto("http://localhost:8765"+path, wait_until="networkidle"); await pg.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=400){scrollTo(0,y);await new Promise(r=>setTimeout(r,30))} scrollTo(0,0)}"); await pg.wait_for_timeout(500)
            r=await pg.evaluate(JS)
            print(name, " ".join(f"{i}:{need}/{hh}{'!' if need>hh else ''}" for i,hh,need in r))
        await b.close()
asyncio.run(main())
