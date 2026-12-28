"""Launch a temporary browser profile and exercise a local HTML page. No API key."""
import asyncio
import tempfile
from pathlib import Path
from playwright.async_api import async_playwright
from browser_config import choice, launch_spec
from browser_agent import Browser

async def check():
    name = choice()
    if name == "default":
        print("Default mode has no managed browser. Run python -m unittest -v instead.")
        return
    engine, opts = launch_spec(name)
    with tempfile.TemporaryDirectory() as folder:
        async with async_playwright() as pw:
            ctx = await getattr(pw,engine).launch_persistent_context(
                str(Path(folder)/"profile"), headless=False, no_viewport=True, **opts)
            try:
                b = Browser.__new__(Browser)
                b.context, b.page = ctx, await ctx.new_page()
                await b.page.set_content('<title>Jarvis test</title><main>Local browser check</main>')
                if "Local browser check" not in await b.act("read_page",""):
                    raise RuntimeError("Page read failed")
                await b.act("new_tab","")
                await b.act("close_tab","")
                print(name, "passed local launch, page read and tab checks.")
            finally:
                await ctx.close()

if __name__ == "__main__":
    asyncio.run(check())
