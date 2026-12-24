// The 3D world: a globe, and five real places built from satellite pictures, terrain and building outlines.
// East is +x, south is +z, up is +y. One unit is 100 m in the cities and at the reservoir; India is drawn 93 units wide.
import * as T from './lib/three.module.js';
const A = './assets/', V = (x, y, z) => new T.Vector3(x, y, z), rad = Math.PI / 180, mix = (a, b, t) => a + (b - a) * t, ease = t => t < .5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2;
export const RED = 0xff4a32, BLUE = 0x2f8dff, WHITE = 0xffffff;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

// lat, lon, light and first view of each place
export const PLACES = {
  globe: { lat: 20, lon: 60, name: '' },
  india: { lat: 21, lon: 80, name: 'India', size: 93, sun: [-60, 34], sunCol: 0xfff0d6, power: 3.1, haze: '#cfe0ea', top: '#3f86c4', cam: [4, 50, 96], at: [-3, 0, 3], lift: 5 },
  water: { lat: 54.505, lon: -2.805, name: 'Haweswater, England', size: 130, sun: [110, 24], sunCol: 0xffe2bd, power: 3.4, haze: '#dfe3e2', top: '#7ea7c0', cam: [150, 17, 68], at: [2, 9, -4], lift: 1.7 },
  tokyo: { lat: 35.652, lon: 139.765, name: 'Tokyo Bay', size: 90, sun: [-105, 13], sunCol: 0xffb27a, power: 3.2, haze: '#e9b8a0', top: '#4a5f96', cam: [150, 13, 48], at: [-2.5, 5, 0], lift: 1, lit: .55 },
  paris: { lat: 48.8915, lon: 2.2385, name: 'La Défense, Paris', size: 80, sun: [-120, 17], sunCol: 0xffd9b0, power: 3, haze: '#d5cfd2', top: '#6f86ad', cam: [14, 17, 50], at: [0, 5, 8], lift: 1.3, lit: .3 },
  miami: { lat: 25.775, lon: -80.185, name: 'Miami', size: 90, sun: [120, 30], sunCol: 0xfff0d2, power: 3.3, haze: '#cfe9ee', top: '#2f8fd0', cam: [118, 21, 42], at: [-4, 6, 1], lift: 1, lit: 0 },
};
PLACES.visits = { ...PLACES.india, sun: [70, 17], sunCol: 0xffc493, haze: '#e5c9b6', top: '#5674a8', cam: [-10, 48, 96], at: [-3, 0, 3] };
export const ROUTE = ['india', 'water', 'tokyo', 'paris', 'miami', 'visits'];

const onGlobe = (lat, lon, r) => V(r * Math.cos(lat * rad) * Math.cos(lon * rad), r * Math.sin(lat * rad), -r * Math.cos(lat * rad) * Math.sin(lon * rad));

export class World {
  constructor(canvas, labels, veil) {
    this.el = canvas; this.labelBox = labels; this.veil = veil; this.cache = {}; this.labels = []; this.pad = [0, 0]; this.t = 0; this.tweens = [];
    const g = this.gl = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    g.toneMapping = T.ACESFilmicToneMapping; g.toneMappingExposure = .92; g.shadowMap.enabled = true; g.shadowMap.type = T.PCFShadowMap;
    this.small = Math.min(innerWidth, innerHeight) < 620; this.cam = new T.PerspectiveCamera(38, 1, .05, 900);
    this.view = { az: 0, el: 20, dist: 30, at: V(0, 0, 0) }; this.goal = null; this.loader = new T.TextureLoader(); this.steer();
  }
  tex(f, color = true) { return new Promise((ok, no) => this.loader.load(A + f, t => { if (color) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; ok(t); }, undefined, () => no(Error(f + ' did not load')))); }
  async start() { this.meta = await (await fetch(A + 'places.json')).json(); await this.load('globe'); this.show('globe'); this.size(); if (!this.still) this.loop(); }

  // ---------- the globe
  async globe() {
    const s = new T.Scene(), [day, night, relief] = await Promise.all([this.tex('earth.jpg', false), this.tex('earth_night.jpg', false), this.tex('earth_relief.jpg', false)]);
    const u = { day: { value: day }, night: { value: night }, relief: { value: relief }, sun: { value: V(.2, .5, .85) }, t: { value: 0 } }, vs = `varying vec2 q;varying vec3 n,w;void main(){q=uv;n=normalize(position);vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`;
    const noise = `float h(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}float N(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}float F(vec3 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*N(p);p=p*2.03+1.7;a*=.5;}return s;}
      float cloud(vec3 n,float t){vec3 p=n*2.1+vec3(t*.006,0,0);p.y*=1.7;vec3 k=vec3(F(p*1.4),F(p*1.4+5.2),F(p*1.4+9.1));float c=F(p*1.5+k*1.7);return smoothstep(.52,.78,c)*.85;}`;
    const ball = new T.Mesh(new T.SphereGeometry(10, 128, 96), new T.ShaderMaterial({ uniforms: u, vertexShader: vs, fragmentShader: noise + `
      uniform sampler2D day,night,relief;uniform vec3 sun;uniform float t;varying vec2 q;varying vec3 n,w;
      void main(){vec3 E=normalize(vec3(-n.z,0.,n.x))*-1.,U=cross(E,n)*-1.;vec2 d=vec2(1./2048.,1./1024.);float a=texture2D(relief,q).r;
      vec3 m=normalize(n-(E*(texture2D(relief,q+vec2(d.x,0)).r-a)+U*(texture2D(relief,q+vec2(0,d.y)).r-a))*2.6);
      float wet=texture2D(relief,q).g,L=dot(m,sun),b=dot(n,sun);vec3 v=normalize(cameraPosition-w),c=texture2D(day,q).rgb;c=mix(c,c*vec3(.75,1.,1.15)+vec3(0.,.012,.03),wet);
      float sh=1.-.45*cloud(normalize(n+sun*.012),t);vec3 o=c*(.05+1.28*max(L,0.)*sh);
      o+=wet*vec3(1.,.9,.75)*pow(max(dot(reflect(-sun,n),v),0.),38.)*.55*step(0.,b);
      o+=texture2D(night,q).rgb*vec3(1.2,.95,.65)*1.5*smoothstep(.08,-.18,b);
      float f=pow(1.-max(dot(n,v),0.),3.2);o=mix(o,vec3(.36,.62,1.),f*.75*smoothstep(-.25,.5,b));gl_FragColor=vec4(o,1.);}` }));
    ball.renderOrder = 0; s.add(ball);
    s.add(new T.Mesh(new T.SphereGeometry(10.07, 96, 64), new T.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, vertexShader: vs, fragmentShader: noise + `uniform vec3 sun;uniform float t;varying vec3 n,w;void main(){float c=cloud(n,t),b=dot(n,sun);gl_FragColor=vec4(vec3(1.)*(.06+1.02*smoothstep(-.12,.75,b)),c);}` })));
    s.add(new T.Mesh(new T.SphereGeometry(10.75, 96, 64), new T.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, side: T.BackSide, blending: T.AdditiveBlending, vertexShader: vs, fragmentShader: `uniform vec3 sun;varying vec3 n,w;void main(){vec3 v=normalize(cameraPosition-w);float r=length(cross(v,w));float g=pow(clamp((10.75-r)/.75,0.,1.),2.6);gl_FragColor=vec4(vec3(.3,.58,1.)*g*(.1+1.05*smoothstep(-.35,.5,dot(n,sun))),1.);}` })));
    const st = new Float32Array(5400), sz = []; for (let i = 0; i < 1800; i++) { const p = V(Math.random() - .5, Math.random() - .5, Math.random() - .5).normalize().multiplyScalar(400); st.set([p.x, p.y, p.z], i * 3); const b = .25 + .75 * Math.random() ** 4; sz.push(b, b, b); }
    const sg = new T.BufferGeometry(); sg.setAttribute('position', new T.BufferAttribute(st, 3)); sg.setAttribute('color', new T.Float32BufferAttribute(sz, 3)); s.add(new T.Points(sg, new T.PointsMaterial({ size: 1.4, sizeAttenuation: false, vertexColors: true })));
    // the route
    const pts = ROUTE.map(k => PLACES[k]), arcs = [];
    for (let i = 0; i < pts.length - 1; i++) { const a = onGlobe(pts[i].lat, pts[i].lon, 1), b = onGlobe(pts[i + 1].lat, pts[i + 1].lon, 1), g = a.angleTo(b), P = []; for (let k = 0; k <= 60; k++) { const t = k / 60, q = a.clone().multiplyScalar(Math.sin((1 - t) * g)).addScaledVector(b, Math.sin(t * g)).normalize(); P.push(q.multiplyScalar(10.05 + 1.5 * g * t * (1 - t) * 2)); } const c = new T.CatmullRomCurve3(P), m = new T.Mesh(new T.TubeGeometry(c, 80, .022, 6), new T.MeshBasicMaterial({ color: WHITE, transparent: true, opacity: .85 })); arcs.push(m); s.add(m); }
    const labels = []; for (const k of ROUTE.slice(0, 5)) { const p = PLACES[k], at = onGlobe(p.lat, p.lon, 10.05), m = new T.Mesh(new T.SphereGeometry(.13, 20, 16), new T.MeshBasicMaterial({ color: RED })); m.position.copy(at); m.name = k; s.add(m); labels.push({ at: onGlobe(p.lat, p.lon, 10.2), text: k === 'water' ? 'England' : k === 'tokyo' ? 'Tokyo' : k === 'paris' ? 'Paris' : p.name, k, far: 1 }); }
    return { scene: s, tick: t => { u.t.value = t; u.sun.value.copy(this.cam.position).normalize().applyAxisAngle(V(0, 1, 0), .75).add(V(0, .25, 0)).normalize(); }, labels, globe: true, arcs };
  }

  // ---------- a real place on the ground
  hazed(mat, P, wet, extra = '', pic = null) {
    const c = new T.Color(P.haze); c.convertLinearToSRGB(); const u = { uH: { value: c }, uR: { value: P.size / 2 }, uT: { value: 0 }, uWet: { value: wet || null }, uK: { value: P.k || .0042 }, uLit: { value: P.lit || 0 }, uPic: { value: pic } }; (this.waves ||= []).push(u.uT);
    mat.onBeforeCompile = s => {
      Object.assign(s.uniforms, u);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;' + (extra ? 'attribute vec3 wall;varying vec3 vWall;' : '')).replace('#include <project_vertex>', '#include <project_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;' + (extra ? 'vWall=wall;' : ''));
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vW;uniform vec3 uH;uniform float uR,uT,uK,uLit;${wet ? 'uniform sampler2D uWet;float wt;' : ''}${extra ? 'varying vec3 vWall;uniform sampler2D uPic;float R1(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}float glow=0.;' : ''}`)
        .replace('#include <fog_fragment>', `float hz=max(smoothstep(.6,.97,max(abs(vW.x),abs(vW.z))/uR),smoothstep(.62,.99,length(vW.xz)/uR)),ds=length(vViewPosition)*uK;gl_FragColor.rgb=mix(gl_FragColor.rgb,uH,max(hz,1.-exp(-ds*ds)));`);
      if (wet) s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\nwt=smoothstep(.35,.75,texture2D(uWet,vMapUv).r);')
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.16,wt);')
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\nif(wt>0.){vec2 p=vW.xz*5.;float a=uT*1.3;vec2 k=vec2(cos(p.x*1.3+p.y*.7+a)+.6*cos(p.x*2.9-p.y*2.1-a*1.4)+.4*sin(p.y*5.3+p.x*1.1+a*2.),cos(p.y*1.5-p.x*.6+a*.9)+.6*sin(p.x*2.3+p.y*3.1+a*1.2)+.4*cos(p.x*4.7-p.y*2.2+a*1.7));float fd=1./(1.+length(vViewPosition)*.03);normal=normalize(normal+(viewMatrix*vec4(k.x,0.,k.y,0.)).xyz*.05*wt*fd);}`);
      if (extra) s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
if(vWall.z>0.){float px=max(fwidth(vWall.x),fwidth(vWall.y)),kk=1.-smoothstep(.02,.045,px);vec2 cell=mix(vec2(.17,.14),vec2(.036),step(.5,kk)),g=vWall.xy/cell,f=fract(g);float fw=max(fwidth(g.x),fwidth(g.y)),k=1.-smoothstep(.45,1.3,fw),w=smoothstep(.1,.2,f.x)*smoothstep(.9,.8,f.x)*smoothstep(.16,.28,f.y)*smoothstep(.94,.84,f.y);float on=step(1.-uLit*.5,R1(floor(g)+vWall.z*7.));w=mix(.5,w,k);diffuseColor.rgb*=mix(1.,.36,w);glow=w*mix(uLit*.25,on,k)*step(.001,uLit);}
else diffuseColor.rgb=pow(texture2D(uPic,vec2(vW.x,-vW.z)/(uR*2.)+.5).rgb,vec3(1.))*1.05;`)
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=vec3(1.,.72,.42)*glow*.9;')
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nif(vWall.z>0.)roughnessFactor=.38;');
    };
    mat.customProgramCacheKey = () => (wet ? 'g' : '') + (extra ? 'b' : ''); return mat;
  }
  async heights(k) {
    const im = await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(Error(k + ' terrain did not load')); i.src = A + k + '_h.png'; });
    const n = im.width, c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0); const d = x.getImageData(0, 0, n, n).data, [lo, hi] = this.meta[k].h, h = new Float32Array(n * n); for (let i = 0; i < n * n; i++) h[i] = lo + (d[4 * i] * 256 + d[4 * i + 1]) / 65535 * (hi - lo); return { n, h };
  }
  async place(k) {
    const P = PLACES[k], file = k === 'visits' ? 'india' : k, s = new T.Scene(), [pic, wet, H, blds] = await Promise.all([this.tex(file + '.jpg'), this.tex(file + '_wet.png', false), this.heights(file), P.lit === undefined ? null : fetch(A + file + '_b.json').then(r => r.json())]);
    const S = P.size, D = file === 'india' ? 100 : S, zero = file === 'water' ? this.meta.water.level : 0, up = file === 'india' ? P.lift / 8000 : P.lift / 100;
    P.depth = D; const at = (x, z) => { const i = Math.min(H.n - 2, Math.max(0, (x / S + .5) * H.n - .5)), j = Math.min(H.n - 2, Math.max(0, (z / D + .5) * H.n - .5)), a = i | 0, b = j | 0, u = i - a, v = j - b, q = b * H.n + a; return (mix(mix(H.h[q], H.h[q + 1], u), mix(H.h[q + H.n], H.h[q + H.n + 1], u), v) - zero) * up; };
    const seg = this.small ? 220 : 380, g = new T.PlaneGeometry(S, D, seg, seg); g.rotateX(-Math.PI / 2); const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, at(p.getX(i), p.getZ(i))); g.computeVertexNormals();
    const ground = new T.Mesh(g, this.hazed(new T.MeshStandardMaterial({ map: pic, roughness: .95 }), P, wet)); ground.receiveShadow = true; ground.castShadow = file === 'water'; s.add(ground);
    // sky, sun, reflections
    const dir = V(Math.sin(P.sun[0] * rad) * Math.cos(P.sun[1] * rad), Math.sin(P.sun[1] * rad), -Math.cos(P.sun[0] * rad) * Math.cos(P.sun[1] * rad)), col = h => new T.Color(h).convertLinearToSRGB();
    const sky = new T.Mesh(new T.SphereGeometry(420, 32, 24), new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, uniforms: { a: { value: col(P.haze) }, b: { value: col(P.top) }, d: { value: dir }, c: { value: col(P.sunCol) } }, vertexShader: 'varying vec3 n;void main(){n=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform vec3 a,b,c,d;varying vec3 n;void main(){vec3 v=normalize(n);float s=max(dot(v,d),0.);vec3 o=mix(a,b,pow(smoothstep(-.01,.62,v.y),.72));o+=c*(pow(s,900.)*1.6+pow(s,14.)*.2)*smoothstep(-.02,.05,v.y);gl_FragColor=vec4(o,1.);}' }));
    const ss = new T.Scene(); ss.add(sky.clone()); const pm = new T.PMREMGenerator(this.gl); s.environment = pm.fromScene(ss, .01, 1, 500).texture; s.environmentIntensity = .55; pm.dispose(); s.add(sky);
    const L = new T.DirectionalLight(P.sunCol, P.power); L.position.copy(dir).multiplyScalar(120); L.castShadow = true; const r = file === 'water' ? 62 : 36, sc = L.shadow.camera; sc.left = sc.bottom = -r; sc.right = sc.top = r; sc.near = 10; sc.far = 260; L.shadow.mapSize.setScalar(this.small ? 1024 : 2048); L.shadow.bias = -.0006; L.shadow.normalBias = .06; s.add(L, new T.HemisphereLight(0xdcecff, 0x8a8370, .5));
    if (blds) s.add(this.city(blds, at, P, pic));
    const o = { scene: s, at, P, labels: [], tick: t => { for (const w of this.waves) w.value = t; } }; Object.assign(o, this[file === 'india' ? 'plants' : k + 'Set'](o, k)); return o;
  }
  city(B, at, P, pic) {
    const pos = [], nor = [], col = [], wall = [], idx = []; let n = 0, seed = 5; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, tint = [[.86, .84, .8], [.7, .72, .74], [.92, .91, .89], [.55, .6, .66], [.78, .7, .62]];
    B.forEach((b, id) => {
      const h = b[0] / 100, pts = []; for (let i = 1; i < b.length; i += 2) pts.push(new T.Vector2(b[i] / 100, -b[i + 1] / 100)); const cx = pts.reduce((a, q) => a + q.x, 0) / pts.length, cz = pts.reduce((a, q) => a + q.y, 0) / pts.length, y = at(cx, cz), c = tint[rnd() * tint.length | 0], w = .85 + .2 * rnd(), C = c.map(v => v * w * .8); let run = 0;
      pts.forEach((a, i) => { const q = pts[(i + 1) % pts.length], dx = q.x - a.x, dz = q.y - a.y, l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l; for (const [e, v, uu] of [[a, 0, 0], [q, 0, l], [q, h, l], [a, h, 0]]) { pos.push(e.x, y - (v ? 0 : .15) + v, e.y); nor.push(nx, 0, nz); col.push(...C); wall.push(run + uu, v, 1 + id % 97); } idx.push(n, n + 1, n + 2, n, n + 2, n + 3); n += 4; run += l; });
      const f = T.ShapeUtils.triangulateShape(pts, []), m = n; for (const q of pts) { pos.push(q.x, y + h, q.y); nor.push(0, 1, 0); col.push(...C.map(v => v * .9)); wall.push(0, 0, 0); n++; } for (const t of f) idx.push(m + t[0], m + t[1], m + t[2]);
    });
    const g = new T.BufferGeometry(); for (const [k, a] of [['position', pos], ['normal', nor], ['color', col], ['wall', wall]]) g.setAttribute(k, new T.Float32BufferAttribute(a, 3)); g.setIndex(idx);
    const m = new T.Mesh(g, this.hazed(new T.MeshStandardMaterial({ vertexColors: true, roughness: .8, side: T.DoubleSide }), P, null, 'city', pic)); m.castShadow = m.receiveShadow = true; return m;
  }
  ll(k, lon, lat) { const b = this.meta[k].bb, P = PLACES[k]; return [((lon - b[0]) / (b[2] - b[0]) - .5) * P.size, (.5 - (lat - b[1]) / (b[3] - b[1])) * (P.depth || P.size)]; }

  // ---------- what stands in each place
  plants(o, k) {
    const D = this.data.plants.filter(p => p[6] && p[8]), n = D.length, g = new T.CylinderGeometry(.36, .36, 1, 6); g.translate(0, .5, 0);
    const m = new T.InstancedMesh(g, new T.MeshStandardMaterial({ roughness: .35, emissive: WHITE, emissiveIntensity: .0 }), n); m.castShadow = true; m.frustumCulled = false; if (k === 'india') m.name = 'plant'; o.scene.add(m);
    const beam = new T.CylinderGeometry(.13, .13, 1, 8, 1, true); beam.translate(0, .5, 0); const b = new T.InstancedMesh(beam, new T.MeshBasicMaterial({ transparent: true, opacity: .75, depthWrite: false }), n); b.frustumCulled = false; o.scene.add(b); const M = new T.Matrix4(), q = new T.Quaternion(), c = new T.Color();
    const spot = D.map(p => { const [x, z] = this.ll('india', p[3], p[4]); return V(x, o.at(x, z) - .05, z); }), tall = D.map(p => .5 + 5.2 * Math.sqrt(p[8] / 1.72e7)); let now = tall.map(() => new T.Color(RED));
    const place = () => { spot.forEach((s, i) => { M.compose(s, q, V(1, tall[i], 1)); m.setMatrixAt(i, M); M.compose(s, q, V(0, 0, 0)); b.setMatrixAt(i, M); m.setColorAt(i, now[i]); b.setColorAt(i, c.set(WHITE)); }); m.instanceMatrix.needsUpdate = b.instanceMatrix.needsUpdate = true; }; place();
    const tag = { at: V(0, 0, 0), text: '' }; o.labels.push(tag);
    return { plants: D, tag: i => { tag.at.copy(spot[i]).y += tall[i] + .4; tag.text = D[i][9] || D[i][0]; this.relabel(); }, paint: (f, beams) => { const to = D.map((p, i) => new T.Color(f(p, i))), from = now.map(x => x.clone()); this.tween(.7, t => { now = from.map((a, i) => a.clone().lerp(to[i], t)); now.forEach((x, i) => m.setColorAt(i, x)); m.instanceColor.needsUpdate = true; if (beams) { spot.forEach((s, i) => { const h = beams(D[i], i); M.compose(V(s.x, s.y + tall[i], s.z), q, h ? V(1, 14 * t, 1) : V(0, 0, 0)); b.setMatrixAt(i, M); }); b.instanceMatrix.needsUpdate = true; } }, 'paint'); } };
  }
  waterSet(o) {
    const [x, z] = this.ll('water', -2.8, 54.522), G = new T.Group(), H = 24, R = 3.4, y = v => (v - 70) / 35 * H, low = 1.2; G.position.set(x, 0, z); o.scene.add(G);
    const cyl = (r, m) => { const g = new T.CylinderGeometry(r, r, 1, 56); g.translate(0, .5, 0); return new T.Mesh(g, m); };
    const glass = cyl(R + .35, new T.MeshPhysicalMaterial({ color: WHITE, transparent: true, opacity: .16, roughness: .05, depthWrite: false })); glass.scale.y = H + low; glass.renderOrder = 3; G.add(glass);
    const water = cyl(R, new T.MeshStandardMaterial({ color: 0x1565c8, roughness: .08, emissive: 0x0b3f86, emissiveIntensity: .6 })); water.castShadow = true; G.add(water);
    const band = cyl(R + .55, new T.MeshBasicMaterial({ color: RED, transparent: true, opacity: .34, depthWrite: false })); band.renderOrder = 4; G.add(band);
    const ring = v => { const m = new T.Mesh(new T.TorusGeometry(R + .55, .09, 10, 72), new T.MeshBasicMaterial({ color: v })); m.rotation.x = Math.PI / 2; G.add(m); return m; }, r0 = ring(WHITE), r1 = ring(RED);
    const l0 = { at: V(x, 0, z), text: '', dx: R + .8 }, l1 = { at: V(x, 0, z), text: '', dx: R + .8 }; o.labels = [l0, l1]; let last = 100;
    return { gauge: (level, idle, ok) => { const a = last; last = level; r0.position.y = low + y(100); r1.position.y = low + y(idle); band.position.y = low + y(idle); band.scale.y = Math.max(.01, y(100) - y(idle)); this.tween(.6, t => { water.scale.y = low + y(mix(a, level, t)); }, 'gauge'); water.material.color.set(ok ? 0x1f8bff : 0x7a5560); water.material.emissive.set(ok ? 0x0b55c0 : 0x3a1c22);
      l0.at.y = low + y(100); l0.text = 'Starting figure'; l1.at.y = low + y(idle); l1.text = `Error alone could show ${(100 - idle).toFixed(1)}% less`; this.relabel(); } };
  }
  tokyoSet(o) {
    const N = ['Dow Jones index', 'FTSE4Good index', 'MSCI Japan index', 'CDP score A- or better'], [cx, cz] = this.ll('tokyo', 139.766, 35.646), bars = [], G = new T.Group(); o.scene.add(G);
    N.forEach((t, i) => { const a = (-60 + i * 40) * rad, x = cx + Math.sin(a) * 11, z = cz - Math.cos(a) * 11 + 3, m = new T.Mesh(new T.CylinderGeometry(.55, .55, 9, 24), new T.MeshStandardMaterial({ roughness: .3 })), y = Math.max(0, o.at(x, z)); m.position.set(x, y + 4.5, z); m.castShadow = true; m.name = 'target' + i; G.add(m); bars.push(m); o.labels.push({ at: V(x, y + 9.8, z), text: t }); });
    const discs = [0, 1, 2, 3].map(i => { const m = new T.Mesh(new T.CylinderGeometry(2.1, 2.1, 1.5, 48), new T.MeshStandardMaterial({ color: RED, roughness: .35, emissive: RED, emissiveIntensity: .25 })); m.position.set(cx, .9 + i * 1.9, cz + 3); m.castShadow = true; G.add(m); return m; });
    const ring = new T.Mesh(new T.TorusGeometry(3, .16, 14, 90), new T.MeshStandardMaterial({ color: WHITE, emissive: WHITE, emissiveIntensity: .7 })); ring.rotation.x = Math.PI / 2; G.add(ring); const lab = { at: V(cx, 0, cz), text: '', dx: 3.3 }; o.labels.push(lab); let y0 = 4;
    return { misses: (met, k) => { met.forEach((ok, i) => { const c = ok ? BLUE : RED; bars[i].material.color.set(c); bars[i].material.emissive.set(c); bars[i].material.emissiveIntensity = .35; }); const n = met.filter(v => !v).length; discs.forEach((d, i) => { d.visible = i < n; }); const y = .9 + (k - 1) * 1.9 + .75, a = y0; y0 = y; this.tween(.5, t => { ring.position.set(cx, mix(a, y, t), cz + 3); lab.at.y = ring.position.y; }, 'ring'); const due = n >= k; ring.material.color.set(due ? RED : WHITE); ring.material.emissive.set(due ? RED : WHITE); lab.text = due ? 'Penalty due' : 'Penalty line'; this.relabel(); } };
  }
  parisSet(o) {
    const B = this.data.money.map((m, i) => ({ n: m[0], ok: m[1], i })).sort((a, b) => b.ok - a.ok || b.n - a.n), all = [];
    B.forEach((b, i) => { const c = i % 9, r = i / 9 | 0, h = b.n / 1500 * 10, x = (c - 4) * 3.3, z = 12 + r * 3.6 - Math.abs(c - 4) * .25, m = new T.Mesh(new T.BoxGeometry(1.7, 1, 1.7), new T.MeshStandardMaterial({ roughness: .12, metalness: .35 })), y = o.at(x, z); m.scale.y = h; m.position.set(x, y + h / 2, z); m.castShadow = true; o.scene.add(m); all.push({ m, b }); if (b.n >= 1200) o.labels.push({ at: V(x, y + h + .5, z), text: `€${(b.n / 1000).toFixed(1)}bn bond` }); });
    return { publish: open => { all.forEach(({ m, b }) => { const lit = b.ok || open, c = lit ? (b.ok ? 0xffffff : 0x8fc4ff) : 0x16181b; m.material.color.set(c); m.material.emissive.set(lit ? c : 0); m.material.emissiveIntensity = .6; }); } };
  }
  miamiSet(o) {
    const days = this.data.tower.days, n = days.length, [cx, cz] = this.ll('miami', -80.191, 25.771), R = 8.2, m = new T.InstancedMesh(new T.BoxGeometry(.62, .34, .12), new T.MeshStandardMaterial({ roughness: .4, }), n), M = new T.Matrix4(), q = new T.Quaternion(), c = new T.Color(), up = V(0, 1, 0); m.frustumCulled = false; m.castShadow = true; o.scene.add(m); PLACES.miami.at = [cx, 5, cz];
    const spot = i => { const a = i / 73 * Math.PI * 2; return [cx + Math.sin(a) * R, 3.6 + i / 73 * 2.1, cz + Math.cos(a) * R, a]; };
    const lab = { at: V(cx, 0, cz), text: '' }; o.labels = [lab];
    return { day: d => { for (let i = 0; i < n; i++) { const [x, y, z, a] = spot(i); q.setFromAxisAngle(up, a); const s = i < d ? 1 : 0; M.compose(V(x, y, z), q, V(s, s, s)); m.setMatrixAt(i, M); m.setColorAt(i, c.set(days[i] === 't' ? 0x9aa7ad : days[i] === 'o' ? RED : BLUE)); } m.instanceMatrix.needsUpdate = m.instanceColor.needsUpdate = true; const [x, y, z] = spot(Math.max(0, d - 1)); lab.at.set(x, y + .7, z); lab.text = `Day ${d}: ${{ t: 'trial', o: 'old settings', n: 'new settings' }[days[d - 1]]}`; this.relabel(); } };
  }

  // ---------- moving about
  load(k) { return this.cache[k] ||= (k === 'globe' ? this.globe() : this.place(k)).then(o => (o.name = k, o)).catch(e => { delete this.cache[k]; throw e; }); }
  async show(k) { const o = await this.load(k), P = PLACES[k]; this.now = o; if (o.globe) Object.assign(this.view, { az: this.gaz ?? 60, el: this.gel ?? 18, dist: this.far(), at: V(0, 0, 0) }); else { this.scene = o; Object.assign(this.view, { az: P.cam[0], el: P.cam[1], dist: P.cam[2] * this.fit(), at: V(...P.at) }); } this.relabel(); for (const c in this.cache) if (c !== k && c !== 'globe' && c !== this.keep) { const d = this.cache[c]; delete this.cache[c]; d.then(x => this.drop(x)); } return o; }
  drop(o) { o.scene.traverse(x => { x.geometry?.dispose(); if (x.material) { for (const v of [x.material.map]) v?.dispose(); x.material.dispose(); } }); o.scene.environment?.dispose(); }
  far() { const px = Math.min(this.w - this.pad[0], this.h - this.pad[1]) / this.h; return Math.max(37, 31 / px) * (this.pad[0] ? 1.05 : 1); }
  fit() { const [px, py] = this.pad; return Math.max(1, .95 * this.h / (this.w - px), .8 * this.h / (this.h - py)); }
  async fly(k) {                                                    // up through the haze, over the globe, down again
    const run = this.run = (this.run || 0) + 1, from = this.now, P = PLACES[k]; this.busy = true; this.keep = k; const ready = this.load(k); this.labelBox.replaceChildren();
    const veil = (P2, a) => { this.veil.style.background = P2.haze || '#0a1420'; this.veil.style.opacity = a; }, stop = () => run !== this.run;
    try {
      if (calm || this.still) { await ready; if (!stop()) await this.show(k); veil(P, 0); return !stop(); }
      if (!from.globe) { const d = this.view.dist, e = this.view.el; await this.tween(1.1, t => { this.view.dist = d * (1 + 1.3 * t); this.view.el = mix(e, 70, t * .6); veil(from.P, Math.min(1, t * 1.25)); }, 'fly'); if (stop()) return; const q = PLACES[from.name]; this.gaz = q.lon; this.gel = q.lat; await this.show('globe'); this.view.dist = 13; }
      if (k === 'globe') { const d = this.view.dist, a = this.view.az; await this.tween(1.5, t => { this.view.dist = mix(d, this.far(), t); this.view.el = mix(this.view.el, 18, t * .1); veil(from.P || P, Math.max(0, 1 - t * 2)); }, 'fly'); veil(P, 0); this.gaz = a; this.gel = 18; this.relabel(); return !stop(); }
      const v = this.view, a = ((v.az + 540) % 360) - 180, e = v.el, d = v.dist; let da = P.lon - a; da -= 360 * Math.round(da / 360); const far = Math.min(30, 17 + Math.abs(da) * .1);
      await this.tween(1.9, t => { v.az = a + da * t; v.el = mix(e, P.lat, t); v.dist = t < .5 ? mix(d, far, t * 2) : mix(far, 12, t * 2 - 1); veil(from.P || P, Math.max(0, from.P ? 1 - t * 3 : 0)); }, 'fly'); if (stop()) return;
      await this.tween(.6, t => { v.dist = mix(12, 10.6, t); veil(P, t); }, 'fly'); await ready; if (stop()) return;
      await this.show(k); this.relabel(true); const D = v.dist, E = v.el, Z = v.az; await this.tween(1.7, t => { v.dist = D * mix(1.7, 1, t); v.el = mix(Math.min(80, E + 32), E, t); v.az = Z - 26 * (1 - t); veil(P, Math.max(0, 1 - t * 1.8)); }, 'fly'); veil(P, 0); return !stop();
    } finally { if (!stop()) { this.busy = false; this.relabel(); } }
  }
  tween(sec, f, name) { return new Promise(ok => { const old = this.tweens.findIndex(t => t.name === name); if (old >= 0) this.tweens.splice(old, 1)[0].ok(); if (calm || this.still) { f(1); return ok(); } f(0); this.tweens.push({ sec, f, name, ok, t: 0 }); }); }
  steer() {
    const el = this.el, P = new Map(); let pinch = 0, moved = 0;
    el.addEventListener('pointerdown', e => { el.setPointerCapture(e.pointerId); P.set(e.pointerId, [e.clientX, e.clientY]); moved = 0; this.idle = 0; });
    el.addEventListener('pointermove', e => { const p = P.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; P.set(e.pointerId, [e.clientX, e.clientY]); moved += Math.abs(dx) + Math.abs(dy); if (this.busy) return; this.idle = 0; if (P.size === 2) { const [a, b] = [...P.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) this.zoom(pinch / d); pinch = d; return; } const s = this.now?.globe ? .18 : .25; this.view.az -= dx * s; this.view.el += dy * s; this.clamp(); });
    const end = e => { P.delete(e.pointerId); pinch = 0; if (moved < 6 && e.type === 'pointerup' && !this.busy) this.pick(e); }; el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end);
    el.addEventListener('wheel', e => { e.preventDefault(); if (!this.busy) this.zoom(Math.exp(e.deltaY * .0011)); }, { passive: false });
    el.addEventListener('keydown', e => { const k = { ArrowLeft: [-6, 0], ArrowRight: [6, 0], ArrowUp: [0, 5], ArrowDown: [0, -5] }[e.key]; if (this.busy) return; if (k) { e.preventDefault(); this.view.az += k[0]; this.view.el += k[1]; this.clamp(); this.idle = 0; } else if (e.key === '+' || e.key === '=') this.zoom(.88); else if (e.key === '-') this.zoom(1.14); });
  }
  clamp() { const v = this.view; v.el = Math.max(this.now?.globe ? -70 : 6, Math.min(this.now?.globe ? 75 : 82, v.el)); }
  zoom(f) { const g = this.now?.globe, m = g ? [16, Math.max(60, this.far() * 1.2)] : [14, 135 * this.fit()]; this.view.dist = Math.max(m[0], Math.min(m[1], this.view.dist * f)); this.idle = 0; }
  pick(e) { const r = this.el.getBoundingClientRect(), c = new T.Raycaster(); c.setFromCamera(new T.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), this.cam); const h = c.intersectObjects(this.now.scene.children, true).find(x => x.object.name); if (h) this.onpick?.(h.object.name, h.instanceId); }

  // ---------- drawing
  size() { const w = this.el.clientWidth, h = this.el.clientHeight; if (!w || !h) return; this.w = w; this.h = h; this.gl.setPixelRatio(Math.min(devicePixelRatio, this.small ? 1.75 : 2)); this.gl.setSize(w, h, false); const [px, py] = this.pad; this.cam.aspect = w / h; this.cam.setViewOffset(w, h, -px / 2, py / 2, w, h); this.cam.updateProjectionMatrix(); }
  relabel(hide) { this.labelBox.replaceChildren(); if (!this.now) return; for (const l of this.now.labels) { l.el = null; l.wide = 0; if (hide || !l.text) continue; const s = document.createElement('span'); s.textContent = l.text; if (l.dx) s.className = 'side'; this.labelBox.append(s); l.el = s; } }
  frame(dt) {
    if (!this.now) return; this.t += dt; for (const t of [...this.tweens]) { t.t = Math.min(1, t.t + dt / t.sec); t.f(ease(t.t)); if (t.t >= 1) { this.tweens.splice(this.tweens.indexOf(t), 1); t.ok(); } }
    const v = this.view, c = this.cam; this.idle = (this.idle ?? 9) + dt; if (!this.busy && !calm && !this.still && this.idle > 2.5) v.az += dt * (this.now.globe ? 1.6 : .7);
    const g = this.now.globe, el = v.el * rad, az = v.az * rad; if (g) c.position.copy(onGlobe(v.el, v.az, v.dist)); else { c.position.set(v.at.x + v.dist * Math.cos(el) * Math.sin(az), v.at.y + v.dist * Math.sin(el), v.at.z + v.dist * Math.cos(el) * Math.cos(az)); const f = this.now.at(c.position.x, c.position.z) + .7; if (c.position.y < f) c.position.y = f; }
    c.lookAt(v.at); this.now.tick(this.t); this.gl.render(this.now.scene, c);
    const p = V(0, 0, 0), put = []; for (const l of this.now.labels) if (l.el) { p.copy(l.at); const hid = g && p.clone().normalize().dot(c.position.clone().normalize()) < 10 / v.dist + .06; const far = c.position.distanceTo(p); p.project(c); const off = l.dx ? l.dx / (far * Math.tan(c.fov * rad / 2)) * this.h / 2 : 0, y0 = (1 - p.y) / 2 * this.h; l.el.hidden = hid || p.z > 1; if (l.el.hidden) continue;
      // keep every label on screen and off its neighbours: flip side labels to the free side, slide the rest, then stack upwards
      const W = l.wide ||= l.el.offsetWidth + 10, mid = (p.x + 1) / 2 * this.w; let x = mid + off, y = y0; if (x + W > this.w) x = off && mid - off - W - 8 > 0 ? mid - off - W - 8 : this.w - W; if (x < 0 && mid > -40) x = 0;
      if (this.pad[1]) y = Math.max(y, 84); for (const q of put) if (x < q[0] + q[2] && q[0] < x + W && Math.abs(y - q[1]) < 19) y = q[1] - 19; put.push([x, y, W]); l.el.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; }
  }
  loop() { let last = performance.now(); const f = n => { requestAnimationFrame(f); const dt = Math.min(.05, (n - last) / 1000); last = n; if (!document.hidden) this.frame(dt); }; requestAnimationFrame(f); }
}
