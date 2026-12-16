// node fixture/capture.mjs <set ...>  with HOURS=noon,morning,late  (default noon)   (needs CHROME)
import {chromium} from 'playwright-core';
import http from 'node:http';
import {readFile, mkdir} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'); const sets = process.argv.slice(2); const hours = (process.env.HOURS || 'noon').split(',');
const server = http.createServer(async (req, res) => { try { const b = await readFile(path.join(root, decodeURIComponent(req.url.split('?')[0])));
  res.setHeader('content-type', {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png'}[path.extname(req.url.split('?')[0])] || 'application/octet-stream'); res.end(b); } catch { res.statusCode = 404; res.end(); } }).listen(0);
await new Promise(r => server.once('listening', r)); const port = server.address().port;
const browser = await chromium.launch({executablePath: process.env.CHROME, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
await mkdir(path.join(root, 'shots'), {recursive: true});
for (const set of sets) for (const hour of hours) for (const view of ['drive', 'up']) {
  const page = await browser.newPage({viewport: {width: 1280, height: 720}}); page.on('pageerror', e => console.error(set, hour, view, e.message));
  await page.goto(`http://localhost:${port}/fixture/index.html?set=${set}&hour=${hour}&view=${view}${process.env.FLAT ? '&flat=1' : ''}`); await page.waitForFunction('window.done === true', null, {timeout: 120000});
  await page.locator('canvas').screenshot({path: path.join(root, 'shots', `${set}-${hour}-${view}${process.env.FLAT ? '-flat' : ''}.png`)}); await page.close(); console.log('shot', set, hour, view);
}
await browser.close(); server.close();
