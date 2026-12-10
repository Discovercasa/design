// Review step of the document generator: the walls and openings read from the plan, drawn over the drawing itself,
// to check and correct before generating (user 2026-12-10: «é de extrema importância as plantas serem bem lidas,
// todos os vãos aberturas e paredes serem propriamente identificadas»). Plain code: no AI, nothing leaves the browser.
//
// Plan format (the engine's "eixos"): paredes [{id, eixo "x"|"y", s0, s1, c, espessura, exterior, lado_exterior,
// aberturas [{s0, s1, tipo "janela"|"porta"|"correr", altura?, peitoril?, duvida?}]}], metres, y up.

const NS = "http://www.w3.org/2000/svg";
const COR = { ext: "#c0392b", int: "#e67e22", janela: "#2e86de", porta: "#27ae60", correr: "#8e44ad" };
const TIPOS = { janela: "Janela", porta: "Porta", correr: "Porta de correr (vidro)" };
const PADRAO = { janela: { altura: 1.2, peitoril: 1.0 }, porta: { altura: 2.2 }, correr: { altura: 2.2 } };
const PORTA_INT = 0.8;

let R = null;          // { original, paredes, D, fundo, sel: {w, o}, modo, hist, vb, aoMudar }
const $ = (id) => document.getElementById(id);
const n2 = (v) => (Math.round(v * 100) / 100).toFixed(2).replace(".", ",");
const esc = (t) => String(t).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const copia = (x) => JSON.parse(JSON.stringify(x));
const lerNum = (v) => parseFloat(String(v).replace(",", "."));

export function abrirRevisao(planta, aoMudar) {
  R = { original: copia(planta.paredes), paredes: copia(planta.paredes), D: planta.contorno[3], L: planta.contorno[1],
        fundo: null, sel: null, modo: null, hist: [], aoMudar, inicio: null };
  R.vb = { x: -150, y: -150, w: R.L * 100 + 300, h: R.D * 100 + 300 };
  $("rv-fundo-estado").textContent = "A preparar o desenho por baixo…";
  desenhar();
}

export function fundoRevisao(fundo) {
  if (!R) return;
  R.fundo = fundo;
  $("rv-fundo-estado").textContent = fundo ? "" : "Este ficheiro não deixa mostrar o desenho por baixo: confere com a planta aberta ao lado.";
  desenhar();
}

export function plantaRevista() { return R ? copia(R.paredes) : null; }
export function porConfirmar() { return R ? problemas().length : 0; }

// ------------------------------------------------------------------------------------------------ geometry
function retParede(w) {
  const t = w.espessura;
  return w.eixo === "x" ? { x: w.s0, y: w.c - t / 2, w: w.s1 - w.s0, h: t } : { x: w.c - t / 2, y: w.s0, w: t, h: w.s1 - w.s0 };
}
function retVao(w, o) {
  const r = retParede(w);
  return w.eixo === "x" ? { x: o.s0, y: r.y, w: o.s1 - o.s0, h: r.h } : { x: r.x, y: o.s0, w: r.w, h: o.s1 - o.s0 };
}
const svgX = (x) => x * 100;
const svgY = (y) => (R.D - y) * 100;
function rect(r, cls, cor) {
  const e = document.createElementNS(NS, "rect");
  e.setAttribute("x", svgX(r.x)); e.setAttribute("y", svgY(r.y + r.h));
  e.setAttribute("width", Math.max(r.w * 100, 2)); e.setAttribute("height", Math.max(r.h * 100, 2));
  e.setAttribute("class", cls); if (cor) e.setAttribute("fill", cor);
  return e;
}
function ponto(ev) {      // screen -> plan metres
  const svg = $("rv-svg"), b = svg.getBoundingClientRect();
  const sx = R.vb.x + (ev.clientX - b.left) / b.width * R.vb.w, sy = R.vb.y + (ev.clientY - b.top) / b.height * R.vb.h;
  return { x: sx / 100, y: R.D - sy / 100, sx, sy };
}

// ------------------------------------------------------------------------------------------------ what to confirm
function problemas() {
  const out = [];
  R.paredes.forEach((w, i) => {
    const ab = [...w.aberturas].sort((a, b) => a.s0 - b.s0);
    w.aberturas.forEach((o) => {
      const j = w.aberturas.indexOf(o), larg = o.s1 - o.s0;
      if (o.duvida) out.push({ w: i, o: j, txt: `Vão de ${n2(larg)} m na parede ${w.id}: o desenho não diz se é janela ou porta.` });
      if (o.s0 < w.s0 - 0.005 || o.s1 > w.s1 + 0.005) out.push({ w: i, o: j, txt: `Vão da parede ${w.id} sai fora da parede.` });
      if (larg < 0.4 || larg > 4.0) out.push({ w: i, o: j, txt: `Vão de ${n2(larg)} m na parede ${w.id}: largura invulgar.` });
      if (!w.exterior && o.tipo === "janela") out.push({ w: i, o: j, txt: `Janela numa parede interior (${w.id}): o construtor só faz portas no interior.` });
    });
    for (let k = 1; k < ab.length; k++) if (ab[k].s0 < ab[k - 1].s1 - 0.005)
      out.push({ w: i, o: w.aberturas.indexOf(ab[k]), txt: `Dois vãos sobrepostos na parede ${w.id}.` });
  });
  return out;
}

// ------------------------------------------------------------------------------------------------ drawing
function desenhar() {
  const svg = $("rv-svg");
  svg.setAttribute("viewBox", `${R.vb.x} ${R.vb.y} ${R.vb.w} ${R.vb.h}`);
  svg.replaceChildren();
  if (R.fundo && $("rv-ver-fundo").checked) {
    const p = document.createElementNS(NS, "path");
    p.setAttribute("d", R.fundo.d); p.setAttribute("class", "rv-desenho");
    svg.appendChild(p);
  }
  const opac = $("rv-ver-fundo").checked && R.fundo ? " rv-sobre" : "";
  R.paredes.forEach((w, i) => {
    const sel = R.sel && R.sel.w === i;
    const e = rect(retParede(w), "rv-parede" + opac + (sel ? " rv-sel" : ""), w.exterior ? COR.ext : COR.int);
    e.dataset.w = i;
    svg.appendChild(e);
    w.aberturas.forEach((o, j) => {
      const v = rect(retVao(w, o), "rv-vao" + (o.duvida ? " rv-duvida" : "") + (sel && R.sel.o === j ? " rv-sel" : ""), COR[o.tipo] || COR.porta);
      v.dataset.w = i; v.dataset.o = j;
      svg.appendChild(v);
    });
  });
  if (R.modo === "parede" && R.inicio && R.fim) {
    const l = document.createElementNS(NS, "line");
    l.setAttribute("x1", svgX(R.inicio.x)); l.setAttribute("y1", svgY(R.inicio.y));
    l.setAttribute("x2", svgX(R.fim.x)); l.setAttribute("y2", svgY(R.fim.y));
    l.setAttribute("class", "rv-nova");
    svg.appendChild(l);
  }
  painel();
  lista();
  R.aoMudar && R.aoMudar();
}

function lista() {
  const ps = problemas();
  $("rv-contagem").textContent = ps.length ? `${ps.length} por confirmar` : "Tudo confirmado";
  $("rv-contagem").className = "selo" + (ps.length ? " mau" : "");
  const ul = $("rv-confirmar");
  ul.innerHTML = ps.map((p, k) => `<li><button type="button" class="rv-ir" data-k="${k}">${esc(p.txt)}</button></li>`).join("");
  ul.querySelectorAll(".rv-ir").forEach((b) => b.addEventListener("click", () => {
    const p = ps[+b.dataset.k];
    R.sel = { w: p.w, o: p.o };
    centrar(R.paredes[p.w]);
    desenhar();
  }));
}

function centrar(w) {
  const r = retParede(w), cx = svgX(r.x + r.w / 2), cy = svgY(r.y + r.h / 2);
  const lado = Math.max(r.w, r.h) * 100 + 400;
  const k = Math.max(lado / R.vb.w, lado / R.vb.h);
  if (k < 1) { R.vb.w *= k; R.vb.h *= k; }
  R.vb.x = cx - R.vb.w / 2; R.vb.y = cy - R.vb.h / 2;
}

// ------------------------------------------------------------------------------------------------ side panel
function painel() {
  const box = $("rv-painel");
  if (R.modo === "parede") {
    box.innerHTML = `<h3>Nova parede interior</h3><p class="ajuda">Clica no início e depois no fim da parede, sobre o desenho.
      Fica na horizontal ou na vertical. <kbd>Esc</kbd> cancela.</p>`;
    return;
  }
  if (!R.sel) {
    box.innerHTML = `<h3>Clica numa parede ou num vão</h3><p class="ajuda">Confere cada parede e cada vão com o desenho por baixo.
      Arrasta um vão para o mudar de sítio. Roda do rato: aproximar · arrastar o fundo: deslocar.</p>
      <p class="ajuda">Janela: ${n2(PADRAO.janela.altura)} m de altura a ${n2(PADRAO.janela.peitoril)} m do chão ·
      porta exterior: ${n2(PADRAO.porta.altura)} m · porta interior: ${n2(PORTA_INT)} × 2,00 m (padrão).</p>`;
    return;
  }
  const w = R.paredes[R.sel.w];
  const linhas = w.aberturas.map((o, j) => {
    const tipos = w.exterior ? TIPOS : { porta: "Porta interior" };
    const ops = Object.entries(tipos).map(([k, t]) => `<option value="${k}"${o.tipo === k ? " selected" : ""}>${t}</option>`).join("");
    const alt = o.altura ?? PADRAO[o.tipo]?.altura, pei = o.peitoril ?? PADRAO.janela.peitoril;
    return `<div class="rv-vao-linha${R.sel.o === j ? " ativo" : ""}" data-o="${j}">
      <div class="rv-vao-topo"><select class="campo" data-campo="tipo">${ops}</select>
        ${o.duvida ? `<button type="button" class="btn pequeno" data-acao="confirmar">Confirmar</button>` : ""}
        <button type="button" class="btn pequeno texto" data-acao="apagar-vao" aria-label="Apagar vão">Apagar</button></div>
      <div class="rv-num">
        <label>Desde o início<input class="campo num" data-campo="ini" value="${n2(o.s0 - w.s0)}"></label>
        <label>Largura<input class="campo num" data-campo="larg" value="${n2(o.s1 - o.s0)}"${w.exterior ? "" : " disabled"}></label>
        ${w.exterior ? `<label>Altura<input class="campo num" data-campo="altura" value="${n2(alt)}"></label>` : ""}
        ${w.exterior && o.tipo === "janela" ? `<label>Peitoril<input class="campo num" data-campo="peitoril" value="${n2(pei)}"></label>` : ""}
      </div></div>`;
  }).join("");
  box.innerHTML = `<h3>Parede ${esc(w.id)}</h3>
    <div class="rv-num">
      <label>Tipo<select class="campo" data-parede="exterior"><option value="1"${w.exterior ? " selected" : ""}>Exterior</option>
        <option value="0"${w.exterior ? "" : " selected"}>Interior</option></select></label>
      <label>Comprimento<input class="campo num" value="${n2(w.s1 - w.s0)}" disabled></label>
      <label>Espessura<input class="campo num" value="${n2(w.espessura)}" disabled></label>
    </div>
    <h4>Vãos (${w.aberturas.length})</h4>
    ${linhas || '<p class="ajuda">Sem vãos.</p>'}
    <div class="rv-botoes"><button type="button" class="btn pequeno" data-acao="novo-vao">Acrescentar vão</button>
      <button type="button" class="btn pequeno texto" data-acao="apagar-parede">Apagar parede</button></div>`;
  box.querySelector('[data-parede="exterior"]').addEventListener("change", (e) => mudar(() => {
    w.exterior = e.target.value === "1";
    if (w.exterior && !w.lado_exterior) {       // outside towards the nearer edge of the plan
      const fim = w.eixo === "x" ? R.D : R.L;
      w.lado_exterior = w.c > fim / 2 ? 1 : -1;
    }
    if (!w.exterior) w.aberturas.forEach((o) => { o.tipo = "porta"; const m = (o.s0 + o.s1) / 2; o.s0 = m - PORTA_INT / 2; o.s1 = m + PORTA_INT / 2; });
  }));
  box.querySelectorAll(".rv-vao-linha").forEach((el) => {
    const o = w.aberturas[+el.dataset.o];
    el.addEventListener("focusin", () => { if (R.sel.o !== +el.dataset.o) { R.sel.o = +el.dataset.o; marcarSel(); } });
    el.querySelectorAll("[data-campo]").forEach((c) => c.addEventListener("change", () => mudar(() => {
      const v = lerNum(c.value);
      delete o.duvida;
      if (c.dataset.campo === "tipo") { o.tipo = c.value; delete o.altura; delete o.peitoril; }
      else if (!Number.isFinite(v)) return;
      else if (c.dataset.campo === "ini") { const l = o.s1 - o.s0; o.s0 = w.s0 + v; o.s1 = o.s0 + l; }
      else if (c.dataset.campo === "larg") { const m = (o.s0 + o.s1) / 2; o.s0 = m - v / 2; o.s1 = m + v / 2; }
      else o[c.dataset.campo] = v;
    })));
    el.querySelector('[data-acao="apagar-vao"]').addEventListener("click", () => mudar(() => {
      w.aberturas.splice(w.aberturas.indexOf(o), 1); R.sel.o = null;
    }));
    el.querySelector('[data-acao="confirmar"]')?.addEventListener("click", () => mudar(() => { delete o.duvida; }));
  });
  box.querySelector('[data-acao="novo-vao"]').addEventListener("click", () => mudar(() => {
    const larg = w.exterior ? 1.0 : PORTA_INT;
    const livres = [];
    let a = w.s0 + 0.1;
    for (const o of [...w.aberturas].sort((p, q) => p.s0 - q.s0)) { livres.push([a, o.s0 - 0.1]); a = o.s1 + 0.1; }
    livres.push([a, w.s1 - 0.1]);
    const [p, q] = livres.sort((u, v) => (v[1] - v[0]) - (u[1] - u[0]))[0];
    const m = (p + q) / 2;
    w.aberturas.push({ s0: m - larg / 2, s1: m + larg / 2, tipo: w.exterior ? "janela" : "porta" });
    R.sel.o = w.aberturas.length - 1;
  }));
  box.querySelector('[data-acao="apagar-parede"]').addEventListener("click", () => mudar(() => {
    R.paredes.splice(R.sel.w, 1); R.sel = null;
  }));
}

function marcarSel() {
  $("rv-svg").querySelectorAll(".rv-vao").forEach((v) => v.classList.toggle("rv-sel", +v.dataset.w === R.sel.w && +v.dataset.o === R.sel.o));
  $("rv-painel").querySelectorAll(".rv-vao-linha").forEach((el) => el.classList.toggle("ativo", +el.dataset.o === R.sel.o));
}

function mudar(f) {
  R.hist.push(copia(R.paredes));
  if (R.hist.length > 100) R.hist.shift();
  f();
  arrumar();
  desenhar();
}

function arrumar() {          // openings in order, rounded to the millimetre; the selection follows its opening
  const w = R.sel ? R.paredes[R.sel.w] : null;
  const alvo = w && R.sel.o !== null && R.sel.o !== undefined ? w.aberturas[R.sel.o] : null;
  for (const p of R.paredes) {
    for (const o of p.aberturas) { o.s0 = Math.round(o.s0 * 1000) / 1000; o.s1 = Math.round(o.s1 * 1000) / 1000; }
    p.aberturas.sort((a, b) => a.s0 - b.s0);
  }
  if (R.sel && !w) R.sel = null;
  else if (alvo) R.sel.o = w.aberturas.indexOf(alvo);
}

// ------------------------------------------------------------------------------------------------ pointer
export function ligarRevisao() {
  const svg = $("rv-svg");
  let arrasto = null;
  svg.addEventListener("pointerdown", (ev) => {
    if (!R) return;
    const p = ponto(ev);
    if (R.modo === "parede") {
      if (!R.inicio) { R.inicio = encaixe(p); R.fim = R.inicio; }
      else {
        const fim = direito(R.inicio, encaixe(p));
        R.modo = null; $("rv-nova").classList.remove("ativo");
        novaParede(R.inicio, fim); R.inicio = R.fim = null;
      }
      desenhar();
      return;
    }
    const t = ev.target;
    svg.setPointerCapture(ev.pointerId);
    if (t.dataset.o !== undefined) {
      const w = R.paredes[+t.dataset.w], o = w.aberturas[+t.dataset.o];
      arrasto = { tipo: "vao", w, o, p0: p, s0: o.s0, s1: o.s1, mexeu: false, wi: +t.dataset.w, oi: +t.dataset.o };
    } else if (t.dataset.w !== undefined) {
      arrasto = { tipo: "parede", wi: +t.dataset.w, p0: p, mexeu: false, vb: { ...R.vb } };
    } else arrasto = { tipo: "fundo", p0: p, mexeu: false, vb: { ...R.vb } };
  });
  svg.addEventListener("pointermove", (ev) => {
    if (!R) return;
    if (R.modo === "parede" && R.inicio) { R.fim = direito(R.inicio, encaixe(ponto(ev))); desenhar(); return; }
    if (!arrasto) return;
    const b = svg.getBoundingClientRect();
    if (arrasto.tipo === "vao") {
      const p = ponto(ev), w = arrasto.w;
      let d = w.eixo === "x" ? p.x - arrasto.p0.x : p.y - arrasto.p0.y;
      if (!arrasto.mexeu && Math.abs(d) < 0.03) return;
      if (!arrasto.mexeu) { R.hist.push(copia(R.paredes)); arrasto.mexeu = true; }
      d = Math.round(d * 100) / 100;
      const l = arrasto.s1 - arrasto.s0;
      const s0 = Math.min(Math.max(arrasto.s0 + d, w.s0), w.s1 - l);
      arrasto.o.s0 = s0; arrasto.o.s1 = s0 + l; delete arrasto.o.duvida;
      R.sel = { w: arrasto.wi, o: arrasto.oi };
      desenhar();
    } else {
      const dx = (ev.clientX - b.left) / b.width * arrasto.vb.w - (arrasto.p0.sx - arrasto.vb.x);
      const dy = (ev.clientY - b.top) / b.height * arrasto.vb.h - (arrasto.p0.sy - arrasto.vb.y);
      if (!arrasto.mexeu && Math.hypot(dx, dy) < arrasto.vb.w / 200) return;
      arrasto.mexeu = true;
      R.vb.x = arrasto.vb.x - dx; R.vb.y = arrasto.vb.y - dy;
      svg.setAttribute("viewBox", `${R.vb.x} ${R.vb.y} ${R.vb.w} ${R.vb.h}`);
    }
  });
  svg.addEventListener("pointerup", () => {
    if (!R || !arrasto) return;
    if (!arrasto.mexeu) {
      if (arrasto.tipo === "vao") R.sel = { w: arrasto.wi, o: arrasto.oi };
      else if (arrasto.tipo === "parede") R.sel = { w: arrasto.wi, o: null };
      else R.sel = null;
      desenhar();
    } else if (arrasto.tipo === "vao") { arrumar(); desenhar(); }
    arrasto = null;
  });
  svg.addEventListener("wheel", (ev) => {
    if (!R) return;
    ev.preventDefault();
    const p = ponto(ev), k = Math.exp(ev.deltaY * 0.0015);
    const w = Math.min(Math.max(R.vb.w * k, 150), (R.L + R.D) * 300);
    const f = w / R.vb.w;
    R.vb.x = p.sx - (p.sx - R.vb.x) * f; R.vb.y = p.sy - (p.sy - R.vb.y) * f;
    R.vb.w *= f; R.vb.h *= f;
    svg.setAttribute("viewBox", `${R.vb.x} ${R.vb.y} ${R.vb.w} ${R.vb.h}`);
  }, { passive: false });
  document.addEventListener("keydown", (ev) => {
    if (!R || $("passo-rever").hidden || ev.target.matches("input, select, textarea")) return;
    if (ev.key === "Escape") { R.modo = null; R.inicio = R.fim = null; $("rv-nova").classList.remove("ativo"); desenhar(); }
    else if ((ev.key === "Delete" || ev.key === "Backspace") && R.sel) {
      ev.preventDefault();
      mudar(() => {
        if (R.sel.o !== null && R.sel.o !== undefined) { R.paredes[R.sel.w].aberturas.splice(R.sel.o, 1); R.sel.o = null; }
        else { R.paredes.splice(R.sel.w, 1); R.sel = null; }
      });
    } else if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === "z") { ev.preventDefault(); desfazer(); }
  });
  $("rv-ver-fundo").addEventListener("change", () => R && desenhar());
  $("rv-desfazer").addEventListener("click", desfazer);
  $("rv-repor").addEventListener("click", () => { if (R) mudar(() => { R.paredes = copia(R.original); R.sel = null; }); });
  $("rv-ajustar").addEventListener("click", () => { if (R) { R.vb = { x: -150, y: -150, w: R.L * 100 + 300, h: R.D * 100 + 300 }; desenhar(); } });
  $("rv-nova").addEventListener("click", () => {
    if (!R) return;
    R.modo = R.modo === "parede" ? null : "parede"; R.inicio = R.fim = null; R.sel = null;
    $("rv-nova").classList.toggle("ativo", R.modo === "parede");
    desenhar();
  });
}

function desfazer() {
  if (!R || !R.hist.length) return;
  R.paredes = R.hist.pop(); R.sel = null; desenhar();
}

// a new interior wall: horizontal or vertical, its ends snapped onto the centre line of the walls they meet
function encaixe(p) {
  let melhor = null, dm = 0.25;
  for (const w of R.paredes) {
    const along = w.eixo === "x" ? p.x : p.y, across = w.eixo === "x" ? p.y : p.x;
    if (along < w.s0 - 0.2 || along > w.s1 + 0.2) continue;
    const d = Math.abs(across - w.c);
    if (d < dm) { dm = d; melhor = w.eixo === "x" ? { x: p.x, y: w.c } : { x: w.c, y: p.y }; }
  }
  return melhor || { x: Math.round(p.x * 100) / 100, y: Math.round(p.y * 100) / 100 };
}
function direito(a, b) { return Math.abs(b.x - a.x) >= Math.abs(b.y - a.y) ? { x: b.x, y: a.y } : { x: a.x, y: b.y }; }
function novaParede(a, b) {
  const horiz = Math.abs(b.x - a.x) >= Math.abs(b.y - a.y);
  const s0 = horiz ? Math.min(a.x, b.x) : Math.min(a.y, b.y), s1 = horiz ? Math.max(a.x, b.x) : Math.max(a.y, b.y);
  if (s1 - s0 < 0.3) return;
  const ints = R.paredes.filter((w) => !w.exterior).map((w) => w.espessura).sort((p, q) => p - q);
  const esp = ints.length ? ints[ints.length >> 1] : 0.1;
  let k = 1;
  while (R.paredes.some((w) => w.id === `N${String(k).padStart(2, "0")}`)) k++;
  mudar(() => {
    R.paredes.push({ id: `N${String(k).padStart(2, "0")}`, eixo: horiz ? "x" : "y", s0: Math.round(s0 * 1000) / 1000, s1: Math.round(s1 * 1000) / 1000,
                     c: Math.round((horiz ? a.y : a.x) * 1000) / 1000, espessura: esp, exterior: false, lado_exterior: 0, aberturas: [] });
    R.sel = { w: R.paredes.length - 1, o: null };
  });
}
