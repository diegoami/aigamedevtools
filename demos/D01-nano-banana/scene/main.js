/* D01 — Nano Banana field station (scene shell)
 *
 * Three modes, per the approved proposal (issue #1):
 *   parallax — bg/mid/fg transparent layers, mouse-move parallax
 *   depth    — depth-displaced plane, gentle fly-through
 *   relight  — normal-map relighting, light follows the mouse
 *
 * All assets are loaded with relative paths from ../outputs/ so the page
 * works offline over file:// (no fetch/XHR, textures only).
 *
 * NOTE (depth mode): NB3 depth uses Google's nonlinear encoding — decode it
 * before trusting displacement. Until decodeDepth() implements that, depth
 * mode treats the map as plain grayscale and says so in the status line.
 */
'use strict';

const OUT = '../outputs/';
const ASSETS = {
  layers: [OUT + 'env-layers/bg.png', OUT + 'env-layers/mid.png', OUT + 'env-layers/fg.png'],
  depth: OUT + 'env-depth.png',
  normals: OUT + 'env-normals.png',
};

const statusEl = document.getElementById('status');
const stageEl = document.getElementById('stage');
const buttons = [...document.querySelectorAll('#modes button')];
let renderer, scene, camera, active = null, raf = 0;

function setStatus(html) { statusEl.innerHTML = html; }

function loadTexture(url) {
  return new Promise((resolve) => {
    new THREE.TextureLoader().load(url,
      (t) => { t.colorSpace = THREE.SRGBColorSpace; resolve(t); },
      undefined, () => resolve(null));
  });
}

/* ---------- mode: layer parallax ---------- */
function buildParallax(textures) {
  const group = new THREE.Group();
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 10);
  cam.position.z = 1;
  // z order = layer order; bg sits deepest
  textures.forEach((tex, i) => {
    const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true });
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat);
    mesh.position.z = -0.1 * (textures.length - i);
    group.add(mesh);
  });
  return {
    group, cam,
    onMouse(x, y) {
      // camera sways opposite to pointer; deeper layers lag more
      group.position.x = x * 0.06;
      group.position.y = y * 0.04;
      group.children.forEach((m, i) => {
        const depth = (i + 1) / group.children.length; // 0=fg .. 1=bg
        m.position.x = -x * 0.10 * depth;
        m.position.y = -y * 0.06 * depth;
      });
    },
  };
}

/* ---------- mode: depth fly-through ---------- */
function buildDepth(tex) {
  const seg = 160;
  const geo = new THREE.PlaneGeometry(2.4, 1.5, seg, Math.round(seg * 0.625));
  // TODO(review): decode Google's nonlinear depth encoding here; until then
  // this shader assumes grayscale = height, which is WRONG for NB3 output.
  const mat = new THREE.ShaderMaterial({
    uniforms: {
      map: { value: tex }, depth: { value: tex }, disp: { value: 0.12 },
    },
    vertexShader: `
      uniform sampler2D depth; uniform float disp;
      varying vec2 vUv;
      void main() {
        vUv = uv;
        vec3 p = position;
        p.z += (texture2D(depth, uv).r - 0.5) * disp;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
      }`,
    fragmentShader: `
      uniform sampler2D map; varying vec2 vUv;
      void main() { gl_FragColor = texture2D(map, vUv); }`,
  });
  const mesh = new THREE.Mesh(geo, mat);
  const cam = new THREE.PerspectiveCamera(55, 1, 0.01, 20);
  cam.position.z = 1.6;
  return {
    group: mesh, cam,
    onMouse(x, y) {
      // slow push/pull with vertical pointer, gentle pan with horizontal
      cam.position.z = 1.6 - y * 0.35;
      cam.position.x = x * 0.12;
      cam.lookAt(0, 0, 0);
    },
    note: 'depth decode pending — displacement is grayscale-approximate',
  };
}

/* ---------- mode: normal relight ---------- */
function buildRelight(base, normals) {
  const mat = new THREE.MeshPhongMaterial({
    map: base, normalMap: normals, normalScale: new THREE.Vector2(1.2, 1.2),
    shininess: 8,
  });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.5), mat);
  const light = new THREE.PointLight(0xffd9a0, 1.6, 6);
  light.position.set(-0.8, 0.6, 1.2); // ENV-1 master: key light from the left
  const cam = new THREE.PerspectiveCamera(55, 1, 0.01, 20);
  cam.position.z = 1.5;
  const group = new THREE.Group();
  return {
    group, cam, light,
    get mesh() { return mesh; },
    mount(g) { g.add(mesh, light); },
    onMouse(x, y) { light.position.set(x * 1.4, y * 0.9, 1.1); },
  };
}

/* ---------- app wiring ---------- */
function setMode(mode, ctx) {
  if (active) { ctx.scene.remove(active.built.group); }
  if (raf) cancelAnimationFrame(raf);
  active = { name: mode, built: ctx.modes[mode] };
  const b = active.built;
  if (b.mount) b.mount(ctx.scene); else ctx.scene.add(b.group);
  if (b.note) setStatus('mode notes: ' + b.note);
  buttons.forEach((el) => el.classList.toggle('active', el.dataset.mode === mode));
  animate(ctx);
}

function animate(ctx) {
  const tick = () => {
    const b = active.built;
    b.cam.aspect = innerWidth / innerHeight;
    b.cam.updateProjectionMatrix();
    renderer.render(ctx.scene, b.cam);
    raf = requestAnimationFrame(tick);
  };
  tick();
}

async function boot() {
  renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(innerWidth, innerHeight);
  renderer.setPixelRatio(devicePixelRatio);
  stageEl.appendChild(renderer.domElement);
  addEventListener('resize', () => renderer.setSize(innerWidth, innerHeight));

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x101418);

  const [bg, mid, fg, depth, normals] = await Promise.all([
    loadTexture(ASSETS.layers[0]), loadTexture(ASSETS.layers[1]),
    loadTexture(ASSETS.layers[2]), loadTexture(ASSETS.depth),
    loadTexture(ASSETS.normals),
  ]);

  const modes = {};
  const have = (n) => n != null;
  const lines = [];
  if (bg && mid && fg) modes.parallax = buildParallax([bg, mid, fg]);
  else lines.push('<span class="bad">layers missing</span> — run: ./generate.sh env-layers');
  if (depth) modes.depth = buildDepth(depth);
  else lines.push('<span class="bad">depth missing</span> — run: ./generate.sh env-depth');
  if (bg && normals) modes.relight = buildRelight(bg, normals);
  else lines.push('<span class="bad">normals missing</span> — run: ./generate.sh env-normals');

  const enabled = Object.keys(modes);
  buttons.forEach((el) => { el.disabled = !enabled.includes(el.dataset.mode); });
  setStatus(
    (lines.length ? lines.join('\n') + '\n' : '') +
    '<span class="ok">assets ok:</span> ' + (enabled.join(', ') || 'none') +
    '\nmove the pointer to interact'
  );

  const ctx = { scene, modes };
  if (enabled.length) setMode(enabled[0], ctx);
  addEventListener('pointermove', (e) => {
    if (!active) return;
    const x = (e.clientX / innerWidth) * 2 - 1;
    const y = -((e.clientY / innerHeight) * 2 - 1);
    if (active.built.onMouse) active.built.onMouse(x, y);
  });
  buttons.forEach((el) =>
    el.addEventListener('click', () => setMode(el.dataset.mode, ctx)));
}

boot();
