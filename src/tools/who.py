import asyncio,sys
from playwright.async_api import async_playwright
JS="""(sel)=>{const s=document.querySelector(sel);const r=s.getBoundingClientRect();let a=[];s.querySelectorAll('*').forEach(e=>{if(e.closest('.film'))return;if(e.closest('details:not([open])')&&e.tagName!=='SUMMARY'&&e.tagName!=='DETAILS')return;const b=e.getBoundingClientRect();if(b.height>0&&b.bottom>r.bottom-2)a.push([e.tagName+'.'+e.className,Math.round(b.bottom-r.top),getComputedStyle(e).display])});return [Math.round(r.height),a.slice(0,8)]}"""
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for w,h in [(1440,900),(390,844),(768,1024)]:
      pg=await b.new_page(viewport={"width":w,"height":h});await pg.goto("http://localhost:8765/",wait_until="networkidle");await pg.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=400){scrollTo(0,y);await new Promise(r=>setTimeout(r,30))} scrollTo(0,0)}");await pg.wait_for_timeout(500)
      for s in ['.hero','#raboty','#uslugi']: print(w,s,await pg.evaluate(JS,s))
    await b.close()
asyncio.run(m())
