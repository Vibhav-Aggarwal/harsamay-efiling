import asyncio
import json
import os
import sys
import time

from playwright.async_api import async_playwright

S = os.path.dirname(os.path.abspath(__file__))
URL = sys.argv[1]
PROXY = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != "-" else None
TAG = sys.argv[3] if len(sys.argv) > 3 else "d"


async def dump(page):
    els = await page.eval_on_selector_all(
        "input, button, select, textarea, a",
        "es=>es.filter(e=>e.offsetParent).map(e=>({t:e.tagName,type:e.type||'',id:e.id||'',name:e.name||'',ph:e.placeholder||'',txt:(e.innerText||e.value||'').trim().slice(0,50),href:(e.href||'').slice(0,80)})).filter(e=>e.t!='A'||e.txt)",
    )
    for e in els:
        print("EL:", json.dumps(e, ensure_ascii=False), flush=True)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(
            headless=True, proxy={"server": PROXY} if PROXY else None
        )
        ctx = await b.new_context(
            viewport={"width": 1450, "height": 1100},
            ignore_https_errors=True,
            accept_downloads=True,
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
        )
        page = await ctx.new_page()
        await page.goto(URL, timeout=90000, wait_until="domcontentloaded")
        await page.wait_for_timeout(6000)
        await page.screenshot(path=os.path.join(S, f"{TAG}_live.png"), full_page=True)
        await dump(page)
        print("READY", flush=True)
        d = time.time() + 14400
        while time.time() < d:
            cp = os.path.join(S, f"{TAG}_cmd.txt")
            cmd = None
            if os.path.exists(cp):
                cmd = open(cp).read().strip()
                os.remove(cp)
            if cmd:
                print("CMD:", cmd[:120], flush=True)
                try:
                    if cmd == "shot":
                        await page.screenshot(
                            path=os.path.join(S, f"{TAG}_live.png"), full_page=True
                        )
                        print("SHOT", flush=True)
                    elif cmd == "shotv":
                        await page.screenshot(path=os.path.join(S, f"{TAG}_live.png"))
                        print("SHOT", flush=True)
                    elif cmd == "dump":
                        await dump(page)
                    elif cmd == "text":
                        open(os.path.join(S, f"{TAG}_live.txt"), "w").write(
                            await page.inner_text("body")
                        )
                        print("TEXT", flush=True)
                    elif cmd == "url":
                        print("URL:", page.url, flush=True)
                    elif cmd.startswith("goto:"):
                        await page.goto(
                            cmd[5:], timeout=60000, wait_until="domcontentloaded"
                        )
                        await page.wait_for_timeout(5000)
                        print("NAV", page.url, flush=True)
                    elif cmd.startswith("click:"):
                        await page.locator(cmd[6:]).first.click(timeout=15000)
                        await page.wait_for_timeout(4000)
                        print("CLICKED", flush=True)
                    elif cmd.startswith("type:"):
                        _, sel, txt = cmd.split(":", 2)
                        el = page.locator(sel).first
                        await el.click()
                        await el.fill("")
                        await el.press_sequentially(txt, delay=40)
                        print("TYPED", flush=True)
                    elif cmd.startswith("setval:"):
                        _, sel, txt = cmd.split(":", 2)
                        await page.locator(sel).first.fill(txt)
                        print("SET", flush=True)
                    elif cmd.startswith("select:"):
                        _, sel, val = cmd.split(":", 2)
                        try:
                            await page.locator(sel).first.select_option(label=val)
                        except Exception:
                            await page.locator(sel).first.select_option(value=val)
                        await page.wait_for_timeout(2500)
                        print("SELECTED", flush=True)
                    elif cmd.startswith("options:"):
                        opts = await page.locator(cmd[8:]).first.evaluate(
                            "s=>Array.from(s.options).map(o=>o.value+' | '+o.textContent.trim())"
                        )
                        print("OPTS:", " || ".join(opts)[:3000], flush=True)
                    elif cmd.startswith("capshot:"):
                        await page.locator(cmd[8:]).first.screenshot(
                            path=os.path.join(S, f"{TAG}_live.png")
                        )
                        print("SHOT", flush=True)
                    elif cmd.startswith("upload:"):
                        _, sel, f = cmd.split(":", 2)
                        await page.locator(sel).first.set_input_files(f)
                        print("UPLOADED", flush=True)
                    elif cmd.startswith("js:"):
                        r = await page.evaluate(cmd[3:])
                        print("JS:", str(r)[:500], flush=True)
                    elif cmd.startswith("pdf:"):
                        await page.pdf(path=cmd[4:])
                        print("PDF", flush=True)
                    elif cmd == "quit":
                        break
                except Exception as ex:
                    print("FAIL:", str(ex)[:200], flush=True)
            await asyncio.sleep(1.5)
        await b.close()
        print("CLOSED", flush=True)


asyncio.run(main())
