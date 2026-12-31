// 3D poster ring for "Pick their adventure" (tools/three-ui/README.md). Extra only: the list below always works.
// 3D poster ring for "Pick their adventure" (Three.js). The list below stays for everyone; this is extra.
import * as THREE from "three";
const stage = document.getElementById("stage"), canvas = document.getElementById("c3d");
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
const T = [...document.querySelectorAll("#list .adv")].map((r) => [r.dataset.title, r.dataset.img]);
let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true }); } catch (e) { document.body.classList.add("no3d"); }
if (renderer) {
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 1, 0.1, 100);
  const ring = new THREE.Group(); scene.add(ring);
  const N = T.length, R = 2.3, step = Math.PI * 2 / N, loader = new THREE.TextureLoader();
  const geo = new THREE.PlaneGeometry(1.5, 2);
  const cards = T.map(([t, f], i) => {
    const tex = loader.load("img/" + f, () => draw()); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, transparent: true }));
    m.userData = { i };
    ring.add(m); return m; });
  // soft floating sparkles
  const pg = new THREE.BufferGeometry(), P = 90, pos = new Float32Array(P * 3);
  for (let i = 0; i < P; i++) { pos[i*3] = (Math.random() - .5) * 9; pos[i*3+1] = (Math.random() - .5) * 4.5; pos[i*3+2] = (Math.random() - .5) * 6; }
  pg.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  const sparks = new THREE.Points(pg, new THREE.PointsMaterial({ color: 0xe8b84a, size: 0.05, transparent: true, opacity: .8 }));
  scene.add(sparks);
  let tiltX = 0, tiltY = 0, tx = 0, ty = 0, target = 0, angle = 0, idx = 0, visible = true, last = performance.now(), idle = 0;
  const capt = document.getElementById("capt");
  function setIdx(n) { idx = ((n % N) + N) % N; target = -Math.round(target / step - (n - Math.round(-target / step))) * step; }
  function go(d) { target -= d * step; idx = ((Math.round(-target / step) % N) + N) % N; capt.textContent = T[idx][0]; idle = 0; draw(); }
  capt.textContent = T[0][0];
  document.getElementById("rprev").onclick = () => go(-1);
  document.getElementById("rnext").onclick = () => go(1);
  // swipe / drag
  let sx = null, sa = 0;
  stage.addEventListener("pointerdown", (e) => { if (e.target.closest("button,a")) return; sx = e.clientX; sa = target; });
  stage.addEventListener("pointermove", (e) => { const b = canvas.getBoundingClientRect();
    tx = ((e.clientY - b.top) / b.height - .5) * 0.22; ty = ((e.clientX - b.left) / b.width - .5) * 0.3; });
  stage.addEventListener("pointerleave", () => { tx = ty = 0; });
  addEventListener("pointermove", (e) => { if (sx === null) return; target = sa + (e.clientX - sx) / stage.clientWidth * 2.2; draw(); });
  addEventListener("pointerup", (e) => { if (sx === null) return; const moved = Math.abs(e.clientX - sx) > 8; sx = null;
    target = Math.round(target / step) * step; idx = ((Math.round(-target / step) % N) + N) % N; capt.textContent = T[idx][0]; idle = 0;
    if (!moved) { // tap: jump to that adventure in the list
      const rows = document.querySelectorAll("#list .adv"); rows[idx] && rows[idx].scrollIntoView({ behavior: still ? "auto" : "smooth", block: "center" }); }
    draw(); });
  document.getElementById("capgo").onclick = (e) => { e.preventDefault(); const rows = document.querySelectorAll("#list .adv");
    rows[idx] && rows[idx].scrollIntoView({ behavior: still ? "auto" : "smooth", block: "center" }); };
  function size() { const w = canvas.clientWidth, h = canvas.clientHeight;
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.setSize(w, h, false);
    camera.aspect = w / h; camera.position.set(0, 0.1, w / h < 1.3 ? 6.6 : 4.4); camera.lookAt(0, 0, -0.6); camera.updateProjectionMatrix(); draw(); }
  addEventListener("resize", size);
  new IntersectionObserver((es) => { visible = es[0].isIntersecting; if (visible) { last = performance.now(); loop(); } }).observe(stage);
  function render() {
    cards.forEach((m) => { const w = m.userData.i * step + angle, front = Math.cos(w);
      // cover-flow ring: each poster sits on the circle but turns mostly toward the viewer, so its picture is never seen from behind
      m.position.set(Math.sin(w) * R, 0, Math.cos(w) * R - R); m.rotation.y = Math.sin(w) * 0.55;
      m.renderOrder = Math.round(front * 10); m.visible = front > -0.2;
      if (front > 0.95) { m.rotation.x = tiltX; m.rotation.y += tiltY; m.position.z += 0.25; } else m.rotation.x = 0;
      m.material.opacity = Math.min(1, 0.25 + 0.75 * Math.max(0, front) * 1.15); m.scale.setScalar(0.78 + 0.26 * Math.max(0, front)); });
    renderer.render(scene, camera); }
  function draw() { if (still) { angle = target; render(); } }
  let raf = 0;
  function loop() { cancelAnimationFrame(raf); if (!visible || still) { render(); return; }
    const now = performance.now(), dt = Math.min(.05, (now - last) / 1000); last = now; idle += dt;
    if (idle > 4 && sx === null) go(1);                 // turn to the next poster every few seconds when nobody touches it
    angle += (target - angle) * (1 - Math.exp(-dt * 4));
    tiltX += (tx - tiltX) * (1 - Math.exp(-dt * 6)); tiltY += (ty - tiltY) * (1 - Math.exp(-dt * 6));  // gentle easing toward the chosen poster
    sparks.rotation.y += dt * 0.03; sparks.position.y = Math.sin(now / 3000) * 0.08;
    render(); raf = requestAnimationFrame(loop); }
  size(); loop();
}
