// 3D-монитор wald-ai.ru. На главной ведёт через все секции, на страницах услуг стоит в шапке.
import * as T from '../vendor/three.min.js';
import { RoundedBoxGeometry } from '../vendor/RoundedBoxGeometry.js';
const A = new URL('../', import.meta.url).href;

/* Облик: материал корпуса, свет и живой фон */
const GL = `precision highp float;varying vec2 v;uniform vec2 r;uniform float t,s,q;uniform vec2 m;
float n1(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}
float side(){return r.x>r.y?smoothstep(.30,.66,v.x):smoothstep(.34,.62,v.y);}`;
const LOOKS = {
  glass: { font: 'Comm', body: '#f2f0eb', back: '#e6e3dd', grip: '#23232b', knob: '#ff5b3e', knob2: '#f7f5f1', metal: '#d5d6da', shadow: '60,40,50', lcd: '#ffd9c7', bars: ['#23232b', '#ff5b3e', '#ff9d6e', '#ffd18c', '#f7f5f1', '#9cd0ff', '#4e8dff'], tint: [[1, .93, .88], [.86, .94, 1]], rough: .26, coat: 1,
    bg: GL + `vec3 fld(vec2 p){float a=r.x/r.y;vec3 c=vec3(.955,.947,.94);vec2 z=vec2(p.x/a,p.y);bool w=a>1.;
      vec2 o=w?vec2(0.):vec2(-.28,.16);float k=w?1.:1.35;
      #define B(col,cx,cy,rad,am) c=mix(c,col,am*exp(-pow(length((z-vec2(cx,cy)-o)*vec2(w?a*.62:.9,1.))/(rad*k),2.)));
      B(vec3(1.,.80,.50),.96+.03*sin(t*.23),.86+.05*sin(t*.3),.52,.95)
      B(vec3(.45,.72,1.),.60+.06*sin(t*.21+2.),.10+.10*sin(s*3.+t*.17),.46,.85)
      B(vec3(1.,.36,.25),.80+.05*sin(t*.19+s*4.),.46+.10*cos(t*.24+s*3.),.40,.95)
      B(vec3(1.,.62,.74),.98,.12+.08*sin(t*.27),.40,.8)
      return c;}
      void main(){float a=r.x/r.y,N=r.x/54.,x=v.x*N,f=fract(x)-.5,i=floor(x),S=side();
      vec2 p=vec2(v.x*a,v.y);vec2 z=vec2((i+.5-f*3.2)/N*a,v.y+f*f*.10);vec3 c=mix(fld(p),fld(z),S);
      float e=abs(f)*2.;c=mix(c,vec3(.955,.947,.94),q);c*=1.-S*(1.-q*.6)*.17*pow(e,5.);c+=S*(.20*exp(-pow((f+.30)/.05,2.))+.07*exp(-pow((f-.26)/.12,2.)));
      c+=(n1(gl_FragCoord.xy)-.5)*.012;gl_FragColor=vec4(c,1.);}` },
};
const TH = LOOKS.glass;

const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt));
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;

/* ---------- Содержимое, которое не зависит от 3D ---------- */
const PACK = [['1 сцена', 'от 500 ₽', 'Одна сцена до 10 секунд — от 500 ₽.'], ['5 сцен', 'от 2 200 ₽', 'Пять сцен до 10 секунд — от 2 200 ₽, это 440 ₽ за сцену.'], ['10 сцен', 'от 4 000 ₽', 'Десять сцен до 10 секунд — от 4 000 ₽, это 400 ₽ за сцену.']];
let pack = 1, channel = 0, step = -1, paused = false;
const cases = $$('.c'), steps = $$('.st li'), HOME = !!$('#sloi'), heroSlot = $('[data-slot=hero]'), HERO = heroSlot.dataset.clips.split(',');
function setCase(i) {
  if (i === channel) return;
  channel = i;
  cases.forEach((c, j) => { c.classList.toggle('on', j === i); $('.hd', c).setAttribute('aria-expanded', j === i); });
}
cases.forEach((c, i) => $('.hd', c).addEventListener('click', () => {
  const s = $('#raboty'), len = s.offsetHeight - innerHeight;
  scrollTo({ top: s.offsetTop + len * (i + .5) / cases.length });
}));
/* ролики внутри работы: клип на мониторе и полная версия со звуком */
const clipBtns = cases.map(c => $$('[data-clip]', c)), picks = cases.map(() => 0), held = cases.map(() => false);
const markClips = () => clipBtns.forEach((g, i) => g.forEach((b, j) => b.setAttribute('aria-pressed', j === picks[i])));
clipBtns.forEach((g, i) => g.forEach((b, j) => b.addEventListener('click', () => { picks[i] = j; held[i] = true; markClips(); }))); markClips();
$$('.full').forEach((b, i) => b.addEventListener('click', () => { const c = clipBtns[i][picks[i]]; openVideo(c.dataset.clip, $('h3', cases[i]).textContent + (clipBtns[i].length > 1 ? ': ' + c.textContent.toLowerCase() : '')); }));
function readPack() { if (!$('#sum')) return; pack = +$('input[name=pk]:checked').value; $('#sum').textContent = PACK[pack][2]; }
$$('input[name=pk]').forEach(r => r.addEventListener('change', readPack));
readPack();
$('#pause')?.addEventListener('click', e => {
  paused = !paused; const b = e.currentTarget; b.classList.toggle('off', paused); b.setAttribute('aria-label', paused ? 'Включить анимацию' : 'Остановить анимацию'); b.title = b.getAttribute('aria-label');
});

/* ---------- Рендер ---------- */
let renderer;
try { renderer = new T.WebGLRenderer({ canvas: $('#stage'), antialias: true, alpha: true, powerPreference: 'high-performance' }); } catch { document.body.classList.add('no3d'); }
if (renderer) start();

async function start() {
  await Promise.all(['400', '500', '600'].map(w => document.fonts.load(w + ' 40px ' + TH.font, 'Сцена 1 ₽'))).catch(() => { });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = T.NeutralToneMapping; renderer.toneMappingExposure = 1.02;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.VSMShadowMap;
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(26, 1, .1, 60), DIST = 15;
  cam.position.z = DIST;

  /* Свет: фотостудия с софтбоксами, её отражения и дают «дорогой» пластик */
  const studio = new T.Scene();
  studio.add(new T.Mesh(new T.BoxGeometry(20, 14, 20), new T.MeshBasicMaterial({ color: new T.Color(.62, .59, .54), side: T.BackSide })));
  const soft = (w, h, x, y, z, k, tint = [1, 1, 1]) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(tint[0] * k, tint[1] * k, tint[2] * k), side: T.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); studio.add(m); };
  soft(7, 5, -6, 5, 5, 5, TH.tint[0]); soft(2, 9, 8, 1, 3, 5.5, TH.tint[1]); soft(8, 2, 0, 6.5, -4, 4); soft(1, 8, -9, 0, -3, 5);
  soft(12, 6, 0, -6.8, 0, .25);
  const pm = new T.PMREMGenerator(renderer); scene.environment = pm.fromScene(studio, .03).texture; scene.environmentIntensity = TH.steel ? 1.15 : .8;
  const key = new T.DirectionalLight(0xfff3e2, 1.7); key.position.set(-5, 8, 9); key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 5; key.shadow.blurSamples = 16; key.shadow.bias = -.0004; key.shadow.normalBias = .02;
  Object.assign(key.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 30 }); scene.add(key);

  /* Материалы */
  const cv = (w, h, draw, srgb = true) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };
  const grain = cv(256, 256, (g, w, h) => { const d = g.createImageData(w, h); for (let i = 0; i < d.data.length; i += 4) { const v = 118 + Math.random() * 20; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); }, false);
  grain.wrapS = grain.wrapT = T.RepeatWrapping; grain.repeat.set(2, 2);
  const pl = (color, rough = .5, o = {}) => new T.MeshPhysicalMaterial({ color, roughness: rough, bumpMap: grain, bumpScale: .06, clearcoat: TH.coat, clearcoatRoughness: .1, ...o });
  const M = {
    body: pl(TH.body, TH.rough, TH.steel ? { metalness: 1 } : {}), back: pl(TH.back, TH.rough + .06, TH.steel ? { metalness: 1 } : {}), dark: pl('#26261f', .55, { clearcoat: .1 }), rubber: pl('#2c2b25', .85, { clearcoat: 0 }),
    sage: pl(TH.grip, .4), hot: pl(TH.knob, .3), cream: pl(TH.knob2, .3), metal: new T.MeshPhysicalMaterial({ color: TH.metal, metalness: 1, roughness: .26 }),
    red: new T.MeshPhysicalMaterial({ color: '#c41a12', roughness: .2, clearcoat: 1, emissive: '#e01208', emissiveIntensity: .4 }),
  };
  const add = (p, geo, mat, x = 0, y = 0, z = 0, sh = true) => { const m = new T.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = sh; m.receiveShadow = sh; p.add(m); return m; };
  const rb = (w, h, d, r = .05, s = 4) => new RoundedBoxGeometry(w, h, d, s, r);
  const rr = (s, x, y, w, h, r) => { s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); return s; };
  const ring = (W, H, R, w, h, r, ox, d, bev) => { const s = rr(new T.Shape(), -W / 2, -H / 2, W, H, R); s.holes.push(rr(new T.Path(), ox - w / 2, -h / 2, w, h, r)); return new T.ExtrudeGeometry(s, { depth: d, bevelEnabled: bev > 0, bevelSize: bev, bevelThickness: bev, bevelSegments: 6, curveSegments: 16 }); };
  const decal = (p, w, h, x, y, z, draw, rx = 0) => { const k = 260; const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshStandardMaterial({ map: cv(w * k, h * k, (g) => { g.scale(k, k); draw(g, w, h); }), transparent: true, roughness: .6, polygonOffset: true, polygonOffsetFactor: -2 })); m.position.set(x, y, z); m.rotation.x = rx; m.receiveShadow = true; p.add(m); return m; };
  const txt = (g, s, x, y, size, o = {}) => { g.font = `${o.w || 500} ${size}px ${TH.font}`; g.fillStyle = o.c || '#4b483c'; g.textAlign = o.a || 'center'; g.textBaseline = 'middle'; if ('letterSpacing' in g) g.letterSpacing = (o.ls || 0) + 'px'; g.fillText(s, x, y); };

  /* ---------- Монитор ---------- */
  const mon = new T.Group(), rig = new T.Group(); rig.add(mon); scene.add(rig);
  const SX = -.27, SW = 2.12, SH = SW * 16 / 9, Z = .4;
  const front = new T.Group(), back = new T.Group(); mon.add(back, front);
  add(front, ring(3.1, 4.5, .24, SW + .16, SH + .16, .12, SX, .3, .05), M.body, 0, 0, .05);
  add(front, ring(SW + .3, SH + .3, .1, SW, SH, .08, 0, .12, .02), M.dark, SX, 0, .12);
  const px = 1.21;
  // лампа «эфир»
  const lamp = add(front, new T.SphereGeometry(.1, 40, 20, 0, 7, 0, Math.PI / 2), M.red, px, 1.93, Z); lamp.rotation.x = Math.PI / 2; lamp.scale.y = .75;
  add(front, new T.TorusGeometry(.115, .022, 16, 48), M.metal, px, 1.93, Z + .005);
  // индикаторы уровня
  add(front, rb(.34, 1.16, .05, .025), M.dark, px, 1.03, Z);
  const seg = new T.InstancedMesh(rb(.095, .045, .02, .008, 2), new T.MeshBasicMaterial({ toneMapped: false }), 36), m4 = new T.Matrix4(), col = new T.Color();
  for (let c = 0; c < 2; c++) for (let i = 0; i < 18; i++) { m4.makeTranslation(px - .07 + c * .14, .52 + i * .0605, Z + .03); seg.setMatrixAt(c * 18 + i, m4); seg.setColorAt(c * 18 + i, col.set('#333')); }
  front.add(seg);
  // ручки с накаткой
  const knobGeo = r => { const s = new T.Shape(), n = 44; for (let i = 0; i <= n * 2; i++) { const a = i / n * Math.PI, q = r * (i % 2 ? 1 : .955); i ? s.lineTo(Math.cos(a) * q, Math.sin(a) * q) : s.moveTo(q, 0); } return new T.ExtrudeGeometry(s, { depth: .15, bevelEnabled: true, bevelSize: .012, bevelThickness: .02, bevelSegments: 3 }); };
  const knob = (p, r, x, y, z, mat) => { const g = new T.Group(); g.position.set(x, y, z); add(g, new T.CylinderGeometry(r * 1.2, r * 1.24, .03, 56), M.dark, 0, 0, .01).rotation.x = Math.PI / 2; add(g, knobGeo(r), mat, 0, 0, .03); add(g, new T.CylinderGeometry(r * .78, r * .78, .02, 56), M.metal, 0, 0, .205).rotation.x = Math.PI / 2; add(g, rb(.025, r * .62, .012, .005, 2), M.red, 0, r * .42, .216, false); p.add(g); return g; };
  const kCh = knob(front, .185, px, -.03, Z, M.hot), kVol = knob(front, .15, px, -.75, Z, M.cream);
  const btns = [0, 1, 2, 3].map(i => add(front, rb(.3, .105, .09, .035), M.cream, px, -1.21 - i * .16, Z + .02));
  const holes = new T.InstancedMesh(new T.CylinderGeometry(.021, .021, .02, 14), M.dark, 20);
  for (let i = 0; i < 20; i++) { m4.makeRotationX(Math.PI / 2).setPosition(px - .15 + (i % 5) * .075, -1.8 - Math.floor(i / 5) * .075, Z - .005); holes.setMatrixAt(i, m4); } front.add(holes);
  decal(front, .56, 4.3, px, 0, Z + .003, (g, w, h) => { const Y = y => h / 2 - y; txt(g, 'эфир', w / 2, Y(1.72), .078); txt(g, 'звук', w / 2, Y(.37), .078); txt(g, 'канал', w / 2, Y(-.36), .078); txt(g, 'громкость', w / 2, Y(-1.04), .072); g.fillStyle = '#4b483c'; ['1', '2', '3', '4', '5'].forEach((s, i) => { const a = (i - 2) * .56; txt(g, s, w / 2 + Math.sin(a) * .247, Y(-.03) - Math.cos(a) * .247, .062, { w: 600 }); }); });
  // винты, ручка, ножки, корпус
  [[-1.43, 2.13], [1.43, 2.13], [-1.43, -2.13], [1.43, -2.13]].forEach(([x, y]) => { add(front, new T.CylinderGeometry(.042, .042, .02, 28), M.metal, x, y, Z).rotation.x = Math.PI / 2; add(front, new T.BoxGeometry(.055, .009, .006), M.dark, x, y, Z + .011, false).rotation.z = x * y; });
  add(back, rb(2.98, 4.38, .16, .06), M.dark, 0, 0, -.03);
  add(back, rb(3.12, 4.52, .95, .2, 8), M.back, 0, 0, -.53);
  add(back, rb(2.36, 3.5, .8, .24, 8), M.back, 0, -.1, -1.2);
  const vent = new T.InstancedMesh(rb(.03, .05, .52, .012, 2), M.dark, 48); let vi = 0;
  for (const s of [-1, 1]) for (let i = 0; i < 24; i++) { m4.makeTranslation(s * 1.557, 1.2 - i * .1, -.55); vent.setMatrixAt(vi++, m4); } back.add(vent);
  for (const x of [-.95, .95]) { add(back, new T.CylinderGeometry(.085, .11, .3, 32), M.metal, x, 2.38, -.5); add(back, rb(.62, .15, 1.5, .05), M.rubber, x, -2.32, -.45); }
  const grip = add(back, new T.CapsuleGeometry(.125, 1.98, 12, 32), M.sage, 0, 2.58, -.5); grip.rotation.z = Math.PI / 2;

  /* Экран */
  const load = u => new Promise(r => new T.TextureLoader().load(u, t => { t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; r(t); }, 0, () => r(null)));
  const C7 = TH.bars;
  const fin = cv(540, 960, (g, w, h) => { C7.forEach((c, i) => { g.fillStyle = c; g.fillRect(i * w / 7, 0, w / 7 + 1, h); }); g.fillStyle = '#efe8d8'; g.fillRect(0, h * .39, w, h * .22); g.fillStyle = '#1f2219'; txt(g, 'Здесь будет', w / 2, h * .465, 62, { w: 600, c: '#1f2219', ls: -2 }); txt(g, 'ваш ролик', w / 2, h * .54, 62, { w: 600, c: '#1f2219', ls: -2 }); });
  const stillT = async (n, u) => { const t = await load(u); if (t) SRC[n].tex = t; };
  /* каждый клип: постер сразу, видео подгружается, когда до него дошла очередь */
  const SRC = { fin: { tex: fin } }; const CLIPS = ['e1', 's1', 'bmw', 'bot', 'e2', 'e3', 'e4', 'ply', 'jobs', 's2', 's3', 'vit'];
  CLIPS.forEach(n => SRC[n] = { tex: fin, clip: n });
  const first = HERO[0]; if (first !== 'fin') await stillT(first, `${A}video/${first}.webp`); (HOME ? CLIPS : HERO).forEach(n => n !== first && n !== 'fin' && stillT(n, `${A}video/${n}.webp`));
  function video(n) { const s = SRC[n]; if (!s.clip || s.v || calm) return s; const v = s.v = document.createElement('video'); Object.assign(v, { muted: true, playsInline: true, preload: 'auto', src: `${A}video/${n}-loop.mp4` }); v.addEventListener('ended', () => next(n)); v.addEventListener('playing', () => { if (!s.vt) { s.vt = new T.VideoTexture(v); s.vt.colorSpace = T.SRGBColorSpace; } }); return s; }
  const texOf = n => { const s = SRC[n]; return s.vt && s.v.readyState >= 2 ? [s.vt, 1] : [s.tex, 0]; };
  const su = { a: { value: SRC[first].tex }, b: { value: SRC[first].tex }, va: { value: 0 }, vb: { value: 0 }, k: { value: 1 }, t: { value: 0 }, on: { value: calm ? 1 : 0 }, bars: { value: C7.map(c => new T.Color(c)) }, eq: { value: 0 } };
  const screenMat = new T.ShaderMaterial({ uniforms: su, toneMapped: false, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 v;uniform sampler2D a,b;uniform float k,t,on,eq,va,vb;vec3 dec(vec3 c){return mix(pow(c*.9478672986+.0521327014,vec3(2.4)),c*.0773993808,vec3(lessThanEqual(c,vec3(.04045))));}uniform vec3 bars[7];
    float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}
    vec2 zoom(vec2 u){float z=1.+.035*(1.-vb)*(.5-.5*cos(t*.35));return (u-.5)/z+.5;}
    void main(){vec2 u=v;float g=sin(clamp(k,0.,1.)*3.14159);
      u.x+=g*.16*(h(vec2(floor(u.y*26.),floor(t*24.)))-.5);u.y=mix(u.y,fract(u.y+g*.12),step(.001,g));
      vec3 A=texture2D(a,zoom(u)).rgb,B=texture2D(b,zoom(u)).rgb;
      if(va>.5)A=dec(A);if(vb>.5)B=dec(B);vec3 c=mix(A,B,step(.5,k));
      float band=smoothstep(.25,.5,g)*step(h(vec2(floor(u.y*9.),floor(t*18.))),g*.75);c=mix(c,bars[int(clamp(u.x*7.,0.,6.))],band);
      vec2 e=v-.5;c*=1.-.32*pow(length(e)*1.25,3.);c*=.985+.015*sin(v.y*900.);
      float o=smoothstep(0.,.12,on-abs(v.y-.5));c=mix(vec3(.018,.018,.014),c,o);c+=vec3(.9,.95,.85)*smoothstep(.05,0.,abs(on-abs(v.y-.5)))*(1.-smoothstep(.45,.6,on))*step(.01,on);
      gl_FragColor=vec4(c,1.);
      #include <colorspace_fragment>
    }` });
  const bulge = (w, h, d) => { const g = new T.PlaneGeometry(w, h, 24, 36), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i) / w * 2, y = p.getY(i) / h * 2; p.setZ(i, d * (1 - x * x) * (1 - y * y)); } g.computeVertexNormals(); return g; };
  const pic = new T.Group(); mon.add(pic); pic.position.set(SX, 0, .13);
  const slab = add(pic, rb(SW, SH, .07, .03), M.dark, 0, 0, -.045);
  const screen = add(pic, bulge(SW - .01, SH - .01, .03), screenMat, 0, 0, 0, false);
  const glass = add(front, bulge(SW, SH, .06), new T.MeshPhysicalMaterial({ color: 0, roughness: .06, transparent: true, blending: T.AdditiveBlending, depthWrite: false, envMapIntensity: .55, specularIntensity: .8 }), SX, 0, .2, false);
  // безопасная зона и таймкод
  const over = decal(front, SW, SH, SX, 0, .275, (g, w, h) => { g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = .008; const x = .16, y = .22, l = .2;[[x, y, 1, 1], [w - x, y, -1, 1], [x, h - y, 1, -1], [w - x, h - y, -1, -1]].forEach(([a, b, c, d]) => { g.beginPath(); g.moveTo(a + l * c, b); g.lineTo(a, b); g.lineTo(a, b + l * d); g.stroke(); }); });
  over.material = new T.MeshBasicMaterial({ map: over.material.map, transparent: true, toneMapped: false }); over.receiveShadow = false;
  const tcC = document.createElement('canvas'); tcC.width = 320; tcC.height = 56; const tcG = tcC.getContext('2d'), tcT = new T.CanvasTexture(tcC); tcT.colorSpace = T.SRGBColorSpace;
  const tc = add(front, new T.PlaneGeometry(.8, .14), new T.MeshBasicMaterial({ map: tcT, transparent: true, toneMapped: false }), SX, -SH / 2 + .2, .28, false);
  const drawTc = s => { const f = n => String(n).padStart(2, '0'); tcG.clearRect(0, 0, 320, 56); tcG.fillStyle = 'rgba(20,20,16,.6)'; tcG.beginPath(); tcG.roundRect(0, 0, 320, 56, 12); tcG.fill(); tcG.font = '500 34px ' + TH.font; tcG.fillStyle = '#fff'; tcG.textBaseline = 'middle'; tcG.textAlign = 'center';[...`00:${f(Math.floor(s) % 30)}:${f(Math.floor(s * 25) % 25)}`].forEach((c, i) => tcG.fillText(c, 62 + i * 28, 30)); tcT.needsUpdate = true; }; drawTc(17.3);

  /* ---------- Слои ролика ---------- */
  const lw = SW - .1, lh = SH - .1;
  const plate = (color, op, draw) => { const g = new T.Group(); const mat = new T.MeshPhysicalMaterial({ color, roughness: .32, clearcoat: .6, clearcoatRoughness: .25, transparent: op < 1, opacity: op }); add(g, rb(lw, lh, .05, .024), mat); const d = decal(g, lw - .02, lh - .02, 0, 0, .027, draw); d.material.roughness = .45; mon.add(g); g.visible = false; return g; };
  const wrapT = (g, s, x, y, W, size, lh2) => { g.font = `400 ${size}px ${TH.font}`; g.fillStyle = '#1f2219'; g.textAlign = 'left'; let l = ''; for (const w of s.split(' ')) { if (g.measureText(l + w).width > W) { g.fillText(l, x, y); y += lh2; l = ''; } l += w + ' '; } g.fillText(l, x, y); return y; };
  const L1 = plate('#f6f1e4', 1, (g, w) => { let y = .3; txt(g, 'Сценарий', .16, y, .2, { a: 'left', w: 600, c: '#1f2219' }); y += .32;[['Сцена 1', 'Ведущий в кадре. Титр: «Что с машиной?»'], ['Сцена 2', 'Механик фоткает приборку и деталь'], ['Сцена 3', 'ИИ называет датчик по фото и описанию']].forEach(([a, b]) => { g.fillStyle = 'rgba(31,34,25,.25)'; g.fillRect(.16, y - .14, w - .32, .008); txt(g, a, .16, y, .105, { a: 'left', w: 600, c: '#c8261f' }); y = wrapT(g, b, .16, y + .2, w - .34, .13, .18) + .38; }); });
  const L3 = plate(TH.bars[4] === '#ffffff' ? '#aeb6c2' : TH.bars[5], .96, (g, w) => { txt(g, 'Монтаж', .16, .3, .2, { a: 'left', w: 600, c: '#1f2219' }); const rows = [[.5, .3, .2], [.25, .45, .3], [.62, .38], [.35, .35, .3], [.2, .5, .3], [.44, .56]], C = ['#16161b', '#f7f3ec', TH.bars[1], TH.bars[4]]; rows.forEach((r, i) => { let x = .16; const W = w - .32; r.forEach((q, j) => { g.fillStyle = C[(i + j * 3) % 4]; g.beginPath(); g.roundRect(x, .62 + i * .46, W * q - .04, .36, .05); g.fill(); x += W * q; }); }); g.fillStyle = '#d8281f'; g.fillRect(w * .57, .52, .022, 2.86); g.beginPath(); g.arc(w * .57 + .011, .52, .06, 0, 7); g.fill(); });
  const L4 = plate('#2a2a30', .95, (g, w, h) => { txt(g, 'Звук', .16, .3, .2, { a: 'left', w: 600, c: '#efe8d8' }); for (let i = 0; i < 27; i++) { const a = .1 + 1.25 * Math.abs(Math.sin(i * .83) * Math.cos(i * .29 + .5)); g.fillStyle = i < 16 ? TH.bars[3] : '#77777f'; g.beginPath(); g.roundRect(.17 + i * .064, 1.6 - a / 2, .036, a, .018); g.fill(); } g.fillStyle = '#efe8d8'; g.beginPath(); g.roundRect(.3, h - .86, w - .6, .36, .07); g.fill(); txt(g, 'Механик фоткает', w / 2, h - .675, .165, { w: 600, c: '#1f2219' }); });
  // порядок от зрителя: сценарий, картинка, монтаж, звук
  const LAY = [{ o: L1, z: 3.0 }, { o: pic, z: 1.15 }, { o: L3, z: -.7 }, { o: L4, z: -2.5 }].map(l => ({ ...l, z0: l.o === pic ? .13 : -.1, up: 0 }));

  /* ---------- Пульт ---------- */
  const con = new T.Group(), crig = new T.Group(); crig.add(con); scene.add(crig);
  add(con, rb(5, .42, 3.3, .14, 8), M.body, 0, 0, 0); add(con, rb(4.86, .3, 3.16, .1), M.dark, 0, -.14, 0);
  const T0 = .21;
  add(con, rb(2.95, .1, .98, .05), M.dark, -.75, T0, -.95);
  const lcdC = document.createElement('canvas'); lcdC.width = 1080; lcdC.height = 320; const lcdT = new T.CanvasTexture(lcdC); lcdT.colorSpace = T.SRGBColorSpace; lcdT.anisotropy = 8;
  const lcd = add(con, new T.PlaneGeometry(2.77, .82), new T.MeshBasicMaterial({ map: lcdT, toneMapped: false }), -.75, T0 + .052, -.95, false); lcd.rotation.x = -Math.PI / 2;
  const drawLcd = () => { const g = lcdC.getContext('2d'); g.fillStyle = TH.lcd; g.fillRect(0, 0, 1080, 320); g.fillStyle = 'rgba(31,34,25,.05)'; for (let y = 0; y < 320; y += 6) g.fillRect(0, y, 1080, 2); txt(g, PACK[pack][0], 60, 84, 66, { a: 'left', c: '#2b3327' }); txt(g, PACK[pack][1], 56, 212, 168, { a: 'left', w: 600, c: '#1f2219', ls: -5 }); lcdT.needsUpdate = true; };
  const kn2 = [1.25, 1.97].map((x, i) => { const g = new T.Group(); g.rotation.x = -Math.PI / 2; con.add(g); g.position.set(x, T0, -.95); const k = knob(g, .24, 0, 0, 0, i ? M.cream : M.hot); return k; });
  add(con, rb(3.9, .03, .16, .015), M.dark, -.2, T0 + .003, .55);
  const cap = new T.Group(); con.add(cap); add(cap, rb(.42, .3, .74, .07), M.cream, 0, .16, 0); add(cap, rb(.03, .012, .7, .005, 2), M.red, 0, .315, 0, false);
  const FX = [-1.75, -.2, 1.35]; cap.position.set(FX[1], T0, .55);
  decal(con, 4.8, 1.7, 0, T0 + .004, .62, (g, w) => { for (let i = 0; i <= 20; i++) { const x = w / 2 + lerp(FX[0], FX[2], i / 20), big = i % 10 === 0; g.fillStyle = '#4b483c'; g.fillRect(x - .008, big ? 1.2 : 1.24, .016, big ? .14 : .07); }['1', '5', '10'].forEach((s, i) => txt(g, s, w / 2 + FX[i], 1.5, .2, { w: 600 })); txt(g, 'сцен', w - .36, 1.5, .13); }, -Math.PI / 2);
  const leds = FX.map(x => add(con, new T.SphereGeometry(.045, 24, 12), new T.MeshPhysicalMaterial({ color: '#8a2a22', roughness: .2, clearcoat: 1, emissive: '#ff2a18', emissiveIntensity: 0 }), x, T0 + .02, -.02, false));
  [[-2.25, -1.42], [2.25, -1.42], [-2.25, 1.42], [2.25, 1.42]].forEach(([x, z]) => add(con, new T.CylinderGeometry(.05, .05, .02, 28), M.metal, x, T0 + .005, z));
  drawLcd();

  /* Пол: мягкая тень */
  const blob = cv(256, 256, (g) => { const r = g.createRadialGradient(128, 128, 8, 128, 128, 128); r.addColorStop(0, 'rgba(' + TH.shadow + ',.62)'); r.addColorStop(.45, 'rgba(' + TH.shadow + ',.24)'); r.addColorStop(1, 'rgba(' + TH.shadow + ',0)'); g.fillStyle = r; g.fillRect(0, 0, 256, 256); });
  const ao = (p, w, d, y, z) => { const m = new T.Mesh(new T.PlaneGeometry(w, d), new T.MeshBasicMaterial({ map: blob, transparent: true, depthWrite: false, toneMapped: false })); m.rotation.x = -Math.PI / 2; m.position.set(0, y, z); m.renderOrder = -1; p.add(m); return m; };
  const aoM = ao(mon, 5.6, 4.4, -2.41, -.3), aoC = ao(con, 7, 5, -.3, .15); aoC.material.opacity = .6;

  /* ---------- Позы ---------- */
  const POSE = { hero: { ry: +(heroSlot.dataset.ry || -.46), rx: +(heroSlot.dataset.rx || .1), fit: [4.2, 5.7], e: 0 }, layers: { ry: -.88, rx: .15, fit: [9.6, 5.5], e: 1 }, works: { ry: -.2, rx: .03, fit: [3.6, 5.5], e: 0 }, final: { ry: -.52, rx: -.02, fit: [4.2, 5.7], e: 0 } };
  const slots = Object.fromEntries($$('[data-slot]').map(s => [s.dataset.slot, s]));
  const secs = { layers: $('#sloi'), works: $('#raboty'), prices: $('#uslugi'), final: $('.final') };
  let W = 1, H = 1, upp = 1, wasSeen = true;
  const size = () => { W = document.documentElement.clientWidth; H = $('#stage').clientHeight || innerHeight; renderer.setSize(W, H, false); cam.aspect = W / H; cam.updateProjectionMatrix(); upp = 2 * DIST * Math.tan(cam.fov * Math.PI / 360) / H; };
  addEventListener('resize', size); size();
  const at = (n, fit) => { const r = (slots[n] || slots.hero).getBoundingClientRect(); return { x: (r.left + r.width / 2 - W / 2) * upp, y: (H / 2 - r.top - r.height / 2) * upp, s: Math.min(r.width * upp / fit[0], r.height * upp / fit[1]) }; };
  const mouse = { x: 0, y: 0 }; if (matchMedia('(hover:hover)').matches) addEventListener('pointermove', e => { mouse.x = e.clientX / innerWidth * 2 - 1; mouse.y = e.clientY / innerHeight * 2 - 1; });
  const cur = { ry: calm ? POSE.hero.ry : -2.5, rx: .1, e: calm ? 0 : 1.15, mx: 0, my: 0, ch: 0, cap: FX[1], crx: .95, first: true };
  let intro = calm ? 1 : 0, sw = 1, shown = first, prev = first, mode = 'hero', heroAt = 0, clock = 0, last = performance.now(), tcAt = 0, lastPack = pack, glitch = 1;
  /* Живой фон: отдельный проход под сценой */
  const S0 = +(heroSlot.dataset.s || 0), bu = { r: { value: new T.Vector2(1, 1) }, t: { value: 0 }, s: { value: S0 }, q: { value: 0 }, m: { value: new T.Vector2() } };
  const bScene = new T.Scene(), bCam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  bScene.add(new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ uniforms: bu, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: TH.bg, depthTest: false, depthWrite: false, toneMapped: false })));
  renderer.autoClear = false; document.documentElement.classList.add('live');

  function next(n) { // клип доиграл: следующий по кругу или повтор выбранного вручную
    if (n !== shown) return;
    if (mode === 'hero' && HERO.length > 1) heroAt = (heroAt + 1) % HERO.length;
    else if (mode === 'works' && !held[channel] && clipBtns[channel].length > 1) { picks[channel] = (picks[channel] + 1) % clipBtns[channel].length; markClips(); }
    else { const v = SRC[n].v; v.currentTime = 0; v.play().catch(() => { }); }
  }
  function show(n, live) {
    if (n !== shown) { prev = shown; shown = n; su.k.value = calm ? 1 : 0; const v = video(n).v; if (v) v.currentTime = 0; }
    const v = video(n).v, go = live && !document.querySelector('dialog[open]'); if (v && go && v.paused && !v.ended) v.play().catch(() => { }); if (v && !go && !v.paused) v.pause();
    if (prev !== n && su.k.value >= 1 && SRC[prev].v) SRC[prev].v.pause();
    [su.a.value, su.va.value] = texOf(prev); [su.b.value, su.vb.value] = texOf(shown);
  }
  function frame(now) {
    requestAnimationFrame(frame);
    const dt = Math.min(.05, (now - last) / 1000); last = now; if (document.hidden) return;
    const live = !calm && !paused; if (live) clock += dt;
    /* прокрутка */
    const top = k => secs[k] ? secs[k].getBoundingClientRect() : { top: 1e7, height: 1e7 + H }, tL = top('layers'), tW = top('works'), tP = top('prices'), tF = top('final');
    const inL = smooth(1 - tL.top / H), inW = smooth(1 - tW.top / H), inP = smooth(1 - tP.top / H), inF = smooth(1 - tF.top / H);
    const pl1 = clamp(-tL.top / (tL.height - H)), pw = clamp(-tW.top / (tW.height - H));
    let A, B, t; if (tF.top < H * 1.02) { A = B = 'final'; t = 0; } else if (inW > 0) { A = 'layers'; B = 'works'; t = inW; } else { A = 'hero'; B = 'layers'; t = inL; }
    const a = at(A, POSE[A].fit), b = at(B, POSE[B].fit), pA = POSE[A], pB = POSE[B];
    /* линейная доля держит модель на месте, пока секции меняются */
    const raw = A === B ? 0 : clamp(1 - (B === 'works' ? tW : tL).top / H), P = { x: lerp(a.x, b.x, t), y: lerp(a.y, b.y, raw), s: lerp(a.s, b.s, t) };
    intro = Math.min(1, intro + dt / 2.4); const io = 1 - Math.pow(1 - intro, 4);
    /* слои: вход, перебор, сборка */
    const e = lerp(pA.e, pB.e, t) * (1 - smooth((pl1 - .9) / .1) * .0);
    const tr = lerp(pA.ry, pB.ry, t) + (A === 'layers' || B === 'layers' ? -pl1 * .2 * (1 - inW) * inL : 0) + (B === 'works' ? (pw - .5) * .34 : 0) + (A === 'final' ? (1 - inF) * -.9 : 0);
    const K = calm ? 60 : 7;
    if (A === 'final' && cur.sec !== 'final') cur.ry = tr; cur.sec = A;
    if (intro < 1) { cur.ry = lerp(-2.5, tr, io); cur.e = lerp(1.15, e, smooth((intro - .25) / .7)); } else { cur.ry = damp(cur.ry, tr, K, dt); cur.e = damp(cur.e, e, K, dt); }
    cur.rx = damp(cur.rx, lerp(pA.rx, pB.rx, t), K, dt); cur.mx = damp(cur.mx, live ? mouse.x : 0, 4, dt); cur.my = damp(cur.my, live ? mouse.y : 0, 4, dt);
    const E = cur.e, fl = live ? Math.sin(clock * .9) : 0;
    rig.position.set(P.x + E * .55 * P.s, P.y, 0); rig.scale.setScalar(P.s * lerp(.86, 1, io)); mon.rotation.set(cur.rx + cur.my * .06, cur.ry + cur.mx * .13 + fl * .018, 0); mon.position.y = -.1 + E * fl * .05;
    front.position.z = E * 4.75; back.position.z = -E * 3.3; mon.position.z = 0;
    const ns = clamp(pl1 * 4.4 - .1, 0, 4), si = inL < .55 ? -1 : Math.min(3, Math.floor(ns));
    LAY.forEach((l, i) => { l.up = damp(l.up, i === si && E > .6 ? 1 : 0, K, dt); l.o.visible = l.o === pic || E > .015; l.o.position.set(SX, l.up * .42, lerp(l.z0, l.z, clamp(E, 0, 1.15))); l.o.scale.setScalar(1 + l.up * .03); });
    aoM.material.opacity = 1 - clamp(E * 1.6);
    if (si !== step) { step = si; steps.forEach((s, i) => s.classList.toggle('on', i === Math.max(0, si))); }
    steps.forEach((s, i) => s.style.setProperty('--k', clamp(ns - i)));
    /* каналы */
    if (inW > .5) setCase(Math.min(4, Math.floor(pw * 5)));
    mode = A === 'final' ? 'final' : inW > .5 ? 'works' : inL > .3 ? 'layers' : 'hero';
    show(mode === 'final' ? 'fin' : mode === 'layers' ? 'bmw' : mode === 'hero' ? HERO[heroAt] : clipBtns[channel][picks[channel]].dataset.clip, live && intro > .5 && inP < 1 && rig.visible);
    su.k.value = Math.min(1, su.k.value + dt / .55); su.t.value = clock; if (intro > .62) su.on.value = Math.min(.8, su.on.value + dt * 1.1);
    const g = Math.sin(clamp(su.k.value) * Math.PI);
    cur.ch = damp(cur.ch, inW > .5 ? channel : 0, 9, dt); kCh.rotation.z = 1.12 - cur.ch * .56; kVol.rotation.z = -.6 + (live ? Math.sin(clock * .4) * .12 : 0); btns.forEach((x, i) => x.position.z = Z + (inW > .5 && i === picks[channel] ? -.012 : .02));
    M.red.emissiveIntensity = A === 'final' ? .7 + (live ? Math.sin(clock * 3) * .3 : 0) : .35 + g * .35;
    for (let c = 0; c < 2; c++) { const lv = 9 + 4.2 * Math.sin(clock * 5.1 + c) * Math.sin(clock * 2.3 + c * 2) + 2.6 * Math.sin(clock * 11.7 + c * 4); for (let i = 0; i < 18; i++) seg.setColorAt(c * 18 + i, col.set(i < lv && su.on.value > .1 ? (i > 14 ? '#ff4a36' : i > 11 ? '#f0cf6a' : '#a9d59a') : '#3a3b33')); } seg.instanceColor.needsUpdate = true;
    if (live && now - tcAt > 90) { tcAt = now; drawTc(clock + 4); }
    tc.visible = over.visible = E < .12 && su.on.value > .5; glass.visible = E < .1;
    /* пульт */
    const c = at('console', [5.7, 4]); crig.visible = HOME && Math.abs(c.y) < (H * upp) * 1.1; crig.position.set(c.x, c.y, 0); crig.scale.setScalar(c.s);
    const cp = (slots.console || heroSlot).getBoundingClientRect(), q = clamp(1 - (cp.top + cp.height / 2) / H); con.rotation.set(lerp(.55, 1.12, smooth(q * 1.8)) + cur.my * .05, lerp(-.8, -.03, smooth(q * 1.8)) + cur.mx * .1, 0, 'XYZ');
    if (pack !== lastPack) { lastPack = pack; drawLcd(); } cur.cap = damp(cur.cap, FX[pack], calm ? 60 : 9, dt); cap.position.x = cur.cap; kn2[0].rotation.z = -cur.cap * .9; kn2[1].rotation.z = cur.cap * .5 + 1;
    leds.forEach((l, i) => l.material.emissiveIntensity = damp(l.material.emissiveIntensity, i <= pack ? 1.6 : 0, 10, dt));
    rig.visible = Math.abs(P.y) < H * upp * 1.3;
    document.body.classList.toggle('scrolled', scrollY > 40);
    bu.r.value.set(W, H); bu.t.value = clock + 20; bu.s.value = damp(bu.s.value, S0 + scrollY / H * .16, 5, dt); const quiet = inF > .5 ? 0 : HOME ? Math.max(inL * .42 * (1 - inW), inW * .12 * (1 - inP), inP * .72) : smooth((scrollY / H - .5) * 2) * .72; bu.q.value = damp(bu.q.value, quiet, 5, dt); bu.m.value.set(cur.mx, -cur.my);
    renderer.clear(); renderer.render(bScene, bCam); renderer.clearDepth(); if (rig.visible || crig.visible) renderer.render(scene, cam);
  }
  requestAnimationFrame(frame);
  window.__ready = true;
}
