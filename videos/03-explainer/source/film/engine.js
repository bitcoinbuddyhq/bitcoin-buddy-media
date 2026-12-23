// Offline WebGL2 renderer. Each output frame is the average of many cheap passes, each with its own
// light direction, sub-pixel offset, lens offset and moment in time. The average gives soft shadows,
// soft sky light, anti-aliasing, depth of field and motion blur without any per-effect code.
export const lin = h => {
  if (Array.isArray(h)) return h;
  const n = parseInt(h.slice(1), 16);
  return [n >> 16, n >> 8 & 255, n & 255].map(v => {
    v /= 255;
    return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
  });
};
export const mix3 = (a, b, k) => [0, 1, 2].map(i => a[i] + (b[i] - a[i]) * k);

// ---------- 3x4 affine matrices, row-major ----------
export const I = () => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0];
export const mul = (a, b) => {
  const o = new Array(12);
  for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) o[r * 4 + c] = a[r * 4] * b[c] + a[r * 4 + 1] * b[4 + c] +
    a[r * 4 + 2] * b[8 + c] + (c === 3 ? a[r * 4 + 3] : 0);
  return o;
};
const TR = (x, y, z) => [1, 0, 0, x, 0, 1, 0, y, 0, 0, 1, z], SC = (x, y, z) => [x, 0, 0, 0, 0, y, 0, 0, 0, 0, z, 0];
const RX = a => {
  const c = Math.cos(a), s = Math.sin(a);
  return [1, 0, 0, 0, 0, c, -s, 0, 0, s, c, 0];
};
const RY = a => {
  const c = Math.cos(a), s = Math.sin(a);
  return [c, 0, s, 0, 0, 1, 0, 0, -s, 0, c, 0];
};
const RZ = a => {
  const c = Math.cos(a), s = Math.sin(a);
  return [c, -s, 0, 0, s, c, 0, 0, 0, 0, 1, 0];
};
export const apply = (m, x, y, z) => [m[0] * x + m[1] * y + m[2] * z + m[3], m[4] * x + m[5] * y + m[6] * z + m[7], m[8] * x +
  m[9] * y + m[10] * z + m[11]];

const ELL = 0, TUBE = 1, ARC = 2, BOX = 3, CYL = 4, SLAB = 5, MESH = 6;
const STRIDE = 28;

// ---------- draw list ----------
export class Draw {
  constructor() {
    this.m = I();
    this.st = [];
    this.l = [[], [], [], [], [], []];
    this.meshes = [];
    this.defs = [[0, 0, 0, 0, 0, 0, 0, 0]];
    this.d = 0;
    this.alpha = 1;
    this.noShadow = 0;
  }
  push() {
    this.st.push([this.m, this.d, this.alpha, this.noShadow]);
    return this;
  }
  pop() {
    [this.m, this.d, this.alpha, this.noShadow] = this.st.pop();
    return this;
  }
  T(x, y = 0, z = 0) {
    this.m = mul(this.m, TR(x, y, z));
    return this;
  }
  S(x, y = x, z = x) {
    this.m = mul(this.m, SC(x, y, z));
    return this;
  }
  X(a) {
    this.m = mul(this.m, RX(a));
    return this;
  } Y(a) {
    this.m = mul(this.m, RY(a));
    return this;
  } Z(a) {
    this.m = mul(this.m, RZ(a));
    return this;
  }
  // Soft body bend for everything drawn until pop(): offset grows with the square of height.
  bend(bx, bz = 0, twist = 0) {
    if (!bx && !bz && !twist) return this;
    const o = apply(this.m, 0, 0, 0);
    this.defs.push([o[0], o[1], o[2], bx, bz, twist, 0, 0]);
    this.d = this.defs.length - 1;
    return this;
  }
  _i(t, m, p, c, g, e, kind) {
    this.l[t].push(...m, ...p, c[0], c[1], c[2], g, ...e, this.d, kind, this.alpha, this.noShadow);
  }
  ball(x, y, z, rx, ry, rz, c, g = .5) {
    this._i(ELL, mul(this.m, TR(x, y, z)), [rx, ry ?? rx, rz ?? rx, 0], c, g, [0, 0, 0, 0], 0);
    return this;
  }
  // look: [x,y] in -1..1; lids: top/bottom closure 0..1; tilt slants the top lid; pupil: angular size
  eye(x, y, z, r, look, top, bot, tilt, pupil, lid, kind = 1) {
    this._i(ELL, mul(this.m, TR(x, y, z)), [r, r, r, pupil], lid, tilt, [look[0], look[1], top, bot], kind);
    return this;
  }
  tube(x0, y0, z0, x1, y1, z1, r, c, g = .5, r1 = r) {
    const dx = x1 - x0, dy = y1 - y0, dz = z1 - z0, L = Math.hypot(dx, dy, dz) || 1e-6;
    const u = [dx / L, dy / L, dz / L];
    let ax = Math.abs(u[2]) < .9 ? [0, 0, 1] : [1, 0, 0];
    let e0 = [u[1] * ax[2] - u[2] * ax[1], u[2] * ax[0] - u[0] * ax[2], u[0] * ax[1] - u[1] * ax[0]];
    const n = Math.hypot(...e0);
    e0 = e0.map(v => v / n);
    const e2 = [e0[1] * u[2] - e0[2] * u[1], e0[2] * u[0] - e0[0] * u[2], e0[0] * u[1] - e0[1] * u[0]];
    this._i(TUBE, mul(this.m, [e0[0], u[0], e2[0], x0, e0[1], u[1], e2[1], y0, e0[2], u[2], e2[2], z0]), [L, r, r1, 0], c,
      g, [0, 0, 0, 0], 0);
    return this;
  }
  arc(x, y, z, R, r, a0, a1, c, g = .5) {
    this._i(ARC, mul(this.m, TR(x, y, z)), [R, r, a0, a1], c, g, [0, 0, 0, 0], 0);
    return this;
  }
  ring(x, y, z, R, r, c, g = .5) { return this.arc(x, y, z, R, r, 0, Math.PI * 2, c, g); }
  box(x, y, z, w, h, d, rad, c, g = .35) {
    this._i(BOX, mul(this.m, TR(x, y, z)), [w / 2, h / 2, d / 2, rad], c, g, [0, 0, 0, 0], 0);
    return this;
  }
  // rounded rectangle facing the camera: R is the corner radius, bev the soft edge
  slab(x, y, z, w, h, d, R, c, g = .35, bev = Math.min(.14, d / 2)) {
    this._i(SLAB, mul(this.m, TR(x, y, z)), [w / 2, h / 2, d / 2, Math.min(R, w / 2, h / 2)], c, g, [bev, 0, 0, 0], 0);
    return this;
  }
  // axis along local z, so a coin faces the camera
  cyl(x, y, z, R, h, bev, c, g = .5, R1 = R) {
    this._i(CYL, mul(this.m, TR(x, y, z)), [R, h / 2, bev, R1], c, g, [0, 0, 0, 0], 0);
    return this;
  }
  // flat textured card facing +z
  card(tex, x, y, z, w, h, o = {}) {
    this.meshes.push({ quad: 1, tex, m: mul(this.m, mul(TR(x, y, z), SC(w, h, 1))), c: o.c || [1, 1, 1], g: o.g ?? .1, d: this.d,
      alpha: (o.alpha ?? 1) * this.alpha, noShadow: o.shadow ? 0 : 1, glow: o.glow || 0, uv: o.uv || [0, 0, 1, 1] });
    return this;
  }
  // free-form mesh: {pos:[x,y,z,u..], nrm:[x,y,z,v..], idx}
  mesh(geo, o = {}) {
    this.meshes.push({ geo, tex: o.tex, m: this.m, c: o.c || [1, 1, 1], g: o.g ?? .2, d: this.d,
      alpha: (o.alpha ?? 1) * this.alpha, noShadow: o.shadow === false ? 1 : 0, glow: o.glow || 0, two: 1, back: o.back, uv:
      o.uv || [0, 0, 1, 1] });
    return this;
  }
}

// ---------- unit geometry ----------
const grid = (rows, cols, wrap = true) => {
  const ix = [];
  for (let r = 0; r < rows - 1; r++) for (let c = 0; c < (wrap ? cols : cols - 1); c++) {
    const a = r * cols + c, b = r * cols + (c + 1) % cols, d = a + cols, e = b + cols;
    ix.push(a, d, b, b, d, e);
  }
  return ix;
};
function sphereGeo(rows = 28, cols = 48) {
  const v = [];
  for (let r = 0; r < rows; r++) {
    const a = Math.PI * r / (rows - 1);
    for (let c = 0; c < cols; c++) {
      const b = 2 * Math.PI * c / cols;
      v.push(Math.sin(a) * Math.cos(b), Math.cos(a), Math.sin(a) * Math.sin(b), 0, 0, 0, 0, 0);
    }
  }
  return { v, ix: grid(rows, cols) };
}
function tubeGeo(body = 44, cap = 8, cols = 28) {
  const v = [], rows = [];
  for (let i = 0; i < cap; i++) rows.push([0, -Math.cos(i / cap * Math.PI / 2)]);
  for (let i = 0; i <= body; i++) rows.push([i / body, 0]);
  for (let i = cap - 1; i >= 0; i--) rows.push([1, Math.cos(i / cap * Math.PI / 2)]);
  for (const [t, nt] of rows) {
    const k = Math.sqrt(Math.max(0, 1 - nt * nt));
    for (let c = 0; c < cols; c++) {
      const b = 2 * Math.PI * c / cols;
      v.push(Math.cos(b) * k, Math.sin(b) * k, nt, t, 0, 0, 0, 0);
    }
  }
  return { v, ix: grid(rows.length, cols) };
}
function boxGeo(q = 7) {
  const v = [], rows = [], cols = [];
  for (let s = 1; s >= -1; s -= 2) for (let i = 0; i <= q; i++) {
    const a = (s > 0 ? i / q : 1 + i / q) * Math.PI / 2;
    rows.push([Math.cos(a), Math.sin(a), s]);
  }
  for (let k = 0; k < 4; k++) for (let i = 0; i <= q; i++) {
    const b = (k + i / q) * Math.PI / 2;
    cols.push([Math.cos(b), Math.sin(b), k === 0 || k === 3 ? 1 : -1, k < 2 ? 1 : -1]);
  }
  for (const [ny, k, sy] of rows) for (const [c, s, sx, sz] of cols) v.push(k * c, ny, k * s, 0, sx, sy, sz, 0);
  const ix = grid(rows.length, cols.length);
  const n = cols.length, L = (rows.length - 1) * n, m = q + 1;
  ix.push(0, m, 2 * m, 0, 2 * m, 3 * m, L, L + m, L + 2 * m, L, L + 2 * m, L + 3 * m);
  return { v, ix };
}
function cylGeo(q = 6, cols = 64) {
  const v = [], rows = [[0, 1, 0, 1]];
  for (let i = 0; i <= q; i++) {
    const a = i / q * Math.PI / 2;
    rows.push([Math.sin(a), Math.cos(a), 1, 1]);
  }
  for (let i = 0; i <= q; i++) {
    const a = i / q * Math.PI / 2;
    rows.push([Math.cos(a), -Math.sin(a), 1, -1]);
  }
  rows.push([0, -1, 0, -1]);
  for (const [nr, nz, sr, sz] of rows) for (let c = 0; c < cols; c++) {
    const b = 2 * Math.PI * c / cols;
    v.push(Math.cos(b), Math.sin(b), nr, nz, sr, sz, 0, 0);
  }
  return { v, ix: grid(rows.length, cols) };
}

function slabGeo(q = 9, m = 5) {
  const v = [], rows = [[0, 1, 0, 1]], cols = [];
  for (let i = 0; i <= m; i++) {
    const a = i / m * Math.PI / 2;
    rows.push([Math.sin(a), Math.cos(a), 1, 1]);
  }
  for (let i = 0; i <= m; i++) {
    const a = i / m * Math.PI / 2;
    rows.push([Math.cos(a), -Math.sin(a), 1, -1]);
  }
  rows.push([0, -1, 0, -1]);
  for (let k = 0; k < 4; k++) for (let i = 0; i <= q; i++) {
    const b = (k + i / q) * Math.PI / 2;
    cols.push([Math.cos(b), Math.sin(b), k === 0 || k === 3 ? 1 : -1, k < 2 ? 1 : -1]);
  }
  for (const [k, nz, sr, sz] of rows) for (const [x, y, sx, sy] of cols) v.push(x, y, k, nz, sr, sz, sx, sy);
  return { v, ix: grid(rows.length, cols.length) };
}

const VS =
  `#version 300 es
precision highp float;
layout(location=0) in vec4 aA; layout(location=1) in vec4 aB;
layout(location=2) in vec4 iM0; layout(location=3) in vec4 iM1; layout(location=4) in vec4 iM2;
layout(location=5) in vec4 iP; layout(location=6) in vec4 iC; layout(location=7) in vec4 iE; layout(location=8) in vec4 iF;
uniform int uType; uniform mat4 uVP; uniform vec4 uDa[110]; uniform vec4 uDb[110]; uniform bool uShadowPass;
out vec3 vW; out vec3 vN; out vec3 vL; out vec2 vUV; flat out vec4 vC; flat out vec4 vE; flat out vec4 vF; flat out float vP;
void main(){
  vec3 p,n; vec2 uv=vec2(0.);
  if(uType==0){ p=aA.xyz*iP.xyz; n=normalize(aA.xyz/iP.xyz); }
  else if(uType==1){ float r=mix(iP.y,iP.z,aA.w); n=vec3(aA.x,aA.z,aA.y); p=vec3(aA.x*r,iP.x*aA.w+aA.z*r,aA.y*r); }
  else if(uType==2){ float th=mix(iP.z,iP.w,aA.w),c=cos(th),s=sin(th),d=iP.w<iP.z?-1.:1.; vec3 rad=vec3(c,s,0.),tn=vec3(-s,c,0.)*d; n=rad*aA.x+vec3(0.,0.,1.)*aA.y+tn*aA.z; if(iP.w-iP.z>6.28) n=normalize(n-tn*aA.z+1e-5*rad); p=rad*iP.x+n*iP.y; }
  else if(uType==3){ n=aA.xyz; p=aB.xyz*(iP.xyz-iP.w)+n*iP.w; }
  else if(uType==4){ float R=aB.y>0.?iP.x:iP.w; n=vec3(aA.xy*aA.z,aA.w); p=vec3(aA.xy*(aB.x*(R-iP.z)+(aB.x>0.?aA.z*iP.z:0.)),aB.y*(iP.y-iP.z)+aA.w*iP.z); }
  else if(uType==5){ float b=iE.x,k=aA.z; n=vec3(aA.xy*k,aA.w); p=vec3(aB.x>0.?aB.zw*(iP.xy-iP.w)+aA.xy*(iP.w-b+b*k):vec2(0.),aB.y*(iP.z-b)+aA.w*b); }
  else { p=aA.xyz; n=aB.xyz; uv=vec2(mix(iE.x,iE.z,aA.w),mix(iE.y,iE.w,aB.w)); }
  vec4 q=vec4(p,1.); vec3 w=vec3(dot(iM0,q),dot(iM1,q),dot(iM2,q));
  vec3 c0=vec3(iM0.x,iM1.x,iM2.x),c1=vec3(iM0.y,iM1.y,iM2.y),c2=vec3(iM0.z,iM1.z,iM2.z);
  vec3 wn=cross(c1,c2)*n.x+cross(c2,c0)*n.y+cross(c0,c1)*n.z;
  int d=int(iF.x+.5);
  if(d>0){ vec4 a=uDa[d],b=uDb[d]; float h=max(w.y-a.y,0.); w.x+=a.w*h*h; w.z+=b.x*h*h; wn.y-=2.*h*(a.w*wn.x+b.x*wn.z);
    float t=b.y*h,c=cos(t),s=sin(t); vec2 r=w.xz-a.xz; w.xz=a.xz+vec2(c*r.x+s*r.y,-s*r.x+c*r.y); wn.xz=vec2(c*wn.x+s*wn.z,-s*wn.x+c*wn.z); }
  vW=w; vN=wn; vL=aA.xyz; vUV=uv; vC=iC; vE=iE; vF=iF; vP=iP.w;
  gl_Position=uVP*vec4(w,1.); if(uShadowPass&&iF.w>.5) gl_Position=vec4(2.,2.,2.,1.);
}`;
const FS_SH =
  `#version 300 es
precision highp float; in vec2 vUV; flat in vec4 vF; uniform float uCut; uniform bool uTexOn; uniform sampler2D uTex; void main(){ float a=vF.z; if(uTexOn) a*=texture(uTex,vUV).a; if(a<uCut) discard; }`;
const FS =
  `#version 300 es
precision highp float; precision highp sampler2DShadow;
in vec3 vW; in vec3 vN; in vec3 vL; in vec2 vUV; flat in vec4 vC; flat in vec4 vE; flat in vec4 vF; flat in float vP;
uniform vec3 uCam,uLA,uLB,uKey,uSky,uGround,uFloor; uniform mat4 uSA,uSB; uniform sampler2DShadow uShA,uShB; uniform float uCut,uBounce,uTexel,uGlow,uFlat,uDomeW; uniform bool uTexOn,uTwo,uFloorOn; uniform sampler2D uTex; uniform vec4 uKG; uniform vec3 uBack; uniform bool uBackOn;
uniform vec4 uRip[4]; uniform vec3 uRipC[4];
out vec4 o;
float sh(sampler2DShadow s, mat4 m, vec3 p){ vec4 q=m*vec4(p,1.); vec3 c=q.xyz*.5+.5; if(any(lessThan(c.xy,vec2(0.)))||any(greaterThan(c.xy,vec2(1.)))||c.z>1.) return 1.; float r=0.; for(int i=0;i<4;i++){ vec2 k=vec2(float(i&1),float(i>>1))*2.-1.; r+=texture(s,vec3(c.xy+k*uTexel*.75,c.z-.0006)); } return r*.25; }
vec3 env(vec3 r){ vec3 sky=mix(vec3(.62),vec3(.95),smoothstep(-.1,.9,r.y)); vec3 c=mix(uGround*.75,sky,smoothstep(-.12,.16,r.y));
  vec3 z=normalize(vec3(-.52,.62,.60)),x=normalize(cross(vec3(0.,1.,0.),z)),y=cross(z,x); float d=dot(r,z); vec2 q=vec2(dot(r,x),dot(r,y))/max(d,1e-3); float b=(d>0.?1.:0.)*smoothstep(.40,.30,abs(q.x))*smoothstep(.52,.42,abs(q.y)); c+=b*3.2;
  vec3 z2=normalize(vec3(.92,.34,.18)),x2=normalize(cross(vec3(0.,1.,0.),z2)),y2=cross(z2,x2); float d2=dot(r,z2); vec2 q2=vec2(dot(r,x2),dot(r,y2))/max(d2,1e-3); c+=(d2>0.?1.:0.)*smoothstep(.22,.12,abs(q2.x))*smoothstep(1.1,.9,abs(q2.y))*1.3; return c; }
void main(){
  float al=vF.z; vec3 N=normalize(vN), V=normalize(uCam-vW), alb=vC.rgb; float g=vC.a;
  if(uTexOn){ vec4 t=texture(uTex,vUV); al*=t.a; if(al<uCut) discard; if(uBackOn&&dot(N,V)<0.) alb*=uBack; else alb*=t.a>0.?t.rgb/t.a:t.rgb; }
  else if(al<uCut) discard;
  if(uTwo&&dot(N,V)<0.) N=-N;
  if(uFloorOn){ vec3 col=uFloor; for(int i=0;i<4;i++){ if(uRip[i].w>0.){ float d=length(vW.xz-uRip[i].xy); col=mix(col,uRipC[i],1.-smoothstep(uRip[i].z-.03,uRip[i].z+.03,d)); } }
    vec3 P=vW+vec3(0.,.012,0.); float l=uKG.x*sh(uShA,uSA,P)+uKG.y*sh(uShB,uSB,P)*uDomeW+uKG.z; o=vec4(col*mix(1.,l,uKG.w),1.); return; }
  if(vF.y>.5){ // eyeball
    vec3 n=normalize(vL), L=vec3(vE.x,vE.y,sqrt(max(.05,1.-vE.x*vE.x-vE.y*vE.y))); float a=acos(clamp(dot(n,normalize(L)),-1.,1.)); float w=fwidth(a)*.75+1e-4; vec3 lid=vC.rgb; alb=vec3(.93,.94,.96); g=1.; if(vF.y>1.5){ alb=mix(vec3(.86,.05,.04),vec3(.80,.83,.87),smoothstep(vP*1.75-w,vP*1.75+w,a)); alb=mix(alb,vec3(.95,.30,.18),(1.-smoothstep(vP*1.42-w,vP*1.42+w,a))*.8); }
    alb=mix(vec3(.012,.012,.016),alb,smoothstep(vP-w,vP+w,a)); vec3 H=normalize(normalize(L)+vec3(-.30,.34,.0)); float h=acos(clamp(dot(n,H),-1.,1.)); float hi=1.-smoothstep(vP*.30-w,vP*.30+w,h); vec3 H2=normalize(normalize(L)+vec3(.26,-.26,.0)); float h2=acos(clamp(dot(n,H2),-1.,1.)); hi=max(hi,.55*(1.-smoothstep(vP*.15-w,vP*.15+w,h2)));
    float top=n.y+vC.a*n.x*.9-mix(1.35,-.98,vE.z), bt=-n.y-mix(1.35,-.98,vE.w); float k=max(top,bt); float fw=fwidth(k)+1e-4; float L0=smoothstep(-fw,fw,k); float edge=smoothstep(-.10-fw,-.10+fw,k)*(1.-L0);
    alb=mix(alb*(1.-.35*edge),lid,L0); g=mix(1.,.5,L0); hi*=1.-L0; 
    if(hi>0.){ alb=mix(alb,vec3(1.),hi); }
    float vA0=sh(uShA,uSA,vW+N*.03); vec3 c0=alb*(uKey*max(dot(N,uLA),0.)*vA0+uSky*max(dot(N,uLB),0.)*2.*sh(uShB,uSB,vW+N*.03)+uGround*uBounce*(.5-.5*N.y)+.10); c0=mix(c0,vec3(1.05),hi*.9); vec3 R0=reflect(-V,N); float F0=.04+.5*pow(1.-max(dot(N,V),0.),5.); c0+=env(R0)*F0*g*.8; o=vec4(mix(c0,alb,uFlat),1.); return; }
  vec3 P=vW+N*.03; float vA=sh(uShA,uSA,P), vB=sh(uShB,uSB,P); float nA=max(dot(N,uLA),0.), nB=max(dot(N,uLB),0.);
  vec3 E0=uKey*nA*vA+uSky*nB*2.*vB+uGround*uBounce*(.5-.5*N.y)+.05; float lum=dot(E0,vec3(.3,.5,.2)); vec3 deep=alb*alb/max(max(alb.r,alb.g),max(alb.b,.02)); vec3 c=mix(deep,alb,smoothstep(0.,.95,lum))*E0;
  vec3 Hh=normalize(uLA+V); float rough=mix(.62,.16,g); float a2=rough*rough*rough*rough; float nh=max(dot(N,Hh),0.); float D=a2/(3.14159*pow(nh*nh*(a2-1.)+1.,2.)); float nv=max(dot(N,V),0.); float F=.04+.96*pow(1.-nv,5.);
  c+=uKey*D*.04*nA*vA*(.25+.75*g)*.55; c+=env(reflect(-V,N))*F*(.18+.82*g)*(.35+.65*vB)*.75;
  c=mix(c,alb,max(uFlat,uGlow)); o=vec4(c,1.);
}`;
const VQ =
  `#version 300 es
out vec2 uv; void main(){ vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1)*2.; uv=p; gl_Position=vec4(p*2.-1.,0.,1.); }`;
const FA =
  `#version 300 es
precision highp float; in vec2 uv; uniform sampler2D uT; uniform float uW; out vec4 o; void main(){ o=vec4(texture(uT,uv).rgb*uW,1.); }`;
const FC =
  `#version 300 es
precision highp float; in vec2 uv; uniform sampler2D uT,uO; uniform float uVig,uFade; uniform vec3 uFadeC; out vec4 o;
float h(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
void main(){ vec3 c=texture(uT,uv).rgb; vec2 q=uv-vec2(.5,.54); q.x*=1.45; c*=1.+uVig*(.045-.20*dot(q,q)); vec3 x=max(c-.86,0.); c=min(c,.86)+.14*(1.-exp(-x/.14)); c=mix(c,uFadeC,uFade);
  c=mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c)); vec4 t=texture(uO,vec2(uv.x,1.-uv.y)); c=t.rgb+c*(1.-t.a); o=vec4(c+(h(gl_FragCoord.xy)-.5)/255.,1.); }`;

const halton = (i, b) => {
  let f = 1, r = 0;
  while (i > 0) {
    f /= b;
    r += f * (i % b);
    i = Math.floor(i / b);
  }
  return r;
};
const m4mul = (a, b) => {
  const o = new Float32Array(16);
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] +
    a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3];
  return o;
};
const norm = v => {
  const n = Math.hypot(...v) || 1;
  return v.map(x => x / n);
}, cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dot =
  (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const look = (e, t, up = [0, 1, 0]) => {
  const z = norm([e[0] - t[0], e[1] - t[1], e[2] - t[2]]), x = norm(cross(up, z)), y = cross(z, x);
  return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, e), -dot(y, e), -dot(z, e), 1];
};
export const persp = (fov, asp, n, f, jx = 0, jy = 0) => {
  const t = 1 / Math.tan(fov / 2);
  return [t / asp, 0, 0, 0, 0, t, 0, 0, jx, jy, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0];
};
const ortho = (r, n, f) => [1 / r, 0, 0, 0, 0, 1 / r, 0, 0, 0, 0, -2 / (f - n), 0, 0, 0, -(f + n) / (f - n), 1];

export class Engine {
  constructor(cv, W, H) {
    const gl = this.gl = cv.getContext('webgl2', { antialias: false, preserveDrawingBuffer: true, alpha: false });
    this.W = W;
    this.H = H;
    cv.width = W;
    cv.height = H;
    if (!gl) throw new Error('WebGL2 is not available');
    gl.getExtension('EXT_color_buffer_float');
    gl.getExtension('EXT_float_blend');
    this.an = gl.getExtension('EXT_texture_filter_anisotropic');
    const prog = (v, f) => {
      const p = gl.createProgram();
      for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) {
        const h = gl.createShader(t);
        gl.shaderSource(h, s);
        gl.compileShader(h);
        if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h));
        gl.attachShader(p, h);
      }
      gl.linkProgram(p);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
      const u = {};
      const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
      for (let i = 0; i < n; i++) {
        const a = gl.getActiveUniform(p, i).name.replace(/\[0\]$/, '');
        u[a] = gl.getUniformLocation(p, a);
      }
      return { p, u };
    };
    this.pm = prog(VS, FS);
    this.ps = prog(VS, FS_SH);
    this.pa = prog(VQ, FA);
    this.pc = prog(VQ, FC);
    this.inst = gl.createBuffer();
    this.prims = [sphereGeo(), tubeGeo(), tubeGeo(64), boxGeo(), cylGeo(), slabGeo()].map(g => this._vao(g.v, g.ix));
    this.quad = this._vao([-.5, -.5, 0, 0, 0, 0, 1, 1, .5, -.5, 0, 1, 0, 0, 1, 1, .5, .5, 0, 1, 0, 0, 1, 0, -.5, .5, 0, 0, 0, 0,
      1, 0], [0, 1, 2, 0, 2, 3]);
    this.floor = this._vao([-90, 0, -90, 0, 0, 1, 0, 0, 90, 0, -90, 1, 0, 1, 0, 0, 90, 0, 90, 1, 0, 1, 0, 1, -90, 0, 90, 0, 0, 1,
      0, 1], [0, 1, 2, 0, 2, 3]);
    this.dyn = this._vao([0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0], true);
    const T = (w, h, i, f, t, fl) => {
      const x = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, x);
      gl.texImage2D(gl.TEXTURE_2D, 0, i, w, h, 0, f, t, null);
      for (const p of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, p, fl);
      for (const p of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, p, gl.CLAMP_TO_EDGE);
      return x;
    };
    this.SM = 2048;
    this.sh = [0, 1].map(() => {
      const t = T(this.SM, this.SM, gl.DEPTH_COMPONENT32F, gl.DEPTH_COMPONENT, gl.FLOAT, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL);
      const f = gl.createFramebuffer();
      gl.bindFramebuffer(gl.FRAMEBUFFER, f);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, t, 0);
      gl.drawBuffers([gl.NONE]);
      return { t, f };
    });
    this.col = T(W, H, gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT, gl.NEAREST);
    this.fb = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.col, 0);
    const rb = gl.createRenderbuffer();
    gl.bindRenderbuffer(gl.RENDERBUFFER, rb);
    gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT32F, W, H);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rb);
    this.acc = T(W, H, gl.RGBA32F, gl.RGBA, gl.FLOAT, gl.NEAREST);
    this.fa = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.fa);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.acc, 0);
    this.ov = T(W, H, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, gl.LINEAR);
    this.empty = gl.createVertexArray();
    this.tx = new Map();
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw new Error('framebuffer');
  }
  _vao(v, ix, dynamic) {
    const gl = this.gl, a = gl.createVertexArray();
    gl.bindVertexArray(a);
    const b = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, b);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), dynamic ? gl.DYNAMIC_DRAW : gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 32, 0);
    gl.enableVertexAttribArray(1);
    gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 32, 16);
    const e = gl.createBuffer();
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, e);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint32Array(ix), dynamic ? gl.DYNAMIC_DRAW : gl.STATIC_DRAW);
    gl.bindBuffer(gl.ARRAY_BUFFER, this.inst);
    for (let i = 0; i < 7; i++) {
      gl.enableVertexAttribArray(2 + i);
      gl.vertexAttribPointer(2 + i, 4, gl.FLOAT, false, STRIDE * 4, i * 16);
      gl.vertexAttribDivisor(2 + i, 1);
    }
    gl.bindVertexArray(null);
    return { a, n: ix.length, b, e };
  }
  // canvas texture, redrawn only when its key changes
  tex(name, w, h, key, draw) {
    const gl = this.gl;
    let t = this.tx.get(name);
    if (!t) {
      t = { c: new OffscreenCanvas(w, h), t: gl.createTexture(), key: null };
      this.tx.set(name, t);
    }
    if (t.key === key) return t;
    const g = t.c.getContext('2d');
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, w, h);
    draw(g, w, h);
    t.key = key;
    gl.bindTexture(gl.TEXTURE_2D, t.t);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.SRGB8_ALPHA8, gl.RGBA, gl.UNSIGNED_BYTE, t.c);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    for (const p of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, p, gl.CLAMP_TO_EDGE);
    if (this.an) gl.texParameterf(gl.TEXTURE_2D, this.an.TEXTURE_MAX_ANISOTROPY_EXT, 8);
    return t;
  }
  _draw(P, D, vp, shadow, cut) {
    const gl = this.gl, u = P.u;
    gl.useProgram(P.p);
    gl.uniformMatrix4fv(u.uVP, false, vp);
    gl.uniform1i(u.uShadowPass, shadow ? 1 : 0);
    gl.uniform1f(u.uCut, cut);
    gl.uniform4fv(u.uDa, D._da);
    gl.uniform4fv(u.uDb, D._db);
    gl.uniform1i(u.uTexOn, 0);
    if (!shadow) {
      gl.uniform1i(u.uTwo, 0);
      gl.uniform1f(u.uGlow, 0);
      gl.uniform1i(u.uFloorOn, 0);
      gl.uniform1i(u.uBackOn, 0);
    }
    let off = 0;
    gl.bindBuffer(gl.ARRAY_BUFFER, this.inst);
    const at = o => {
      gl.bindBuffer(gl.ARRAY_BUFFER, this.inst);
      for (let i = 0; i < 7; i++) gl.vertexAttribPointer(2 + i, 4, gl.FLOAT, false, STRIDE * 4, o * STRIDE * 4 + i * 16);
    };
    for (let t = 0; t < 6; t++) {
      const n = D._n[t];
      if (n) {
        gl.bindVertexArray(this.prims[t].a);
        at(off);
        gl.uniform1i(u.uType, t);
        gl.drawElementsInstanced(gl.TRIANGLES, this.prims[t].n, gl.UNSIGNED_INT, 0, n);
      }
      off += n;
    }
    gl.uniform1i(u.uType, MESH);
    gl.activeTexture(gl.TEXTURE2);
    for (const m of D.meshes) {
      if (shadow && m.noShadow) {
        off++;
        continue;
      }
      const v = m.quad ? this.quad : this.dyn;
      gl.bindVertexArray(v.a);
      if (m.geo) {
        gl.bindBuffer(gl.ARRAY_BUFFER, v.b);
        gl.bufferData(gl.ARRAY_BUFFER, m.geo.v, gl.DYNAMIC_DRAW);
        gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, m.geo.ix, gl.DYNAMIC_DRAW);
      }
      at(off);
      gl.uniform1i(u.uTexOn, m.tex ? 1 : 0);
      if (m.tex) {
        gl.bindTexture(gl.TEXTURE_2D, m.tex.t);
        gl.uniform1i(u.uTex, 2);
      }
      if (!shadow) {
        gl.uniform1i(u.uTwo, m.two ? 1 : 0);
        gl.uniform1f(u.uGlow, m.glow);
        gl.uniform1i(u.uBackOn, m.back ? 1 : 0);
        if (m.back) gl.uniform3fv(u.uBack, m.back);
      }
      gl.drawElementsInstanced(gl.TRIANGLES, m.geo ? m.geo.ix.length : v.n, gl.UNSIGNED_INT, 0, 1);
      off++;
    }
  }
  // scene(t) -> { D, cam:{eye,at,fov,ap}, floor, ground, light:{az,el}, focus:[x,y,z], radius, ripples, flat, vig, fade, fadeC }
  render(scene, t, { passes = 32, dt = 1 / 30, shutter = .5, overlay } = {}) {
    const gl = this.gl, W = this.W, H = this.H;
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.fa);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    let s, meanY = 0;
    const dome = [];
    for (let i = 0; i < passes; i++) {
      const u1 = (i + .5) / passes, ph = 2 * Math.PI * ((i * .61803398875) % 1), y = Math.sqrt(1 - .94 * u1), r =
        Math.sqrt(1 - y * y);
      dome.push([r * Math.cos(ph), y, r * Math.sin(ph)]);
      meanY += y;
    }
    meanY /= passes;
    for (let i = 0; i < passes; i++) {
      const jt = shutter ? ((((i * .7548776662) % 1) - .5) * shutter * dt) : 0;
      s = scene(t + jt);
      const D = s.D;
      let n = D.meshes.length;
      D._n = D.l.map(a => a.length / STRIDE);
      D._n.forEach(k => n += k);
      const buf = new Float32Array((n + 1) * STRIDE);
      let o = 0;
      for (const a of D.l) {
        buf.set(a, o);
        o += a.length;
      }
      for (const m of D.meshes) {
        buf.set(m.m, o);
        buf.set([0, 0, 0, 0, ...m.c, m.g, ...m.uv, m.d, 0, m.alpha, m.noShadow], o + 12);
        o += STRIDE;
      }
      buf.set([...I(), 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 0, 0, 1, 1], o);
      gl.bindBuffer(gl.ARRAY_BUFFER, this.inst);
      gl.bufferData(gl.ARRAY_BUFFER, buf, gl.DYNAMIC_DRAW);
      D._da = new Float32Array(440);
      D._db = new Float32Array(440);
      D.defs.slice(0, 110).forEach((d, k) => {
        D._da.set(d.slice(0, 4), k * 4);
        D._db.set(d.slice(4), k * 4);
      });
      if (D.defs.length > 110) throw new Error('too many deformers: ' + D.defs.length);
      // key light: a wide soft box, sampled at one point per pass
      const az = (s.light?.az ?? -.72), el = (s.light?.el ?? .92), sz = s.light?.size ?? .16;
      const kr = Math.sqrt((i + .5) / passes) * sz, ka = 2 * Math.PI * ((i * .38196601125) % 1);
      let L = [Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)];
      const lx = norm(cross([0, 1, 0], L)), ly = cross(L, lx);
      L = norm([0, 1, 2].map(k => L[k] + lx[k] * kr * Math.cos(ka) + ly[k] * kr * Math.sin(ka)));
      const LB = dome[(i * 7) % passes] || dome[i];
      const foc = s.focus || [0, 2.5, 0], rad = s.radius || 9;
      const cut = ((i * .5698402910 + .5 / passes) % 1) * .998 + .001;
      const mats = [];
      gl.enable(gl.DEPTH_TEST);
      gl.disable(gl.BLEND);
      gl.enable(gl.POLYGON_OFFSET_FILL);
      gl.polygonOffset(1.5, 3);
      [L, LB].forEach((d, k) => {
        const e = [0, 1, 2].map(j => foc[j] + d[j] * rad * 2.2);
        const m = m4mul(ortho(rad, .1, rad * 4.4), look(e, foc, Math.abs(d[1]) > .98 ? [0, 0, 1] : [0, 1, 0]));
        mats.push(m);
        gl.bindFramebuffer(gl.FRAMEBUFFER, this.sh[k].f);
        gl.viewport(0, 0, this.SM, this.SM);
        gl.clear(gl.DEPTH_BUFFER_BIT);
        this._draw(this.ps, D, m, true, cut);
      });
      gl.disable(gl.POLYGON_OFFSET_FILL);
      // camera with sub-pixel and lens jitter
      const c = s.cam, jx = (halton(i + 1, 2) - .5) * 1.25, jy = (halton(i + 1, 3) - .5) * 1.25, ap = c.ap ?? .10;
      const la = 2 * Math.PI * halton(i + 1, 5), lr = Math.sqrt(halton(i + 1, 7)) * ap;
      const f = norm([0, 1, 2].map(k => c.at[k] - c.eye[k])), rt = norm(cross(f, [0, 1, 0])), up = cross(rt, f);
      const eye = [0, 1, 2].map(k => c.eye[k] + rt[k] * lr * Math.cos(la) + up[k] * lr * Math.sin(la));
      const fd = c.fd ?? Math.hypot(...[0, 1, 2].map(k => c.at[k] - c.eye[k]));
      const at = [0, 1, 2].map(k => c.eye[k] + f[k] * fd);
      const rollUp = c.roll ? [0, 1, 2].map(k => up[k] * Math.cos(c.roll) + rt[k] * Math.sin(c.roll)) : [0, 1, 0];
      const vp = m4mul(persp(c.fov, W / H, .5, 260, jx * 2 / W, jy * 2 / H), look(eye, at, rollUp));
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb);
      gl.viewport(0, 0, W, H);
      const g = s.floor;
      gl.clearColor(g[0], g[1], g[2], 1);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.useProgram(this.pm.p);
      const u = this.pm.u;
      gl.uniform3fv(u.uCam, eye);
      gl.uniform3fv(u.uLA, L);
      gl.uniform3fv(u.uLB, LB);
      const K = s.key ?? 1.02, Sk = s.sky ?? .60;
      gl.uniform3fv(u.uKey, (s.keyC || [1, .985, .96]).map(v => v * K));
      gl.uniform3fv(u.uSky, (s.skyC || [.96, .985, 1]).map(v => v * Sk));
      gl.uniform3fv(u.uGround, s.bounceC || g);
      gl.uniform3fv(u.uFloor, g);
      gl.uniform1f(u.uBounce, s.bounce ?? .42);
      gl.uniform1f(u.uTexel, 1 / this.SM);
      gl.uniform1f(u.uFlat, s.flat || 0);
      gl.uniform1f(u.uDomeW, LB[1] / meanY);
      gl.uniform4f(u.uKG, .40, .46, .14, s.shadow ?? 1);
      gl.uniformMatrix4fv(u.uSA, false, mats[0]);
      gl.uniformMatrix4fv(u.uSB, false, mats[1]);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, this.sh[0].t);
      gl.uniform1i(u.uShA, 0);
      gl.activeTexture(gl.TEXTURE1);
      gl.bindTexture(gl.TEXTURE_2D, this.sh[1].t);
      gl.uniform1i(u.uShB, 1);
      gl.uniform1i(u.uTex, 2);
      const rp = s.ripples || [];
      const ra = new Float32Array(16), rc = new Float32Array(12);
      rp.slice(0, 4).forEach((r, k) => {
        ra.set([r.x, r.z, r.r, 1], k * 4);
        rc.set(r.c, k * 3);
      });
      gl.uniform4fv(u.uRip, ra);
      gl.uniform3fv(u.uRipC, rc);
      this._draw(this.pm, D, vp, false, cut);
      if (!s.noFloor) {
        gl.bindVertexArray(this.floor.a);
        gl.bindBuffer(gl.ARRAY_BUFFER, this.inst);
        for (let k = 0; k < 7; k++) gl.vertexAttribPointer(2 + k, 4, gl.FLOAT, false, STRIDE * 4, n * STRIDE * 4 + k * 16);
        gl.uniform1i(u.uTexOn, 0);
        gl.uniform1i(u.uTwo, 0);
        gl.uniform1i(u.uFloorOn, 1);
        gl.uniform1i(u.uType, MESH);
        gl.drawElementsInstanced(gl.TRIANGLES, this.floor.n, gl.UNSIGNED_INT, 0, 1);
      }
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.fa);
      gl.disable(gl.DEPTH_TEST);
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE);
      gl.useProgram(this.pa.p);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, this.col);
      gl.uniform1i(this.pa.u.uT, 0);
      gl.uniform1f(this.pa.u.uW, 1 / passes);
      gl.bindVertexArray(this.empty);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    gl.disable(gl.BLEND);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.viewport(0, 0, W, H);
    gl.useProgram(this.pc.p);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, this.acc);
    gl.uniform1i(this.pc.u.uT, 0);
    gl.activeTexture(gl.TEXTURE1);
    gl.bindTexture(gl.TEXTURE_2D, this.ov);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    if (overlay) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, overlay);
    else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, W, H, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(W * H * 4));
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.uniform1i(this.pc.u.uO, 1);
    gl.uniform1f(this.pc.u.uVig, s.vig ?? 1);
    gl.uniform1f(this.pc.u.uFade, s.fade || 0);
    gl.uniform3fv(this.pc.u.uFadeC, s.fadeC || [1, 1, 1]);
    gl.bindVertexArray(this.empty);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
}
