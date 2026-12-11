import asyncio, os, pathlib
from playwright.async_api import async_playwright
OUT = os.environ.get('OVERLAY_DIR', 'overlay_frames'); os.makedirs(OUT, exist_ok=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel='msedge', args=['--allow-file-access-from-files'])
        pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
        await pg.goto(pathlib.Path('overlay.html').resolve().as_uri()); await pg.evaluate('window.ready')
        for f in range(1, 29 * 24 + 1):
            await pg.evaluate(f'window.seek({(f - 1) / 24})')
            await pg.screenshot(path=f'{OUT}/o_{f:04d}.png', omit_background=True)
        await b.close()
asyncio.run(main()); print('overlay done')
