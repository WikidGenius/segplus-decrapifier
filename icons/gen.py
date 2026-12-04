# Draws the app icon (a play button with sparkles) at every size the apps need.
import asyncio, sys
from playwright.async_api import async_playwright
def star(cx,cy,r,w):
    k=r*w*0.5
    return f'<path d="M{cx} {cy-r} Q{cx+k} {cy-k} {cx+r} {cy} Q{cx+k} {cy+k} {cx} {cy+r} Q{cx-k} {cy+k} {cx-r} {cy} Q{cx-k} {cy-k} {cx} {cy-r}Z" fill="#8fd0ff"/>'
PLAY='M74 98 L172 152 L74 206 Z'
def art(small):
    # A play button and one large sparkle. Slightly heavier at toolbar sizes.
    return f'<path d="{PLAY}" fill="#fff" stroke="#fff" stroke-width="{14 if small else 10}" stroke-linejoin="round"/>'+star(184,76,52 if small else 48,0.36)
G='<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b2f38"/><stop offset="1" stop-color="#0c0e12"/></linearGradient></defs>'
def ios(s=1024): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 260 260">{G}<rect width="260" height="260" fill="url(#g)"/>{art(False)}</svg>'
def mac(small,s=1024): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 1024 1024">{G}<g transform="translate(100,100) scale({824/260})"><rect width="260" height="260" rx="58" fill="url(#g)"/>{art(small)}</g></svg>'
def glyph():  # Safari tints the toolbar icon itself, so it is a plain shape with no tile
    return '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="30 20 220 220"><path d="'+PLAY+'" stroke="#000" stroke-width="14" stroke-linejoin="round"/>'+star(184,76,54,0.36).replace('#8fd0ff','#000')+'</svg>'
async def main():
    open('icon-ios.svg','w').write(ios()); open('icon-mac.svg','w').write(mac(False)); open('icon-mac-small.svg','w').write(mac(True))
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        async def shot(html,w,h,name,clear,scale=1):
            pg=await b.new_page(viewport={'width':w,'height':h},device_scale_factor=scale)
            await pg.set_content('<body style="margin:0;background:transparent">'+html+'</body>')
            await pg.screenshot(path=name,omit_background=clear); await pg.close()
        await shot(ios(),1024,1024,'ios-1024.png',False)
        for s in (16,32,64,128,256,512,1024): await shot(mac(s<=32,s),s,s,f'mac-{s}.png',True)
        for s in (48,96,128,256): await shot(mac(s<=48,s),s,s,f'../extension/icon-{s}.png',True)
        open('../extension/toolbar-icon.svg','w').write(glyph())
        sheet='<div style="background:#16171b;display:flex;gap:50px;align-items:flex-end;padding:40px;height:320px;box-sizing:border-box">'+mac(False,300)+mac(False,80)+mac(True,40)+mac(True,20)+'<div style="background:#e9e9ee;padding:12px;border-radius:12px">'+mac(True,40)+mac(True,20)+'<span style="margin-left:16px">'+glyph().replace('width="16" height="16"','width="36" height="36"')+'</span></div></div>'
        await shot(sheet,900,320,'sheet.png',False,2)
        await b.close()
asyncio.run(main())
