import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';

const read=path=>readFile(new URL(`../${path}`,import.meta.url),'utf8');

test('B.3.3.1 PDF engine dependencies, Unicode fonts, and offline shell stay locally bundled',async()=>{
  const pkg=JSON.parse(await read('package.json'));
  assert.equal(pkg.dependencies['pdf-lib'],'1.17.1');
  assert.equal(pkg.dependencies['@pdf-lib/fontkit'],'1.1.1');
  const pdf=await read('src/pdf.js'),sw=await read('sw.js'),notices=await read('docs/THIRD_PARTY_NOTICES.md');
  assert.match(pdf,/pdf\.embedFont\(regularBytes,\{subset:true\}\)/);
  assert.match(pdf,/pdf\.embedFont\(boldBytes,\{subset:true\}\)/);
  assert.match(pdf,/page\.drawText\(value/);
  assert.match(pdf,/validatePdfTextGlyphs/);
  assert.match(pdf,/fetch\(new URL\(path,document\.baseURI\)\)/);
  assert.match(pdf,/new URL\(path,document\.baseURI\)/);
  assert.match(sw,/\.\/assets\/fonts\/NotoSans-Regular\.ttf/);
  assert.match(sw,/\.\/assets\/fonts\/NotoSans-Bold\.ttf/);
  assert.match(sw,/\.\/src\/vendor\/pdf-lib-1\.17\.1\.min\.js/);
  assert.match(sw,/\.\/src\/vendor\/fontkit-1\.1\.1\.umd\.min\.js/);
  assert.match(notices,/Noto Sans[\s\S]*SIL Open Font License/i);
  assert.match(notices,/pdf-lib[\s\S]*MIT/i);
  assert.match(notices,/fontkit[\s\S]*MIT/i);
  for(const path of ['assets/fonts/NotoSans-Regular.ttf','assets/fonts/NotoSans-Bold.ttf','assets/fonts/NotoSans-OFL.txt','src/vendor/pdf-lib-1.17.1.min.js','src/vendor/fontkit-1.1.1.umd.min.js']){
    const bytes=await readFile(new URL(`../${path}`,import.meta.url));assert.ok(bytes.length>1000,`${path} must be bundled and non-empty`);
  }
});
