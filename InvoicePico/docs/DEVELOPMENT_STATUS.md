# Development status

## Language implementation

- Shared interface-language preference is wired into the public landing page and application header.
- Workspace default document language and per-document overrides are stored independently.
- Generated labels and locale-specific dates/numbers use the document language; user-entered content and financial calculations remain unchanged.
- Interface preference and document settings are carried through supported encrypted backup export/import flows.
- Service worker precache includes the i18n module.
- Automated model, syntax, and in-memory browser checks pass locally.

## Outstanding work

- Translate and review every public, sign-in, subscription, application, settings, and editor string for all 23 locales. Current dictionaries are partial, so this batch does not meet full internationalization coverage yet.
- Perform native-speaker review and a visual check of each locale, including mobile header/selector behavior and document previews.
- Verify PDF font coverage on target browsers and embed suitable fonts if reliable multilingual output is required.
- Test actual persistence, backup restore, service-worker update, and PWA install flows in hosted browsers. The in-memory browser harness cannot validate these integrations.
