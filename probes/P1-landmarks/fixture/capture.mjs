// Renders each arm's GLBs: node fixture/capture.mjs [arm ...]   (needs CHROME)
import {chromium} from 'playwright-core';
import http from 'node:http';
import {readFile, mkdir} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const arms = process.argv.slice(2).length ? process.argv.slice(2) : ['A', 'B'];
const lms = ['fernsehturm', 'brandenburger_tor', 'siegessaeule'];
const server = http.createServer(async (req, res) => {
  try { const f = path.join(root, decodeURIComponent(req.url.split('?')[0])); const b = await readFile(f);
    res.setHeader('content-type', {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary'}[path.extname(f)] || 'application/octet-stream'); res.end(b);
  } catch { res.statusCode = 404; res.end(); }
}).listen(0);
await new Promise(r => server.once('listening', r));
const port = server.address().port;
const browser = await chromium.launch({executablePath: process.env.CHROME, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
await mkdir(path.join(root, 'shots'), {recursive: true});
for (const arm of arms) for (const lm of lms) for (const view of ['hero', 'street', 'close']) {
  const glb = `/outputs/${arm}/${lm}.glb`;
  try { await readFile(path.join(root, glb)); } catch { console.log('skip', arm, lm, '(no glb)'); continue; }
  const page = await browser.newPage({viewport: {width: 1280, height: 720}});
  page.on('pageerror', e => console.error(arm, lm, view, e.message));
  await page.goto(`http://localhost:${port}/fixture/index.html?glb=${glb}&landmark=${lm}&view=${view}`);
  await page.waitForFunction('window.done === true', null, {timeout: 60000});
  await page.locator('canvas').screenshot({path: path.join(root, 'shots', `${lm}-${arm}-${view}.png`)}); await page.close(); console.log('shot', arm, lm, view);
}
await browser.close(); server.close();
