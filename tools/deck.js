/* Navigation : ← → espace PageUp/PageDown Début/Fin · V : vidéo de secours · N : notes · #n dans l'URL.
   ?static : vidéos remplacées par leur image fixe (export PDF/PNG). ?check : vérifie les règles. */
const stage = document.getElementById("deckStage");
const slides = [...document.querySelectorAll(".slide")];
const params = new URLSearchParams(location.search);
let cur = 0;

function scale() {
  const f = Math.min(innerWidth / 1920, innerHeight / 1080);
  stage.style.transform = `translate(${(innerWidth - 1920 * f) / 2}px, ${(innerHeight - 1080 * f) / 2}px) scale(${f})`;
}

function show(i) {
  cur = Math.max(0, Math.min(i, slides.length - 1));
  slides.forEach((s, k) => s.classList.toggle("active", k === cur));
  slides.forEach((s, k) => s.querySelectorAll("video").forEach(v => {
    if (k === cur && v.autoplay) v.play().catch(() => {}); else v.pause();
  }));
  history.replaceState(null, "", "#" + (cur + 1) + location.search.replace(/^\?/, "?"));
  document.getElementById("notesPanel").textContent = slides[cur].querySelector(".notes").textContent;
}

function step(d) {  // saute les slides masquées (vidéo de secours)
  let i = cur + d;
  while (i > 0 && i < slides.length - 1 && slides[i].dataset.hidden) i += d;
  show(i);
}

addEventListener("keydown", e => {
  if (["ArrowRight", "ArrowDown", "PageDown", " "].includes(e.key)) { e.preventDefault(); step(1); }
  else if (["ArrowLeft", "ArrowUp", "PageUp"].includes(e.key)) { e.preventDefault(); step(-1); }
  else if (e.key === "Home") show(0);
  else if (e.key === "End") show(slides.length - 1);
  else if (e.key === "v" || e.key === "V") show(slides.findIndex(s => s.dataset.hidden));
  else if (e.key === "n" || e.key === "N") document.getElementById("notesPanel").classList.toggle("on");
});
addEventListener("resize", scale);

if (params.has("static")) document.querySelectorAll("video").forEach(v => {
  const img = document.createElement("img");
  img.src = v.getAttribute("poster");
  img.style.cssText = getComputedStyle(v).cssText;
  img.style.width = v.offsetWidth ? v.style.width : "";
  img.className = v.className;
  v.replaceWith(img);
});

scale();
show((parseInt(location.hash.slice(1)) || 1) - 1);

/* Vérification automatique des règles (rapport JSON dans <pre id="check">) */
function check() {
  const report = [];
  const words = s => s.replace(/[–:·,()]/g, " ").trim().split(/\s+/).filter(Boolean).length;
  slides.forEach((s, k) => {
    show(k);
    const issues = [];
    const box = s.getBoundingClientRect(), f = box.width / 1920;
    const rel = r => ({ l: (r.left - box.left) / f, t: (r.top - box.top) / f, r: (r.right - box.left) / f, b: (r.bottom - box.top) / f });
    const title = s.querySelector("h2").textContent;
    if (words(title) > 6) issues.push(`titre > 6 mots : ${title}`);
    s.querySelectorAll(".bullets li").forEach(li => {
      const t = li.textContent, n = words(t);
      if (n < 3 || n > 7) issues.push(`tiret de ${n} mots : ${t}`);
      if (/[;.]\s*$/.test(t) || t.includes(";")) issues.push(`ponctuation interdite : ${t}`);
    });
    s.querySelectorAll("*").forEach(el => {
      if (el.closest(".notes") || el.closest("defs")) return;
      const r = rel(el.getBoundingClientRect());
      if (r.r - r.l < 1 && r.b - r.t < 1) return;
      if (r.l < -1 || r.t < -1 || r.r > 1921 || r.b > 1081) issues.push(`déborde de la slide : <${el.tagName.toLowerCase()} class="${el.className.baseVal ?? el.className}"> ${Math.round(r.r)}×${Math.round(r.b)}`);
      const isFooter = el.closest(".source, .num, .tnote");
      if (!isFooter && r.b > 975 && el.closest(".content") && !el.closest("svg")) issues.push(`touche le pied de page : <${el.tagName.toLowerCase()}> bas=${Math.round(r.b)}`);
      const hasText = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
      if (!hasText) return;
      let px = parseFloat(getComputedStyle(el).fontSize);
      const svgEl = el.closest("svg");
      if (svgEl) px = parseFloat(el.getAttribute("font-size") || px) * svgEl.getBoundingClientRect().width / f / svgEl.viewBox.baseVal.width;
      const min = el.closest(".code") && !el.classList.contains("file") ? 32 : 24;
      if (px < min - 0.5) issues.push(`police ${px.toFixed(1)} px < ${min} : ${el.textContent.trim().slice(0, 40)}`);
    });
    const code = s.querySelectorAll(".code .ln").length;
    if (code > 12) issues.push(`${code} lignes de code > 12`);
    report.push({ slide: s.dataset.n, issues });
  });
  document.getElementById("check").textContent = JSON.stringify(report);
}
if (params.has("check")) document.fonts.ready.then(() => setTimeout(check, 300));

/* ?export : positions (px de la slide) des textes et des figures, pour tools/build_pptx.js.
   ?bare : masque les textes, pour capturer les figures seules. */
const IMG_SEL = ".figure > svg.fig, .figure > video, .figure > img, .figure > .stages, .figure > .todo-grid, .figure > .artefact";
function exportLayout() {
  const out = [];
  slides.forEach((s, k) => {
    show(k);
    const box = s.getBoundingClientRect(), f = box.width / 1920;
    const rect = el => { const r = el.getBoundingClientRect();
      return { x: (r.left - box.left) / f, y: (r.top - box.top) / f, w: r.width / f, h: r.height / f }; };
    const items = [];
    const txt = (sel, kind) => s.querySelectorAll(sel).forEach(el => items.push({ kind, ...rect(el), text: el.innerText.trim() }));
    txt("h2", "title"); txt(".source", "source"); txt(".num", "num"); txt(".tnote", "tnote");
    txt(".byline", "byline");
    s.querySelectorAll(".bullets").forEach(ul => items.push({ kind: "bullets", ...rect(ul),
      row: getComputedStyle(ul).display === "flex", items: [...ul.children].map(li => ({ ...rect(li), text: li.textContent })) }));
    s.querySelectorAll(".refs").forEach(ol => items.push({ kind: "refs", ...rect(ol), items: [...ol.children].map(li => li.textContent) }));
    s.querySelectorAll(".code").forEach(c => items.push({ kind: "code", ...rect(c),
      lines: [...c.children].map(l => ({ cls: l.className, no: l.querySelector(".no")?.textContent || "",
        text: l.classList.contains("file") ? l.textContent : l.textContent.slice((l.querySelector(".no")?.textContent || "").length) })) }));
    s.querySelectorAll(".code-labels").forEach(c => items.push({ kind: "labels", ...rect(c), lines: [...c.children].map(d => d.textContent) }));
    s.querySelectorAll("table.cmp").forEach(t => items.push({ kind: "table", ...rect(t),
      cols: [...t.rows[0].cells].map(c => rect(c).w), rows: [...t.rows].map(r => [...r.cells].map(c => c.textContent)) }));
    s.querySelectorAll(IMG_SEL).forEach((el, i) => items.push({ kind: "image", ...rect(el), id: `${s.dataset.n}_${i}`,
      video: el.tagName === "VIDEO" ? el.getAttribute("src") : null }));
    out.push({ n: s.dataset.n, hidden: !!s.dataset.hidden, notes: s.querySelector(".notes").textContent, items });
  });
  document.getElementById("check").textContent = JSON.stringify(out);
}
if (params.has("export")) document.fonts.ready.then(() => setTimeout(exportLayout, 300));
if (params.has("bare")) {
  const st = document.createElement("style");
  st.textContent = "h2,.text,.source,.num,.tnote,.code,.code-labels,table.cmp,.refs{visibility:hidden!important}";
  document.head.appendChild(st);
}
