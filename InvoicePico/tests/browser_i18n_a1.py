"""A.1 public/sign-in/dashboard localization integration check.

Run against the local GitHub Pages-shaped path:
  python -m http.server 8766 --directory ..
  python tests/browser_i18n_a1.py
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.environ.get("INVOICEPICO_TEST_URL", "http://127.0.0.1:8766/InvoicePico/")
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
WIDTHS = [320, 375, 390, 430, 768, 1024, 1440]
REPRESENTATIVE = ["fi", "de", "et", "el", "uk"]
UNCHANGED_VALID = {
    ("sv", "Status"), ("nb", "Status"), ("da", "Status"), ("de", "Status"),
    ("nl", "Status"), ("pl", "Status"), ("pt-BR", "Status"),
    ("fr", "Client"), ("ro", "Client"), ("fr", "Actions"),
    ("fr", "Entrepreneur"),
}
LOCALE_CHECKS = [
    ("Pricing", ".landing-links a[data-target=pricing]"),
    ("Welcome to InvoicePico.", ".auth-main h1"),
    ("Good to see you.", ".page-head h1"),
]
SCOPE_KEYS = [
    "Good to see you.", "A considered view of your business, with everything close at hand.",
    "Scan contact", "Create invoice", "Received", "Paid invoice total", "Awaiting payment",
    "Sent and overdue invoices", "Across all document types", "Saved local contacts",
    "Revenue overview", "Paid invoice values over the last seven months", "Local insights",
    "Quick actions", "Less clicking. More doing.", "New invoice", "New quote", "Add client",
    "Back up", "Scan & import", "Payroll statement",
    "This workspace is stored only in this browser. Export a backup before switching devices.",
    "Recent documents", "Your latest work, instantly accessible.", "View all", "Your studio",
    "We don't store your business documents on a server.", "Workspace", "Private on-device",
    "Switch appearance", "Mobile navigation", "Dashboard", "Home", "More", "Items & services",
    "Plans & billing", "Help & privacy", "Switch workspace", "Skip to content", "InvoicePico home",
    "InvoicePico landing page", "test workspace", "Export PDF", "Amount", "Client", "Due / period",
    "Status", "Actions", "Edit document", "Highlights", "Business name",
    "Simple", "Advanced", "Entrepreneur",
]

def launch_options():
    opts = {"headless": True, "args": ["--no-sandbox"]}
    if os.environ.get("INVOICEPICO_BROWSER"):
        opts["executable_path"] = os.environ["INVOICEPICO_BROWSER"]
    elif EDGE.exists():
        opts["executable_path"] = str(EDGE)
    return opts

with sync_playwright() as p:
    browser = p.chromium.launch(**launch_options())
    context = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(BASE, wait_until="networkidle")
    page.wait_for_selector(".landing h1")

    catalog = page.evaluate("""async () => { const m=await import('./src/i18n.js');
      return {locales:m.LANGUAGES.map(x=>x.code)} }""")
    def tr(key, locale):
        return page.evaluate("""async ({key,locale}) => { const m=await import('./src/i18n.js'); return m.t(key,locale) }""", {"key": key, "locale": locale})
    def go(route):
        page.evaluate("r => location.hash = '#' + r", route)
        page.wait_for_timeout(80)
    unresolved = []
    for locale in catalog["locales"]:
        selector = page.locator("[data-interface-language]").first
        selector.select_option(locale)
        page.wait_for_timeout(12)
        actual = page.locator(LOCALE_CHECKS[0][1]).inner_text().strip()
        expected = tr("Pricing", locale)
        assert actual == expected, f"Landing pricing binding failed for {locale}: {actual!r} != {expected!r}"
        for key in SCOPE_KEYS:
            if locale != "en" and tr(key, locale) == key and (locale, key) not in UNCHANGED_VALID:
                unresolved.append((locale, key))

    page.locator('a[href="#/signin"]').first.click()
    page.wait_for_selector(".auth-main h1")
    draft = page.locator('input[name="workspaceName"]')
    draft.fill("A.1 unsaved workspace")
    for locale in catalog["locales"]:
        page.locator("[data-interface-language]").first.select_option(locale)
        expected = tr("Welcome to InvoicePico.", locale)
        assert page.locator(".auth-main h1").inner_text().strip() == expected, f"Sign-in text did not switch in {locale}"
        assert draft.input_value() == "A.1 unsaved workspace", f"Sign-in draft was lost in {locale}"
        card_label = tr("Entrepreneur", locale) + " " + tr("test workspace", locale)
        assert page.locator('[data-action="open-demo"][data-plan="entrepreneur"] strong').inner_text().strip() == card_label

    page.locator("[data-interface-language]").first.select_option("en")
    page.locator('[data-action="open-demo"][data-plan="entrepreneur"]').click()
    page.wait_for_timeout(250)
    go("/app/dashboard")
    page.wait_for_selector(".app-shell .page-head h1")
    for locale in catalog["locales"]:
        page.locator("[data-interface-language]").first.select_option(locale)
        expected = tr("Good to see you.", locale)
        assert page.locator(".page-head h1").inner_text().strip() == expected, f"Dashboard heading did not switch in {locale}"
        assert page.locator(".nav-item[href='#/app/dashboard'] span").inner_text().strip() == tr("Dashboard", locale)
        assert page.locator(".mobile-nav").get_attribute("aria-label") == tr("Mobile navigation", locale)
        assert page.evaluate("location.hash") == "#/app/dashboard", f"Route changed while switching to {locale}"

    for locale in REPRESENTATIVE:
        page.locator("[data-interface-language]").first.select_option(locale)
        for width in WIDTHS:
            for route, label in [("/app/dashboard", "Dashboard"), ("/", "Landing"), ("/signin", "Sign-in")]:
                go(route)
                page.set_viewport_size({"width": width, "height": 900})
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"{label} overflow at {width}px, {locale}"
        page.set_viewport_size({"width": 1440, "height": 1000})
        go("/app/dashboard")

    assert not errors, f"Browser errors: {errors}"
    print(f"A.1 integration: PASS — 23 locales, landing/sign-in/dashboard runtime switching, route and draft preservation, 7 responsive widths across {len(REPRESENTATIVE)} locales.")
    print(f"A.1 dashboard/shared gate: {'PASS' if not unresolved else 'FAIL'} — {len(unresolved)} unresolved values; natural identical forms are accepted for Status (sv, nb, da, de, nl, pl, pt-BR), Client (fr, ro), Actions (fr), and Entrepreneur (fr).")
    if unresolved:
        print("First unresolved values:", unresolved[:30])
    context.close()
    browser.close()
    if unresolved:
        raise SystemExit(1)
