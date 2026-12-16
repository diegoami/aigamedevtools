// node fixture/lineup.mjs [yaw_degrees...]   -> shots/lineup-yaw<deg>.png   (needs CHROME)
import {chromium} from 'playwright-core';
import http from 'node:http';
import {readFile} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const server = http.createServer(async (req, res) => { try { const b = await readFile(path.join(root, decodeURIComponent(req.url.split('?')[0])));
  res.setHeader('content-type', {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png'}[path.extname(req.url.split('?')[0])] || 'application/octet-stream'); res.end(b); } catch { res.statusCode = 404; res.end(); } }).listen(0);
await new Promise(r => server.once('listening', r)); const port = server.address().port;
const browser = await chromium.launch({executablePath: process.env.CHROME, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
for (const deg of (process.argv.slice(2).length ? process.argv.slice(2) : ['0'])) {
  const page = await browser.newPage({viewport: {width: 1920, height: 540}}); page.on('pageerror', e => console.error(e.message));
  await page.goto(`http://localhost:${port}/fixture/lineup.html?yaw=${Number(deg) * Math.PI / 180}`); await page.waitForFunction('window.done === true', null, {timeout: 60000});
  await page.locator('canvas').screenshot({path: path.join(root, 'shots', `lineup-yaw${deg}.png`)}); await page.close(); console.log('shot yaw', deg);
}
await browser.close(); server.close();
