// Renders every arm's facade.png on identical geometry. Usage: node fixture/capture.mjs [arm ...]
import {chromium} from 'playwright-core';
import http from 'node:http';
import {readFile, mkdir} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const arms = process.argv.slice(2).length ? process.argv.slice(2) : ['R', 'A', 'B', 'C'];
const server = http.createServer(async (req, res) => {
  try { const f = path.join(root, decodeURIComponent(req.url.split('?')[0]));
    const b = await readFile(f); res.setHeader('content-type', {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.png': 'image/png'}[path.extname(f)] || 'application/octet-stream'); res.end(b);
  } catch { res.statusCode = 404; res.end(); }
}).listen(0);
await new Promise(r => server.once('listening', r));
const port = server.address().port;
const browser = await chromium.launch({executablePath: process.env.CHROME, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
// view: [size, repeat override, aa]
const views = {
  inspect: ['1920,960'],
  approach: ['1280,720'],
  across: ['1280,720'],
  'approach-retro': ['960,540', null, 0],
};
await mkdir(path.join(root, 'shots'), {recursive: true});
for (const arm of arms) {
  const [tex, repeat] = arm === 'R' ? ['outputs/R/ref-tile.png', '12,7.5'] : [`outputs/${arm}/facade.png`, '3,1'];
  for (const [name, [size, , aa]] of Object.entries(views)) {
    const view = name.split('-')[0];
    const page = await browser.newPage({viewport: {width: +size.split(',')[0], height: +size.split(',')[1]}});
    page.on('pageerror', e => console.error(arm, name, e.message));
    await page.goto(`http://localhost:${port}/fixture/index.html?tex=/${tex}&view=${view}&size=${size}&repeat=${repeat}${aa === 0 ? '&aa=0' : ''}`);
    await page.waitForFunction('window.done === true', null, {timeout: 60000});
    await page.locator('canvas').screenshot({path: path.join(root, 'shots', `${arm}-${name}.png`)});
    await page.close();
    console.log('shot', arm, name);
  }
}
await browser.close(); server.close();
