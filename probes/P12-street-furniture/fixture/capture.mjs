// node fixture/capture.mjs street none A F   |   node fixture/capture.mjs lineup A F      (needs CHROME)
import {chromium} from 'playwright-core';
import http from 'node:http';
import {readFile, mkdir} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [what, ...sets] = process.argv.slice(2);
const server = http.createServer(async (req, res) => { try { const f = path.join(root, decodeURIComponent(req.url.split('?')[0])); const b = await readFile(f);
  res.setHeader('content-type', {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png'}[path.extname(f)] || 'application/octet-stream'); res.end(b); } catch { res.statusCode = 404; res.end(); } }).listen(0);
await new Promise(r => server.once('listening', r)); const port = server.address().port;
const browser = await chromium.launch({executablePath: process.env.CHROME, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
await mkdir(path.join(root, 'shots'), {recursive: true});
async function shot(url, file, size = [1280, 720]) { const page = await browser.newPage({viewport: {width: size[0], height: size[1]}}); page.on('pageerror', e => console.error(file, e.message));
  await page.goto(`http://localhost:${port}/fixture/index.html?${url}&size=${size.join(',')}`); await page.waitForFunction('window.done === true', null, {timeout: 120000});
  await page.locator('canvas').screenshot({path: path.join(root, 'shots', file)}); await page.close(); console.log('shot', file); }
for (const set of sets) {
  if (what === 'street') for (const view of ['drive', 'across', 'close']) await shot(`mode=street&set=${set}&view=${view}${process.env.LIN ? '&lin=1' : ''}`, `street-${set}-${view}${process.env.LIN ? '-lin' : ''}.png`);
  else { const items = JSON.parse(await readFile(path.join(root, 'items.json'), 'utf8')); const names = Object.keys(items);
    await shot(`mode=lineup&set=${set}&names=${names.slice(0, 5).join(',')}`, `lineup-${set}-1.png`, [1600, 520]); await shot(`mode=lineup&set=${set}&names=${names.slice(5).join(',')}`, `lineup-${set}-2.png`, [1600, 520]); }
}
await browser.close(); server.close();
