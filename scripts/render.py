"""Render a seek(t) HTML composition with the local Edge (no browser download).

Stills:  python -I render.py index.html --stills 0.5,2.6,5.5,7.2,9.5 --out stills/
Video:   python -I render.py index.html --dur 10 --fps 60 --sub 2 --audio music.wav --out reel.mp4

The page must expose  window.ready (promise)  and  async window.seek(t).
--sub N captures N subframes per output frame across half a frame and blends them (motion blur).
Size is read from the page body (e.g. 1080x1920). Needs: pip install playwright, ffmpeg.
"""
import asyncio, os, pathlib, shutil, subprocess, sys, tempfile
from playwright.async_api import async_playwright


def arg(name, default=None):
    a = sys.argv
    return a[a.index(name) + 1] if name in a else default


async def main():
    page_path = pathlib.Path(sys.argv[1]).resolve()
    out = arg('--out', 'out.mp4')
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel='msedge', args=['--force-color-profile=srgb', '--allow-file-access-from-files'])
        page = await browser.new_page()
        await page.goto(page_path.as_uri())
        w, h = await page.evaluate('[document.body.clientWidth || 1080, document.body.clientHeight || 1920]')
        await page.set_viewport_size({'width': w, 'height': h})
        await page.evaluate('window.ready')
        stills = arg('--stills')
        if stills:
            os.makedirs(out, exist_ok=True)
            for s in stills.split(','):
                await page.evaluate(f'window.seek({float(s)})')
                await page.screenshot(path=os.path.join(out, f't{float(s):05.2f}.png'))
            print('stills ->', out)
            await browser.close()
            return
        dur, fps, sub = float(arg('--dur', 10)), int(arg('--fps', 60)), int(arg('--sub', 1))
        tmp = tempfile.mkdtemp(prefix='mm_')
        n = int(round(dur * fps)) * sub
        for i in range(n):
            t = i / (fps * sub) - (0.25 / fps if sub > 1 else 0)   # centre the shutter on the frame
            await page.evaluate(f'window.seek({max(t, 0):.5f})')
            await page.screenshot(path=os.path.join(tmp, f'{i:06d}.jpg'), type='jpeg', quality=94)
            if i % (fps * sub) == 0:
                print(f'  {i / (fps * sub):.0f}s', flush=True)
        await browser.close()
    vf = f'tmix=frames={sub},select=not(mod(n\\,{sub})),setpts=N/({fps}*TB)' if sub > 1 else 'null'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps * sub), '-i', os.path.join(tmp, '%06d.jpg')]
    audio = arg('--audio')
    if audio:
        cmd += ['-i', audio]
    cmd += ['-vf', vf, '-r', str(fps), '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart']
    if audio:
        cmd += ['-c:a', 'aac', '-b:a', '256k', '-shortest']
    subprocess.run(cmd + [out], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print('video ->', out)


asyncio.run(main())
