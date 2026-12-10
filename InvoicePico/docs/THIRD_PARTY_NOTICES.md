# Third-party notices

## Project Nayuki QR Code generator

InvoicePico vendors the JavaScript QR Code generator by Project Nayuki as a local ES module in [`src/qrcodegen-nayuki.js`](../src/qrcodegen-nayuki.js). The source file retains the upstream copyright and complete MIT license notice.

- Upstream project: https://www.nayuki.io/page/qr-code-generator-library
- Source repository: https://github.com/nayuki/QR-Code-generator
- License: MIT
- Runtime delivery: vendored locally; no CDN or remote QR service is used.

## Searchable PDF engine and Unicode fonts

- `pdf-lib` 1.17.1 is included as the local browser build in [`src/vendor/pdf-lib-1.17.1.min.js`](../src/vendor/pdf-lib-1.17.1.min.js). License: MIT. The license text is included beside the bundle.
- `@pdf-lib/fontkit` 1.1.1 is included as the local browser build in [`src/vendor/fontkit-1.1.1.umd.min.js`](../src/vendor/fontkit-1.1.1.umd.min.js). License: MIT. The license text is included beside the bundle.
- The bundled PDF-library support packages are `@pdf-lib/standard-fonts` 1.0.0 (MIT), `@pdf-lib/upng` 1.0.1 (MIT), `pako` 1.0.11 (MIT and Zlib), and `tslib` 1.14.1 (0BSD). Their license texts are in [`src/vendor/licenses/`](../src/vendor/licenses/).
- Noto Sans 2.015 Regular and Bold are used for PDF text. The original, unmodified font files are in [`assets/fonts/`](../assets/fonts/) and are licensed under SIL Open Font License 1.1; the full license is included as `NotoSans-OFL.txt`. The font covers Latin, Greek and Cyrillic. PDF exports embed only the glyph subsets used by each document.
- The PDF bundles and fonts are loaded only from local application paths and precached for offline use. No remote font, PDF engine, or document data service is used.
