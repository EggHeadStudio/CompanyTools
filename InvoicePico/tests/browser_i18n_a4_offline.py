"""A.4 PWA app-shell update, offline localization and local-data retention test."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.environ.get("INVOICEPICO_TEST_URL", "http://127.0.0.1:8766/InvoicePico/")
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
LOCALES = ["en", "fi", "et", "sv", "nb", "da", "de", "es", "tr", "fr", "it", "nl", "pl", "pt-PT", "pt-BR", "uk", "cs", "sk", "hu", "ro", "el", "lt", "lv"]
EXPECTED_MODULES = ["src/i18n-c4.js","src/app-config.js", "CompanyToolsCore/src/v1/index.js","CompanyToolsCore/src/v1/config.js","CompanyToolsCore/src/v1/i18n.js","CompanyToolsCore/src/v1/storage.js","CompanyToolsCore/src/v1/operations.js","CompanyToolsCore/src/v1/backup.js","CompanyToolsCore/src/v1/ui.js","src/i18n-c2.js", "src/backup-crypto.js", "src/backup-validation.js", "src/backup-file.js", "src/backup-ui.js", "src/backup-jobs.js", "src/backup-worker.js", "src/storage-health.js", "src/i18n-c1.js", "src/i18n.js", "src/i18n-extra.js", "src/i18n-generated.js", "src/i18n-a1-public.js", "src/i18n-a2-editor.js", "src/i18n-a3-1.js", "src/i18n-a3-2.js", "src/i18n-b1.js", "src/i18n-b2-1.js", "src/i18n-b2-2.js", "src/i18n-b3-2.js", "src/i18n-b4-1.js", "src/i18n-b4-2.js", "src/i18n-b4-3-1.js", "src/i18n-b4-3-2.js", "src/i18n-b4-4-1.js", "src/recurring-invoices.js", "src/payment-reminders.js", "src/payment-reference.js", "src/payment-code-epc.js", "src/qrcodegen-nayuki.js"]


def launch_options():
    options = {"headless": True, "args": ["--no-sandbox"]}
    if os.environ.get("INVOICEPICO_BROWSER"):
        options["executable_path"] = os.environ["INVOICEPICO_BROWSER"]
    elif EDGE.exists():
        options["executable_path"] = str(EDGE)
    return options


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(**launch_options())
    context = browser.new_context(viewport={"width": 390, "height": 844}, service_workers="allow")
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(BASE, wait_until="domcontentloaded")
    page.wait_for_selector("#app")
    assert page.evaluate("'serviceWorker' in navigator"), "Service workers are unavailable in this browser context"
    page.evaluate("location.hash='#/signin'")
    page.locator('[data-action="open-demo"][data-plan="entrepreneur"]').click()
    page.wait_for_selector("main#page-content")
    page.wait_for_function("!!navigator.serviceWorker.controller", timeout=20000)

    initial = page.evaluate("""async()=>{
      const registration=await navigator.serviceWorker.ready;
      const keys=await caches.keys(),cacheName=keys.find(key=>key.startsWith('invoicepico-shell-'));
      const cache=await caches.open(cacheName);
      const requests=await cache.keys();
      const urls=requests.map(request=>new URL(request.url).pathname);
      const db=await import('./src/db.js');
      const id=localStorage.getItem('invoicepico_active'),workspace=await db.readWorkspace(id);
      if(workspace){workspace.name='A4 offline synthetic';workspace.org.name='A4 offline synthetic';await db.writeWorkspace(workspace)}
      return {scope:registration.scope,cacheNames:keys,cacheName,urls,workspaceName:workspace?.name||null,base:location.pathname};
    }""")
    assert initial["scope"].endswith("/CompanyTools/InvoicePico/"), f"Unexpected service-worker scope: {initial['scope']}"
    assert all(any(url.endswith("/" + module) for url in initial["urls"]) for module in EXPECTED_MODULES), f"Localization module missing from app-shell cache: {initial['urls']}"
    assert not any("tesseract" in url.lower() or url.endswith(".wasm") for url in initial["urls"]), "Large OCR engine assets must not be in the app-shell precache"
    assert initial["workspaceName"] == "A4 offline synthetic", "Synthetic local workspace was not stored"

    page.evaluate("""async()=>{
      const old=await caches.open('invoicepico-shell-v0.9.8');
      await old.put(new Request(new URL('./old-shell-marker',location.href)),new Response('stale'));
      const registrations=await navigator.serviceWorker.getRegistrations();
      await Promise.all(registrations.map(registration=>registration.unregister()));
    }""")
    page.reload(wait_until="domcontentloaded")
    page.wait_for_selector("#app")
    page.wait_for_function("!!navigator.serviceWorker.controller", timeout=20000)
    migration = page.evaluate("""async()=>{
      const cachesNow=await caches.keys(),db=await import('./src/db.js'),id=localStorage.getItem('invoicepico_active'),workspace=await db.readWorkspace(id);
      return {caches:cachesNow,workspaceName:workspace?.name||null};
    }""")
    assert "invoicepico-shell-v0.9.8" not in migration["caches"], f"Old release shell cache was not removed: {migration['caches']}"
    assert migration["workspaceName"] == initial["workspaceName"], "Service-worker update altered IndexedDB workspace data"

    context.set_offline(True)
    page.reload(wait_until="domcontentloaded")
    page.wait_for_selector("main#page-content")
    offline = page.evaluate("""async cacheName=>{
      const i18n=await import('./src/i18n.js'),cache=await caches.open(cacheName),requests=await cache.keys();
      const urls=requests.map(request=>new URL(request.url).pathname);
      return {locales:i18n.LANGUAGES.map(item=>item.code),moduleTranslations:await Promise.all(['Dashboard','Settings','Invoice','Subtotal','Payment reference','Additional information'].map(async key=>[key,i18n.t(key,'fi')])),hash:location.hash,urls};
    }""",initial["cacheName"])
    assert offline["locales"] == LOCALES, "The full locale catalog did not load offline"
    assert all(value for _, value in offline["moduleTranslations"]), "A localized string failed to load offline"
    selector = page.locator("[data-interface-language]").first
    before_route = page.evaluate("location.hash")
    for locale in LOCALES:
        selector.select_option(locale)
        assert page.evaluate("location.hash") == before_route, f"Offline language switch changed route in {locale}"
    after = page.evaluate("""async()=>{const db=await import('./src/db.js'),id=localStorage.getItem('invoicepico_active'),workspace=await db.readWorkspace(id);return {name:workspace?.name||null,language:localStorage.getItem('invoicepico_interface_language')} }""")
    assert after["name"] == initial["workspaceName"], "Offline language switching changed workspace data"
    assert after["language"] == "lv", "Offline interface-language preference was not saved"
    assert not errors, f"Offline browser errors: {errors}"
    print(f"A.4 offline/PWA acceptance passed at {initial['base']}: all {len(LOCALES)} locales available offline; app-shell modules cached; old cache removed; IndexedDB retained; OCR engine binaries not precached.")
    context.set_offline(False)
    browser.close()
