import asyncio, time
from playwright.async_api import async_playwright

IDLE_SECONDS = 300  # يقفل المتصفح بعد 5 دقايق بدون استخدام

_pw = _browser = _page = None
_last = 0


async def _watch():
    global _browser, _page
    while True:
        await asyncio.sleep(30)
        if time.time() - _last > IDLE_SECONDS:
            try:
                await _browser.close()
            except Exception:
                pass
            _browser = _page = None
            return


async def _get_page():
    global _pw, _browser, _page, _last
    _last = time.time()
    if _page is None or _page.is_closed():
        _pw = _pw or await async_playwright().start()
        _browser = await _pw.chromium.launch(headless=True, args=["--no-sandbox"])
        _page = await _browser.new_page(viewport={"width": 1280, "height": 800})
        asyncio.create_task(_watch())
    return _page


async def state():
    p = await _get_page()
    txt = await p.evaluate("document.body.innerText")
    return f"URL: {p.url}\nTITLE: {await p.title()}\n{txt[:3000]}"


async def open_url(url):
    p = await _get_page()
    await p.goto(url, timeout=30000)
    return await state()


async def click(text):
    p = await _get_page()
    await p.get_by_text(text).first.click(timeout=8000)
    await p.wait_for_timeout(1500)
    return await state()


async def type_text(field, text, press_enter=False):
    p = await _get_page()
    box = p.get_by_label(field).or_(p.get_by_placeholder(field)).first
    await box.fill(text, timeout=8000)
    if press_enter:
        await box.press("Enter")
    await p.wait_for_timeout(1500)
    return await state()


async def screenshot():
    p = await _get_page()
    await p.screenshot(path="/tmp/shot.png")
    return "تم التصوير"
