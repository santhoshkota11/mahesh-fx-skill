/* SMC series kit: shared defs, glass characters, one-word captions, grade + motion helpers. Load after motion-kit.js. */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  // ---- shared SVG defs ----
  const defs = `<svg width="0" height="0" style="position:absolute"><defs>
    <radialGradient id="gHead" cx=".46" cy=".40" r=".62"><stop offset="0" stop-color="#0b0b0e"/><stop offset=".66" stop-color="#17171b"/><stop offset=".86" stop-color="#5e5e66"/><stop offset="1" stop-color="#e6e6ec"/></radialGradient>
    <radialGradient id="gBody" cx=".5" cy="0" r="1"><stop offset="0" stop-color="#e9e9ee"/><stop offset=".09" stop-color="#77777f"/><stop offset=".26" stop-color="#202025"/><stop offset=".6" stop-color="#09090b"/></radialGradient>
    <linearGradient id="gFade" x1="0" y1="0" x2="0" y2="1"><stop offset=".55" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
    <mask id="mFade" maskContentUnits="objectBoundingBox"><rect width="1" height="1" fill="url(#gFade)"/></mask>
    <radialGradient id="gArm" cx=".5" cy=".2" r=".9"><stop offset="0" stop-color="#d9d9de"/><stop offset=".35" stop-color="#3a3a40"/><stop offset="1" stop-color="#0b0b0d"/></radialGradient>
    <filter id="fGlow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <path id="star" d="M0,-30 C2.2,-5 5,-2.2 30,0 C5,2.2 2.2,5 0,30 C-2.2,5 -5,2.2 -30,0 C-5,-2.2 -2.2,-5 0,-30Z"/>
  </defs></svg>`;
  document.getElementById("film").insertAdjacentHTML("afterbegin", defs);

  // ---- glass person (sphere head with bright rim, dome shoulders lit from the top) ----
  window.person = function (face, opts = {}) {
    const f = face ? `<g class="face">
      <g class="eyes"><circle cx="212" cy="164" r="7.5" fill="#fff"/><circle cx="288" cy="164" r="7.5" fill="#fff"/></g>
      <path class="brow" d="M196 148 L222 138 M302 138 L328 148" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity="0"/>
      <path class="mOk" d="M232 204 Q250 210 268 204" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/>
      <path class="mSad" d="M230 210 Q250 196 270 210" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" opacity="0"/>
      <path class="mJoy" d="M226 196 Q250 222 274 196" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" opacity="0"/>
    </g>` : "";
    const arm = opts.arm ? `<g class="arm" style="transform-origin:410px 380px"><rect x="396" y="236" width="34" height="150" rx="17" fill="url(#gArm)"/></g>` : "";
    return `<svg width="100%" height="100%" viewBox="0 0 500 560" style="overflow:visible">${arm}
      <path d="M18 560 C18 404 118 334 250 334 C382 334 482 404 482 560 Z" fill="url(#gBody)" mask="url(#mFade)"/>
      <circle cx="250" cy="170" r="110" fill="url(#gHead)"/>${f}</svg>`;
  };
  window.sparkHTML = (tint) => `<div class="halo"${tint ? ` style="background:radial-gradient(circle,${tint[0]} 0%,${tint[1]} 24%,transparent 62%)"` : ""}></div><svg viewBox="-30 -30 60 60"><use href="#star" fill="${tint ? tint[2] : "#fff"}"/></svg>`;

  // ---- captions: one Kanglish word at a time, top-centre; words < 0.17 s apart are grouped ----
  window.buildCaptions = function (SKIP) {
    const host = document.getElementById("caps"), CAPS = [];
    const WS = WORDS.words.filter(w => !SKIP.some(([a, b]) => w.s >= a - 0.05 && w.s < b));
    const groups = [];
    for (let i = 0; i < WS.length; i++) {
      const g = [WS[i]];
      while (i + 1 < WS.length && WS[i + 1].s - g[0].s < .17 && WS[i + 1].s - WS[i].e < .2) g.push(WS[++i]);
      groups.push(g);
    }
    groups.forEach((g, gi) => {
      const s = g[0].s, last = g[g.length - 1], nx = groups[gi + 1];
      let out = Math.min(nx ? nx[0].s - .035 : last.e + .4, last.e + .38);
      const cut = SKIP.find(([a]) => out > a && s < a);
      if (cut) out = Math.min(out, cut[0]);
      const el = document.createElement("div");
      el.className = "abs t cap";
      el.textContent = g.map(w => w.w.replace(/[.,]+$/, "")).join(" ");
      host.appendChild(el); CAPS.push({ el, s, out });
    });
    return CAPS;
  };

  // ---- helpers bound to the film timeline ----
  window.Series = function (tl) {
    const q = (s) => (typeof s === "string" ? document.querySelector(s) : s);
    const H = {};
    H.captions = (CAPS) => CAPS.forEach(({ el, s, out }) => {
      const dIn = Math.min(.12, (out - s) * .45);
      tl.fromTo(el, { opacity: 0, y: 8, filter: "blur(6px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: dIn, ease: "power2.out" }, s - .03);
      tl.to(el, { opacity: 0, duration: .04, ease: "none" }, Math.max(out - .04, s - .03 + dIn));
    });
    H.dip = (t, d = .17) => { tl.to("#dip", { opacity: 1, duration: d, ease: "power2.in" }, t - d); tl.to("#dip", { opacity: 0, duration: d * 1.4, ease: "power2.out" }, t); };
    H.grade = (sel, v, t, d = .6, ease = "sine.inOut") => tl.to(sel, { opacity: v, duration: d, ease }, t);
    H.pill = (sel, t, from = { y: 26 }) => tl.fromTo(sel, { opacity: 0, filter: "blur(10px)", ...from },
      { opacity: 1, filter: "blur(0px)", x: 0, y: 0, scale: 1, duration: .55, ease: "power3.out" }, t);
    H.slam = (sel, t) => tl.fromTo(sel, { opacity: 0, y: 110, scaleY: 1.25, filter: "blur(8px)" }, { opacity: 1, y: 0, scaleY: 1, filter: "blur(0px)", duration: .32, ease: "expo.out" }, t);
    // polyline drawn segment by segment; times [[t0,t1,ease?]]; sparkle follows the head
    H.drawPath = (svg, ox, oy, pts, times, spark, { color = "#fff", width = 5, glow = "rgba(255,255,255,.75)" } = {}) => {
      const host = q(svg), lines = [];
      for (let k = 0; k < pts.length - 1; k++) {
        const [a, b] = [pts[k], pts[k + 1]], [t0, t1] = times[k], ease = times[k][2] || "none";
        const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
        const ln = document.createElementNS(NS, "line");
        ln.setAttribute("x1", a[0]); ln.setAttribute("y1", a[1]); ln.setAttribute("x2", b[0]); ln.setAttribute("y2", b[1]);
        ln.setAttribute("class", "line"); ln.setAttribute("stroke", color); ln.setAttribute("stroke-width", width);
        ln.style.filter = `drop-shadow(0 0 8px ${glow})`;
        ln.setAttribute("stroke-dasharray", L); ln.setAttribute("stroke-dashoffset", L);
        host.appendChild(ln); lines.push(ln);
        tl.to(ln, { attr: { "stroke-dashoffset": 0 }, duration: t1 - t0, ease }, t0);
        if (spark) tl.fromTo(spark, { x: ox + a[0], y: oy + a[1] }, { x: ox + b[0], y: oy + b[1], duration: t1 - t0, ease, immediateRender: k === 0 }, t0);
      }
      return lines;
    };
    // cursor-tracking camera in a screen card (crosshair path from the pixels, smoothed with lag)
    H.screenCam = (img, key, cw, ch, z0, z1, { top = 178, lag = .32, xmax = 1880 } = {}) => {
      const S = SCREENS[key], P = S.path, out = [];
      const at = (t) => { if (t <= P[0][0]) return P[0]; if (t >= P[P.length - 1][0]) return P[P.length - 1];
        for (let i = 1; i < P.length; i++) if (P[i][0] >= t) { const a = P[i - 1], b = P[i], u = (t - a[0]) / (b[0] - a[0] || 1);
          return [t, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]; } };
      let px = at(S.t0)[1], py = at(S.t0)[2];
      const dt = 1 / 15, k = 1 - Math.exp(-dt / lag);
      for (let t = S.t0; t <= S.t1 + 1e-6; t += dt) {
        const [, tx, ty] = at(t); px += (tx - px) * k; py += (ty - py) * k;
        const u = (t - S.t0) / (S.t1 - S.t0), z = z0 + (z1 - z0) * (u * u * (3 - 2 * u));
        const vw = cw / z, vh = ch / z;
        const cx = Math.min(Math.max(px + 30, vw / 2 + 50), xmax - vw / 2, 1880 - vw / 2), cy = Math.min(Math.max(py + 40, vh / 2 + top), 1040 - vh / 2);
        out.push([t, cw / 2 - cx * z, ch / 2 - cy * z, z]);
      }
      tl.set(img, { x: out[0][1], y: out[0][2], scale: out[0][3] }, S.t0);
      for (let i = 1; i < out.length; i++) tl.to(img, { x: out[i][1], y: out[i][2], scale: out[i][3], duration: dt, ease: "none" }, out[i - 1][0]);
    };
    return H;
  };
})();
