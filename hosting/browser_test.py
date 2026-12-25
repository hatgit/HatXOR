"""Optional Playwright check of the generated HTML with simulated Vercel headers."""
from pathlib import Path
import json
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
from build import build, APP, VERIFY, SUMS, LANDING


def check(engine, root):
    browser = engine.launch(headless=True)
    page = browser.new_page(viewport={'width':390, 'height':840}, service_workers='block')
    page.set_default_timeout(4500)
    rules = json.loads((root/'vercel.json').read_text())['headers']
    origin = 'https://hatxor.invalid'
    requests, errors = [], []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('console',lambda m: errors.append(m.text[:140]) if m.type=='error' else None)
    def serve(route):
        url = route.request.url
        requests.append(url)
        if url not in [origin+'/'+n for n in ('',LANDING,APP,VERIFY,SUMS)]:
            return route.abort()
        path = url[len(origin):]
        headers = {h['key']:h['value'] for r in rules if r['source'] in ('/(.*)',path)
                   for h in r['headers']}
        name = path[1:] or 'index.html'
        route.fulfill(body=(root/'public'/name).read_bytes(),headers=headers,
                      content_type='text/html; charset=utf-8' if name.endswith('.html') else 'text/plain')
    page.route('**/*',serve)
    page.goto(origin+'/'+LANDING)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert page.locator('script').count()==0
    for name in (APP,VERIFY,SUMS):
        link=page.locator(f'a[download][href="{name}"]')
        if name==VERIFY:
            page.locator('summary').last.click()
        with page.expect_download() as pending:
            link.click()
        assert pending.value.path().read_bytes()==(root/'public'/name).read_bytes()
    page.set_viewport_size({'width':1280,'height':800})
    page.get_by_text('Try it online').click()
    page.locator('[data-page="explore"]').first.click()
    page.locator('#classicTools').click()
    page.wait_for_timeout(700)
    assert len(page.frames)>1 and page.frames[-1].locator('script').count()>=3
    assert not errors,errors
    for name in (APP,VERIFY):
        if name==VERIFY:
            page.goto(origin+'/'+name)
        assert not errors,errors
        page.evaluate("""() => {const s=document.createElement('script');
            s.textContent='window.unexpectedScript=true';document.head.appendChild(s)}""")
        assert not page.evaluate('!!window.unexpectedScript')
        errors.clear()
    assert all(url in [origin+'/'+n for n in ('',LANDING,APP,VERIFY,SUMS)] for url in requests), requests
    browser.close()
    print(engine.name, 'PASS mobile layout, downloads, online map, blocked extra scripts, request list')


if __name__=='__main__':
    with TemporaryDirectory() as temp, sync_playwright() as pw:
        site=Path(temp)/'site'
        build(site)
        check(pw.chromium,site)
