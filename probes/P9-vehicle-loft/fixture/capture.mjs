// node fixture/capture.mjs lineup A B | street A B     (needs CHROME)
import {chromium} from 'playwright-core';
import http from 'node:http';
import {readFile, mkdir} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [what, ...arms] = process.argv.slice(2);
const V = JSON.parse(await readFile(path.join(root, 'vehicles.json'), 'utf8')); let flip = {};
try { flip = JSON.parse(await readFile(path.join(root, 'outputs/street.json'), 'utf8')).flipB; } catch {}
const server = http.createServer(async (req, res) => {
  try { const f = path.join(root, decodeURIComponent(req.url.split('?')[0])); const b = await readFile(f);
    res.setHeader('content-type', {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png'}[path.extname(f)] || 'application/octet-stream'); res.end(b);
  } catch { res.statusCode = 404; res.end(); }
}).listen(0);
await new Promise(r => server.once('listening', r));
const port = server.address().port;
const browser = await chromium.launch({executablePath: process.env.CHROME, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
await mkdir(path.join(root, 'shots'), {recursive: true});
async function shot(url, file, size = [1280, 720]) {
  const page = await browser.newPage({viewport: {width: size[0], height: size[1]}}); page.on('pageerror', e => console.error(file, e.message));
  await page.goto(`http://localhost:${port}/fixture/index.html?${url}&size=${size.join(',')}`); await page.waitForFunction('window.done === true', null, {timeout: 60000});
  await page.locator('canvas').screenshot({path: path.join(root, 'shots', file)}); await page.close(); console.log('shot', file);
}
for (const arm of arms) {
  if (what === 'lineup') for (const [id, v] of Object.entries(V)) {
    try { await readFile(path.join(root, `outputs/${arm}/${id}.glb`)); } catch { console.log('skip', arm, id); continue; }
    for (const view of ['hero', 'side']) await shot(`mode=lineup&glb=/outputs/${arm}/${id}.glb&len=${v.length_m}&view=${view}${arm === 'B' && flip[id] ? '&flip=1' : ''}`, `${id}-${arm}-${view}.png`, [960, 540]);
  } else for (const view of ['drive', 'across']) await shot(`mode=street&set=${arm}&view=${view}`, `street-${arm}-${view}.png`);
}
await browser.close(); server.close();
