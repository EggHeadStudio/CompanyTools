"""A.1 full public surface localization, route/state, and responsive acceptance."""
import os
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright

BASE = os.environ.get("INVOICEPICO_TEST_URL", "http://127.0.0.1:8766/InvoicePico/")
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
WIDTHS = [320, 375, 390, 430, 768, 1024, 1440, 1920]
REPRESENTATIVE = ["en", "fi", "et", "de", "el", "uk"]
NATURAL_IDENTICAL = {"FAQ", "Product", "Privacy"}
DASHBOARD_KEYS = [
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
    "Status", "Actions", "Edit document", "Highlights", "Business name", "Simple", "Advanced", "Entrepreneur",
]
NATURAL_LOCALE_FORMS = {
    ("sv", "FAQ"), ("nb", "FAQ"), ("da", "FAQ"), ("de", "FAQ"),
    ("fr", "FAQ"), ("uk", "FAQ"), ("cs", "FAQ"), ("sk", "FAQ"),
    ("el", "FAQ"), ("lv", "FAQ"), ("nl", "Product"), ("fr", "Entrepreneur"),
    ("sv", "Status"), ("nb", "Status"), ("da", "Status"), ("de", "Status"),
    ("nl", "Status"), ("pl", "Status"), ("pt-BR", "Status"),
    ("fr", "Client"), ("ro", "Client"), ("fr", "Actions"),
    # Existing native style names now shown in the public layout-choice list.
    # Same exact pairs as the established global/A.3.2 gates, asserted below.
    ("sv", "Modern"), ("de", "Modern"), ("tr", "Modern"), ("fr", "Compact"),
    ("nl", "Modern"), ("nl", "Compact"), ("ro", "Modern"), ("ro", "Compact"),
}


def launch_options():
    opts = {"headless": True, "args": ["--no-sandbox"]}
    if os.environ.get("INVOICEPICO_BROWSER"):
        opts["executable_path"] = os.environ["INVOICEPICO_BROWSER"]
    elif EDGE.exists():
        opts["executable_path"] = str(EDGE)
    return opts


def surface_snapshot(page, selector):
    return page.evaluate("""selector => {
      const root=document.querySelector(selector); if(!root) throw new Error('Missing '+selector);
      const ignored='[data-no-i18n],[data-interface-language]';
      const texts=[];const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
      while(walker.nextNode()){
        const node=walker.currentNode,el=node.parentElement,value=(node.nodeValue||'').trim();
        if(!value||el.closest(ignored)||el.closest('option'))continue;
        if(/^[·—–.,;:!?/]+$/.test(value))continue;
        texts.push(value);
      }
      const attrs=[];
      for(const el of root.querySelectorAll('*')){
        if(el.closest(ignored))continue;
        for(const name of ['aria-label','title','placeholder']){
          const value=el.getAttribute(name);if(value)attrs.push([name,value]);
        }
      }
      return {texts,attrs};
    }""", selector)


with sync_playwright() as p:
    browser = p.chromium.launch(**launch_options())
    context = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(BASE, wait_until="networkidle")
    page.wait_for_selector(".landing h1")
    catalog = page.evaluate("""async () => { const m=await import('./src/i18n.js');
      return {locales:m.LANGUAGES.map(x=>x.code), publicKeys:m.A1_PUBLIC_KEYS} }""")

    def tr(key, locale):
        return page.evaluate("""async ({key,locale}) => { const m=await import('./src/i18n.js'); return m.t(key,locale) }""", {"key": key, "locale": locale})

    def choose(locale):
        reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
        page.wait_for_timeout(15)

    def go(route):
        page.evaluate("r => location.hash = '#' + r", route)
        page.wait_for_timeout(90)

    source_surfaces = {}
    for route, selector in [("/", ".landing"), ("/signin", ".auth-layout")]:
        go(route)
        choose("en")
        source_surfaces[route] = surface_snapshot(page, selector)

    unresolved = []
    # Every A.1 source key has a real target value, including UI not visible above the fold.
    for locale in catalog["locales"]:
        for key in catalog["publicKeys"]:
            if locale != "en" and tr(key, locale) == key and (locale, key) not in NATURAL_LOCALE_FORMS:
                unresolved.append((locale, "catalog", key))

    for locale in catalog["locales"]:
        go("/")
        choose(locale)
        assert page.locator(".landing h1").inner_text().strip() != "Business documents, beautifully simple." if locale != "en" else True
        actual = surface_snapshot(page, ".landing")
        expected_native_styles={"sv":["Modern"],"de":["Modern"],"tr":["Modern"],"fr":["Compact"],"nl":["Modern","Compact"],"ro":["Modern","Compact"]}
        for expected_style in expected_native_styles.get(locale,[]):
            assert tr(expected_style,locale)==expected_style
            assert expected_style in page.locator('.price-card').nth(2).locator('.plan-list').inner_text()
        baseline = source_surfaces["/"]
        assert len(actual["texts"]) == len(baseline["texts"]), f"Landing text-node structure changed in {locale}"
        assert len(actual["attrs"]) == len(baseline["attrs"]), f"Landing attribute structure changed in {locale}"
        if locale != "en":
            for source, value in zip(baseline["texts"], actual["texts"]):
                if value == source and source not in NATURAL_IDENTICAL and (locale, source) not in NATURAL_LOCALE_FORMS:
                    unresolved.append((locale, "landing text", source))
            for (name, source), (_, value) in zip(baseline["attrs"], actual["attrs"]):
                if value == source:
                    unresolved.append((locale, "landing attribute", f"{name}: {source}"))
        if locale != "en":
            selector_label = page.locator(".landing-links").get_attribute("aria-label")
            assert selector_label == tr("Landing navigation", locale), f"Landing aria label failed for {locale}"

    # Public navigation retains the shared language and unsaved workspace name.
    go("/signin")
    page.wait_for_selector(".auth-main h1")
    draft = page.locator('input[name="workspaceName"]')
    reveal_control(draft).fill("A.1 unsaved workspace")
    for locale in catalog["locales"]:
        choose(locale)
        expected = tr("Welcome to InvoicePico.", locale)
        assert page.locator(".auth-main h1").inner_text().strip() == expected, f"Sign-in heading failed for {locale}"
        assert draft.input_value() == "A.1 unsaved workspace", f"Sign-in draft was lost in {locale}"
        assert page.locator('input[name="workspaceName"]').get_attribute("placeholder") == tr("Your business name", locale)
        language_control=page.locator("[data-interface-language]").first
        assert language_control.get_attribute("aria-label") == tr("Interface language", locale)
        assert language_control.get_attribute("title") == tr("Interface language", locale)
        card_label = tr("Entrepreneur", locale) + " · " + tr("test workspace", locale)
        assert page.locator('[data-action="open-demo"][data-plan="entrepreneur"] strong').inner_text().strip() == card_label
        actual = surface_snapshot(page, ".auth-layout")
        baseline = source_surfaces["/signin"]
        assert len(actual["texts"]) == len(baseline["texts"]), f"Sign-in text-node structure changed in {locale}"
        assert len(actual["attrs"]) == len(baseline["attrs"]), f"Sign-in attribute structure changed in {locale}"
        if locale != "en":
            for source, value in zip(baseline["texts"], actual["texts"]):
                if value == source and source not in NATURAL_IDENTICAL and (locale, source) not in NATURAL_LOCALE_FORMS:
                    unresolved.append((locale, "sign-in text", source))
            for (name, source), (_, value) in zip(baseline["attrs"], actual["attrs"]):
                if value == source:
                    unresolved.append((locale, "sign-in attribute", f"{name}: {source}"))

    # Preserve the already completed dashboard/shared-navigation portion of A.1.
    go("/signin")
    choose("en")
    reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click()
    page.wait_for_selector(".app-shell .page-head h1")
    for locale in catalog["locales"]:
        choose(locale)
        for key in DASHBOARD_KEYS:
            if locale != "en" and tr(key, locale) == key and (locale, key) not in NATURAL_LOCALE_FORMS:
                unresolved.append((locale, "dashboard source", key))
        assert page.locator(".page-head h1").inner_text().strip() == tr("Good to see you.", locale)
        assert page.locator(".nav-item[href='#/app/dashboard'] span").inner_text().strip() == tr("Dashboard", locale)
        assert page.locator(".mobile-nav").get_attribute("aria-label") == tr("Mobile navigation", locale)
        assert page.evaluate("location.hash") == "#/app/dashboard", f"Dashboard route changed while switching to {locale}"

    # Responsive check for the complete public and sign-in views at all requested widths.
    for locale in REPRESENTATIVE:
        choose(locale)
        for width in WIDTHS:
            page.set_viewport_size({"width": width, "height": 900})
            for route, selector, name in [("/", ".landing", "landing"), ("/signin", ".auth-layout", "sign-in")]:
                go(route)
                page.wait_for_selector(selector)
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"{name} horizontal overflow at {width}px, {locale}"
                assert page.locator("[data-interface-language]").first.is_visible(), f"Language control hidden at {width}px, {locale}"
                if route == "/":
                    visual = page.locator(".hero-picture img").evaluate("img => ({current:img.currentSrc,complete:img.complete,width:img.naturalWidth})")
                    assert visual["complete"] and visual["width"] > 0, f"Hero image did not load at {width}px, {locale}: {visual}"
                    expected_asset = "bg_mobile.webp" if width <= 1023 else "bg_desktop.webp"
                    assert expected_asset in visual["current"], f"Wrong responsive hero source at {width}px: {visual}"
        page.set_viewport_size({"width": 1440, "height": 1000})

    # Demo interaction remains demo-only; create-workspace persists and shows a localized notice.
    go("/signin")
    choose("fi")
    reveal_control(draft).fill("   ")
    draft.press("Enter")
    page.wait_for_selector(".toast")
    assert page.locator(".toast").inner_text().strip() == tr("Please enter a business name.", "fi")
    reveal_control(draft).fill("A.1 Local demo")
    draft.press("Enter")
    page.wait_for_selector(".app-shell .page-head h1")
    page.wait_for_timeout(300)
    assert page.locator(".toast").inner_text().strip() == tr("New local workspace created.", "fi")
    assert page.evaluate("location.hash").startswith("#/app/")

    assert not errors, f"Browser errors: {errors}"
    print(f"A.1 public localization: {'PASS' if not unresolved else 'FAIL'} — {len(unresolved)} unchanged source candidates; {len(catalog['locales'])} locales.")
    print(f"A.1 responsive: PASS — landing and sign-in, widths {WIDTHS}, locales {REPRESENTATIVE}; responsive hero assets loaded.")
    print("A.1 interactions: PASS — language switching without reload, route and sign-in draft retention, localized workspace creation notice.")
    if unresolved:
        print("Unresolved unique candidates:", sorted({(kind, text) for _, kind, text in unresolved}))
    context.close()
    browser.close()
    if unresolved:
        raise SystemExit(1)
