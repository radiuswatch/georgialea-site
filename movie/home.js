// Movie home page: player, order buttons and calm GSAP motion (tools/gsap/README.md).
// Share button (Joseph, 2026-12-31): saved to the Home Screen the page has no address bar, so people need a way to share it.
document.addEventListener('click', async (e) => {
  if (!e.target.closest('[data-share]')) return;
  const url = 'https://doglovers.space/movie/', t = document.getElementById('toast');
  const say = (m) => { t.textContent = m; t.classList.add('on'); setTimeout(() => t.classList.remove('on'), 2600); };
  try {
    if (navigator.share) { await navigator.share({ title: 'Emma and Bailey Movie', text: 'Your child can star in their own Emma and Bailey movie. Free preview first.', url }); return; }
    await navigator.clipboard.writeText(url); say('Link copied. Paste it in a text or post.');
  } catch (err) { if (err && err.name === 'AbortError') return; prompt('Copy this link:', url); }
});
// "Watch a scene" opens the clip in a simple player; the order buttons open the existing 4-step form (movie.js) through its hidden .card.
document.addEventListener('click', (e) => {
  const w = e.target.closest('.watch'); const P = document.getElementById('player'), V = document.getElementById('pv');
  if (w) { V.src = w.dataset.v; P.classList.add('on'); V.play().catch(() => {}); return; }
  const o = e.target.closest('[data-open]');
  if (o) { e.preventDefault(); const c = document.querySelector('.cards-hidden .card[data-adv="' + o.dataset.open + '"]'); if (c) c.click(); }
});
document.getElementById('pclose').onclick = () => { const V = document.getElementById('pv'); V.pause(); document.getElementById('player').classList.remove('on'); };
if (matchMedia('(prefers-reduced-motion: reduce)').matches) { const h = document.querySelector('.film video'); if (h) { h.removeAttribute('autoplay'); h.pause(); h.controls = true; } }
// Calm motion (GSAP). Nothing moves for people who turned motion off; without the script the page shows normally.
if (window.gsap) {
  gsap.registerPlugin(ScrollTrigger);
  const mm = gsap.matchMedia();
  mm.add({ ok: "(prefers-reduced-motion: no-preference)", wide: "(min-width: 900px)" }, (ctx) => {
    if (!ctx.conditions.ok) return;
    const E = "power2.out";
    // Opening: the film settles in, then the title, words and button follow.
    gsap.timeline({ defaults: { ease: E } })
      .from(".film video", { scale: 1.08, autoAlpha: 0, duration: 1.4 })
      .from(".open .title .w", { y: 28, autoAlpha: 0, duration: 0.9, stagger: 0.18 }, "-=0.8")
      .from(".open p, .open .hb, .open small", { y: 18, autoAlpha: 0, duration: 0.7, stagger: 0.12 }, "-=0.5");
    // The film drifts a little slower than the page as you scroll past it.
    gsap.to(".film video", { yPercent: ctx.conditions.wide ? 10 : 6, ease: "none",
      scrollTrigger: { trigger: ".film", start: "top top", end: "bottom top", scrub: 1 } });
    // Section titles and their first line rise in once.
    gsap.utils.toArray("section h2, section .lede").filter((el) => !el.closest(".next")).forEach((el) => gsap.from(el, { y: 26, autoAlpha: 0, duration: 0.8, ease: E,
      scrollTrigger: { trigger: el, start: "top 88%", once: true } }));
    // Each adventure: the picture glides in from its side, the words follow.
    gsap.utils.toArray(".adv").forEach((row, i) => {
      const side = (ctx.conditions.wide && i % 2) ? 60 : -60;
      gsap.timeline({ defaults: { ease: E }, scrollTrigger: { trigger: row, start: "top 85%", once: true } })
        .from(row.querySelector(".pic"), { x: side, autoAlpha: 0, duration: 0.9 })
        .from(row.querySelectorAll("h3, p, .row"), { y: 20, autoAlpha: 0, duration: 0.7, stagger: 0.12 }, "-=0.55");
    });
    // Cartoon and Real slide in from opposite sides.
    gsap.from(".pair figure", { x: (i) => i ? 50 : -50, autoAlpha: 0, duration: 0.9, ease: E,
      scrollTrigger: { trigger: ".pair", start: "top 85%", once: true } });
    // Steps, gifts and questions come in one after another.
    ["ol.steps li", ".gft > div", "main details"].forEach((sel) => { gsap.set(sel, { y: 22, autoAlpha: 0 });
      ScrollTrigger.batch(sel, { start: "top 90%", once: true,
        onEnter: (els) => gsap.to(els, { y: 0, autoAlpha: 1, duration: 0.7, stagger: 0.14, ease: E }) }); });
    gsap.from(".safe", { y: 30, autoAlpha: 0, duration: 0.9, ease: E, scrollTrigger: { trigger: ".safe", start: "top 88%", once: true } });
    gsap.timeline({ defaults: { ease: E }, scrollTrigger: { trigger: ".next", start: "top 80%", once: true } })
      .from(".next img", { scale: 0.94, autoAlpha: 0, duration: 1 })
      .from(".next .title, .next p, .next .hb", { y: 20, autoAlpha: 0, duration: 0.7, stagger: 0.12 }, "-=0.6");
  });
}
