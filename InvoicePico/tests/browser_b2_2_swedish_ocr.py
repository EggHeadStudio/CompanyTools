"""B.2.2 focused browser acceptance for Swedish Bankgirot OCR setup and issue flow."""
import os
from playwright.sync_api import sync_playwright
BASE=os.environ.get("INVOICEPICO_TEST_URL", "http://127.0.0.1:8766/InvoicePico/")
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={"width":1440,"height":1000})
    errors=[];page.on("pageerror",lambda error:errors.append(str(error)))
    page.goto(BASE,wait_until="domcontentloaded")
    page.evaluate("location.hash='#/signin'")
    page.locator('[data-action="open-demo"][data-plan="simple"]').click()
    page.wait_for_timeout(500)
    page.evaluate("location.hash='#/app/settings'")
    page.wait_for_timeout(500)
    page.locator('#settings-form').wait_for()
    page.locator('[name=country]').select_option('Sweden')
    page.locator('[name=currency]').select_option('SEK')
    page.locator('[name=paymentProfileCountry]').select_option('SE')
    page.locator('[name=bankgiro]').fill('1234567')
    page.locator('[name=swedishOcrMode]').select_option('ocr2')
    page.locator('#settings-form button[type=submit]').click()
    page.wait_for_timeout(250)
    page.reload(wait_until='domcontentloaded')
    page.wait_for_timeout(500)
    page.locator('#settings-form').wait_for()
    assert page.locator('[name=bankgiro]').input_value()=='1234567'
    assert page.locator('[name=swedishOcrMode]').input_value()=='ocr2'
    page.evaluate("location.hash='#/app/documents'")
    page.wait_for_timeout(500)
    page.locator('[data-action="new-doc"][data-kind="invoice"]').first.click()
    page.locator('[data-payment-profile-field]').select_option('SE')
    page.locator('[data-payment-reference-field="scheme"]').select_option('seOcr')
    page.locator('[data-action="generate-payment-reference"]').wait_for()
    page.locator('[data-action="generate-payment-reference"]').click()
    page.wait_for_function("document.querySelector('[data-payment-reference-field=\"value\"]')?.value.length>=2")
    value=page.locator('[data-payment-reference-field="value"]').input_value()
    assert value.isdigit() and 2<=len(value)<=25
    assert page.locator('[data-payment-reference-field="value"]').get_attribute('aria-invalid')=='false'
    assert page.locator('[data-doc-field="status"]').input_value()=='draft'
    page.locator('[data-interface-language]').first.select_option('sv')
    assert page.locator('[data-payment-reference-field="value"]').input_value()==value
    for width in [320,375,390,430,768,1024,1440,1920]:
        page.set_viewport_size({'width':width,'height':900})
        for locale in ['sv','fi','en','de']:
            page.locator('[data-interface-language]').first.select_option(locale)
            assert page.locator('[data-payment-reference-field=\"value\"]').input_value()==value
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'),f'horizontal overflow at {width}px / {locale}'
    assert not errors,errors
    browser.close()
