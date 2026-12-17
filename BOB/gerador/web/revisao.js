// Review step of the document generator: the walls and openings read from the plan, drawn over the drawing itself,
// to check and correct before generating (user 2026-12-10: «é de extrema importância as plantas serem bem lidas,
// todos os vãos aberturas e paredes serem propriamente identificadas»). Plain code: no AI, nothing leaves the browser.
//
// Plan format (the engine's "eixos"): paredes [{id, eixo "x"|"y", s0, s1, c, espessura, exterior, lado_exterior,
// aberturas [{s0, s1, tipo "janela"|"porta"|"correr", altura?, peitoril?, duvida?}]}], metres, y up.

const NS = "http://www.w3.org/2000/svg";
const COR = { ext: "#c0392b", int: "#e67e22", janela: "#2e86de", porta: "#27ae60", correr: "#8e44ad" };
const TIPOS = { janela: "Janela", porta: "Porta", correr: "Porta de correr (vidro)" };
const NOMES = { janela: "janela", porta: "porta", correr: "porta de correr" };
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
        fundo: null, linhas: [], sel: null, modo: null, hist: [], aoMudar, inicio: null, cursor: null,
        aceites: new Set(), decisoes: [], msg: null };
  R.vb = { x: -150, y: -150, w: R.L * 100 + 300, h: R.D * 100 + 300 };
  $("rv-fundo-estado").textContent = "A preparar o desenho por baixo…";
  desenhar();
}

export function fundoRevisao(fundo) {
  if (!R) return;
  R.fundo = fundo;
  R.linhas = fundo ? linhasDoFundo(fundo.d) : [];
  $("rv-fundo-estado").textContent = fundo ? "" : "Este ficheiro não deixa mostrar o desenho por baixo: confere com a planta aberta ao lado.";
  desenhar();
}

export function plantaRevista() { return R ? copia(R.paredes) : null; }
export function porConfirmar() { return R ? problemas().length : 0; }
// what the user said about each warning (user 2026-12-17: «confirmar se estão bem ou mal de forma a tu saberes»)
export function decisoesRevisao() { return R ? copia(R.decisoes) : []; }

// the drawing's lines (the review background, centimetres, y down) as polylines in plan metres
function linhasDoFundo(d) {
  const out = [];
  for (const parte of d.split("M")) {
    if (!parte) continue;
    const pts = parte.split("L").map((q) => { const [x, y] = q.trim().split(/\s+/).map(Number); return { x: x / 100, y: R.D - y / 100 }; })
      .filter((q) => Number.isFinite(q.x) && Number.isFinite(q.y));
    if (pts.length > 1) out.push(pts);
  }
  return out;
}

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
  const pôr = (tipo, i, j, txt) => {
    const w = R.paredes[i], o = w.aberturas[j];
    const chave = `${tipo}|${w.id}|${o.s0.toFixed(2)}|${o.s1.toFixed(2)}`;
    if (!R.aceites.has(chave)) out.push({ tipo, w: i, o: j, chave, txt });
  };
  R.paredes.forEach((w, i) => {
    const ab = [...w.aberturas].sort((a, b) => a.s0 - b.s0);
    w.aberturas.forEach((o) => {
      const j = w.aberturas.indexOf(o), larg = o.s1 - o.s0;
      if (o.duvida) pôr("duvida", i, j, `Vão de ${n2(larg)} m na parede ${w.id}: lido como ${NOMES[o.tipo] || o.tipo}, mas o desenho não o diz com certeza.`);
      if (o.s0 < w.s0 - 0.005 || o.s1 > w.s1 + 0.005) pôr("fora", i, j, `Vão da parede ${w.id} sai fora da parede.`);
      if (larg < 0.4 || larg > 4.0) pôr("largura", i, j, `Vão de ${n2(larg)} m na parede ${w.id}: largura invulgar.`);
      if (!w.exterior && o.tipo === "janela") pôr("janela_interior", i, j, `Janela numa parede interior (${w.id}): o construtor só faz portas no interior.`);
    });
    for (let k = 1; k < ab.length; k++) if (ab[k].s0 < ab[k - 1].s1 - 0.005)
      pôr("sobrepostos", i, w.aberturas.indexOf(ab[k]), `Dois vãos sobrepostos na parede ${w.id}.`);
  });
  return out;
}

// ------------------------------------------------------------------------------------------------ right or wrong
// «Está certo»: the reading stands and the warning goes. «Está errado»: the drawing under the plan is looked at again
// (a door's swing, the glazing lines inside the wall) and the reading corrected when it can be; else what to do by hand.
function certo(p) {
  const w = R.paredes[p.w], o = w.aberturas[p.o];
  registar(p, "certo");
  if (p.tipo === "duvida") {
    mudar(() => { delete o.duvida; }, `Confirmado: ${NOMES[o.tipo] || o.tipo} de ${n2(o.s1 - o.s0)} m na parede ${w.id}.`);
  } else if (p.tipo === "janela_interior") {
    mudar(() => { tornarExterior(w); delete o.duvida; }, `A parede ${w.id} passou a exterior: a janela fica.`);
  } else {
    R.aceites.add(p.chave);
    R.msg = { txt: "Confirmado: fica como está.", desfazer: false };
    desenhar();
  }
}

function errado(p) {
  const w = R.paredes[p.w], o = w.aberturas[p.o], larg = o.s1 - o.s0;
  registar(p, "errado");
  if (p.tipo === "duvida") {
    const ev = evidencia(w, o);
    let novo = ev.tipo && ev.tipo !== o.tipo ? ev.tipo : null;
    // no clue in the drawing: the next likeliest type for its width (1,80 m or wider: a glazed sliding door first),
    // kept «por confirmar»: each «Está errado» moves on to the next type
    const palpite = !novo && w.exterior;
    if (palpite) {
      const ordem = larg >= 1.8 ? ["correr", "janela", "porta"] : ["janela", "porta"];
      novo = ordem[(ordem.indexOf(o.tipo) + 1) % ordem.length];
    }
    if (!novo) {          // an inside opening that is no door: no opening (the builder makes doors only, inside)
      mudar(() => { w.aberturas.splice(p.o, 1); R.sel = { w: p.w, o: null }; },
        `Apaguei o vão de ${n2(larg)} m da parede ${w.id}: no interior só há portas e o desenho não mostra uma aqui.`);
      return;
    }
    mudar(() => {
      o.tipo = novo; delete o.altura; delete o.peitoril; R.sel = { w: p.w, o: p.o };
      if (palpite) o.duvida = true; else delete o.duvida;
    }, palpite ? `Passou a ${NOMES[novo]}: o desenho não tem pistas, por isso continua por confirmar. Se também não for, carrega outra vez em «Está errado» ou escolhe o tipo no painel ao lado.`
      : `Passou a ${NOMES[novo]} (${ev.porque}). Confere no desenho.`);
  } else if (p.tipo === "fora") {
    const s0 = Math.max(o.s0, w.s0 + 0.05), s1 = Math.min(o.s1, w.s1 - 0.05);
    if (s1 - s0 < 0.4) mudar(() => { w.aberturas.splice(p.o, 1); }, `Apaguei o vão: dentro da parede ${w.id} ficava com menos de 0,40 m.`);
    else mudar(() => { o.s0 = s0; o.s1 = s1; R.sel = { w: p.w, o: p.o }; }, `Encostei o vão à parede ${w.id}: ficou com ${n2(s1 - s0)} m.`);
  } else if (p.tipo === "largura") {
    const corte = larg > 4.0 && w.exterior ? divisao(w, o) : null;
    if (!w.exterior && larg >= 0.4) {
      mudar(() => { const m = (o.s0 + o.s1) / 2; o.tipo = "porta"; o.s0 = Math.max(w.s0, m - PORTA_INT / 2); o.s1 = o.s0 + PORTA_INT; R.sel = { w: p.w, o: p.o }; },
        `Passou a porta interior de ${n2(PORTA_INT)} m (padrão), ao centro do vão. Arrasta-a se estiver noutro sítio.`);
    } else if (larg < 0.4) mudar(() => { w.aberturas.splice(p.o, 1); }, `Apaguei o vão de ${n2(larg)} m da parede ${w.id}: estreito demais para um vão (era uma falha na leitura).`);
    else if (corte) {
      mudar(() => { w.aberturas.splice(p.o, 1, { ...o, s1: corte[0] }, { ...o, s0: corte[1] }); R.sel = { w: p.w, o: null }; },
        `Dividi o vão em dois onde o desenho mostra um pano de parede (${n2(corte[0] - o.s0)} m e ${n2(o.s1 - corte[1])} m).`);
    } else {
      R.sel = { w: p.w, o: p.o };
      R.msg = { txt: `Não consegui corrigir sozinho: escreve a largura certa do vão no painel ao lado (campo «Largura»).`, desfazer: false };
      desenhar();
      $("rv-painel").querySelector(`.rv-vao-linha[data-o="${p.o}"] [data-campo="larg"]`)?.focus();
    }
  } else if (p.tipo === "janela_interior") {
    mudar(() => { const m = (o.s0 + o.s1) / 2; o.tipo = "porta"; o.s0 = m - PORTA_INT / 2; o.s1 = m + PORTA_INT / 2; delete o.duvida; delete o.peitoril; R.sel = { w: p.w, o: p.o }; },
      `Passou a porta interior de ${n2(PORTA_INT)} m, ao centro do vão.`);
  } else if (p.tipo === "sobrepostos") {
    const ab = [...w.aberturas].sort((a, b) => a.s0 - b.s0), k = ab.indexOf(o), ant = ab[k - 1];
    mudar(() => {
      if (ant.tipo === o.tipo) { ant.s1 = Math.max(ant.s1, o.s1); w.aberturas.splice(w.aberturas.indexOf(o), 1); }
      else w.aberturas.splice(w.aberturas.indexOf(ant.s1 - ant.s0 >= larg ? o : ant), 1);
      R.sel = { w: p.w, o: null };
    }, ant.tipo === o.tipo ? `Juntei os dois vãos num só.` : `Fiquei com o vão mais largo dos dois.`);
  }
}

function registar(p, decisao) {
  const w = R.paredes[p.w], o = w.aberturas[p.o];
  R.decisoes.push({ aviso: p.tipo, decisao, parede: w.id, exterior: w.exterior, tipo: o.tipo, largura: Math.round((o.s1 - o.s0) * 100) / 100 });
}

function tornarExterior(w) {
  w.exterior = true;
  if (!w.lado_exterior) { const fim = w.eixo === "x" ? R.D : R.L; w.lado_exterior = w.c > fim / 2 ? 1 : -1; }
}

// the wall's frame: along (s) and across (c) for a point
const aoLongo = (w, q) => (w.eixo === "x" ? q.x : q.y);
const atraves = (w, q) => (w.eixo === "x" ? q.y : q.x);

// what the drawing shows in an opening: a swing (an arc centred on a jamb) is a door, lines along the wall inside its
// thickness are glazing (a window; a sliding door when 2 m or wider)
function evidencia(w, o) {
  const larg = o.s1 - o.s0, t = w.espessura;
  const jambas = [];
  for (const s of [o.s0, o.s1]) for (const c of [w.c - t / 2, w.c + t / 2]) jambas.push({ s, c });
  let vidros = 0;
  for (const pl of R.linhas) {
    const ss = pl.map((q) => aoLongo(w, q)), cs = pl.map((q) => atraves(w, q));
    if (Math.max(...ss) < o.s0 - 0.1 || Math.min(...ss) > o.s1 + 0.1) continue;
    if (Math.max(...cs) < w.c - larg - 0.3 || Math.min(...cs) > w.c + larg + 0.3) continue;
    if (pl.length >= 4) {
      for (const j of jambas) {
        const r = pl.map((q, k) => Math.hypot(ss[k] - j.s, cs[k] - j.c));
        const rm = r.reduce((a, b) => a + b, 0) / r.length;
        if (rm >= 0.35 * larg && rm <= 1.15 * larg && rm >= 0.3 && r.every((v) => Math.abs(v - rm) <= 0.08 * rm))
          return { tipo: "porta", porque: "o desenho mostra o arco da porta" };
      }
    }
    for (let k = 1; k < pl.length; k++) {
      const a0 = ss[k - 1], a1 = ss[k], c0 = cs[k - 1], c1 = cs[k];
      if (Math.abs(c1 - c0) > 0.02 || Math.abs(c0 - w.c) > t / 2 + 0.01) continue;
      const lo = Math.max(Math.min(a0, a1), o.s0), hi = Math.min(Math.max(a0, a1), o.s1);
      if (hi - lo >= 0.6 * larg) vidros++;
    }
  }
  if (vidros >= 2) return { tipo: w.exterior ? (larg >= 2.0 ? "correr" : "janela") : null, porque: "o desenho mostra os vidros dentro da parede" };
  return { tipo: null, porque: "" };
}

// where a too-wide opening is really two: a piece of wall drawn across the thickness inside it (two lines across the
// wall 5–60 cm apart); [fim do 1.º, início do 2.º] or null
function divisao(w, o) {
  const t = w.espessura, cortes = [];
  for (const pl of R.linhas) for (let k = 1; k < pl.length; k++) {
    const a0 = aoLongo(w, pl[k - 1]), a1 = aoLongo(w, pl[k]), c0 = atraves(w, pl[k - 1]), c1 = atraves(w, pl[k]);
    if (Math.abs(a1 - a0) > 0.02 || Math.abs(c1 - c0) < 0.8 * t) continue;
    const s = (a0 + a1) / 2;
    if (s > o.s0 + 0.4 && s < o.s1 - 0.4 && Math.min(c0, c1) <= w.c && Math.max(c0, c1) >= w.c) cortes.push(s);
  }
  cortes.sort((a, b) => a - b);
  for (let k = 1; k < cortes.length; k++) {
    const d = cortes[k] - cortes[k - 1];
    if (d >= 0.05 && d <= 0.6) return [cortes[k - 1], cortes[k]];
  }
  return null;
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
  svg.classList.toggle("rv-modo-parede", R.modo === "parede");
  const g = document.createElementNS(NS, "g");
  g.setAttribute("id", "rv-guia");
  svg.appendChild(g);
  guia();
  painel();
  lista();
  R.aoMudar && R.aoMudar();
}

// the new wall's guide: where the pointer snaps before the first click; the start, the rubber band and its length after
// (user 2026-12-17: «não se consegue perceber onde está a começar a parede»)
function guia() {
  const g = $("rv-guia");
  if (!g) return;
  g.replaceChildren();
  if (R.modo !== "parede") return;
  const b = $("rv-svg").getBoundingClientRect();         // marks of a fixed size on screen, whatever the zoom
  const px = Math.min(b.width / R.vb.w, b.height / R.vb.h) || 1;
  const r = 7 / px, fs = 14 / px;
  const circ = (q, cls) => {
    const c = document.createElementNS(NS, "circle");
    c.setAttribute("cx", svgX(q.x)); c.setAttribute("cy", svgY(q.y)); c.setAttribute("r", r); c.setAttribute("class", cls);
    g.appendChild(c);
  };
  const texto = (q, t) => {
    const e = document.createElementNS(NS, "text");
    e.setAttribute("x", svgX(q.x) + r * 1.6); e.setAttribute("y", svgY(q.y) - r * 1.6); e.setAttribute("font-size", fs);
    e.setAttribute("class", "rv-guia-texto"); e.textContent = t;
    g.appendChild(e);
  };
  if (!R.inicio) {
    if (!R.cursor) return;
    circ(R.cursor, "rv-ponto" + (R.cursor.enc ? " rv-encaixa" : ""));
    texto(R.cursor, R.cursor.enc ? `início · encaixa em ${R.cursor.enc}` : "início");
    return;
  }
  const fim = R.fim || R.inicio;
  const l = document.createElementNS(NS, "line");
  l.setAttribute("x1", svgX(R.inicio.x)); l.setAttribute("y1", svgY(R.inicio.y));
  l.setAttribute("x2", svgX(fim.x)); l.setAttribute("y2", svgY(fim.y));
  l.setAttribute("class", "rv-nova");
  g.appendChild(l);
  circ(R.inicio, "rv-ponto rv-inicio" + (R.inicio.enc ? " rv-encaixa" : ""));
  circ(fim, "rv-ponto" + (fim.enc ? " rv-encaixa" : ""));
  const comp = Math.hypot(fim.x - R.inicio.x, fim.y - R.inicio.y);
  texto(fim, `${n2(comp)} m` + (fim.enc ? ` · encaixa em ${fim.enc}` : ""));
  const c = $("rv-comp");
  if (c) c.textContent = `${n2(comp)} m`;
}

function lista() {
  const ps = problemas();
  $("rv-contagem").textContent = ps.length ? `${ps.length} por confirmar` : "Tudo confirmado";
  $("rv-contagem").className = "selo" + (ps.length ? " mau" : "");
  const msg = $("rv-msg");
  msg.hidden = !R.msg;
  msg.innerHTML = R.msg ? esc(R.msg.txt) + (R.msg.desfazer ? ` <button type="button" class="btn pequeno texto" id="rv-msg-desfazer">Desfazer</button>` : "") : "";
  $("rv-msg-desfazer")?.addEventListener("click", desfazer);
  const ul = $("rv-confirmar");
  ul.innerHTML = ps.map((p, k) => `<li class="rv-item"><button type="button" class="rv-ir" data-k="${k}" title="Mostrar na planta">${esc(p.txt)}</button>
    <span class="rv-acoes"><button type="button" class="btn pequeno rv-certo" data-k="${k}" title="A leitura está bem: o aviso sai">Está certo</button>
    <button type="button" class="btn pequeno rv-errado" data-k="${k}" title="A leitura está mal: volto a ver o desenho e corrijo o que conseguir">Está errado</button></span></li>`).join("");
  const ir = (p) => { R.sel = { w: p.w, o: p.o }; centrar(R.paredes[p.w]); };
  ul.querySelectorAll(".rv-ir").forEach((b) => b.addEventListener("click", () => { ir(ps[+b.dataset.k]); desenhar(); }));
  ul.querySelectorAll(".rv-certo").forEach((b) => b.addEventListener("click", () => { ir(ps[+b.dataset.k]); certo(ps[+b.dataset.k]); }));
  ul.querySelectorAll(".rv-errado").forEach((b) => b.addEventListener("click", () => { ir(ps[+b.dataset.k]); errado(ps[+b.dataset.k]); }));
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
    box.innerHTML = R.inicio
      ? `<h3>Nova parede interior</h3><p><strong>2.</strong> Clica onde a parede acaba.</p>
         <p class="ajuda">Comprimento: <strong id="rv-comp">0,00 m</strong>. Fica na horizontal ou na vertical; a ponta encaixa
         no eixo da parede mais próxima (o ponto fica verde). <kbd>Esc</kbd> cancela.</p>`
      : `<h3>Nova parede interior</h3><p><strong>1.</strong> Clica onde a parede começa, sobre o desenho.</p>
         <p class="ajuda">O círculo mostra onde vai começar; fica verde quando encaixa numa parede. <kbd>Esc</kbd> cancela.</p>`;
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

function mudar(f, msg = null) {
  R.hist.push(copia(R.paredes));
  if (R.hist.length > 100) R.hist.shift();
  f();
  R.msg = msg ? { txt: msg, desfazer: true } : null;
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
      if (!R.inicio) { R.inicio = encaixe(p); R.fim = R.inicio; R.cursor = null; }
      else {
        const fim = fimDaParede(R.inicio, p);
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
    if (R.modo === "parede") {
      if (R.inicio) R.fim = fimDaParede(R.inicio, ponto(ev)); else R.cursor = encaixe(ponto(ev));
      guia();
      return;
    }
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
  svg.addEventListener("pointerleave", () => { if (R && R.modo === "parede" && !R.inicio) { R.cursor = null; guia(); } });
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
    if (ev.key === "Escape") { R.modo = null; R.inicio = R.fim = R.cursor = null; $("rv-nova").classList.remove("ativo"); desenhar(); }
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
  $("rv-relatorio").addEventListener("click", () => {
    if (!R) return;
    // what the reading got right and wrong, to send back so the reader improves (no names: walls and openings only)
    const rel = { data: new Date().toISOString().slice(0, 10), paredes_lidas: R.original.length, paredes_finais: R.paredes.length,
                  vaos_lidos: R.original.reduce((a, w) => a + w.aberturas.length, 0), vaos_finais: R.paredes.reduce((a, w) => a + w.aberturas.length, 0),
                  decisoes: R.decisoes, leitura: R.original, revista: R.paredes };
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify(rel, null, 1)], { type: "application/json" }));
    a.download = "revisao-da-leitura.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  });
  $("rv-nova").addEventListener("click", () => {
    if (!R) return;
    R.modo = R.modo === "parede" ? null : "parede"; R.inicio = R.fim = R.cursor = null; R.sel = null;
    $("rv-nova").classList.toggle("ativo", R.modo === "parede");
    desenhar();
  });
}

function desfazer() {
  if (!R || !R.hist.length) return;
  R.paredes = R.hist.pop(); R.sel = null; R.msg = null; desenhar();
}

// a new interior wall: horizontal or vertical, its ends snapped onto the centre line of the walls they meet
function encaixe(p, so = null) {      // so: only walls along that axis ("x" or "y")
  let melhor = null, dm = 0.25;
  for (const w of R.paredes) {
    if (so && w.eixo !== so) continue;
    const along = w.eixo === "x" ? p.x : p.y, across = w.eixo === "x" ? p.y : p.x;
    if (along < w.s0 - 0.2 || along > w.s1 + 0.2) continue;
    const d = Math.abs(across - w.c);
    if (d < dm) { dm = d; melhor = w.eixo === "x" ? { x: p.x, y: w.c, enc: w.id } : { x: w.c, y: p.y, enc: w.id }; }
  }
  return melhor || { x: Math.round(p.x * 100) / 100, y: Math.round(p.y * 100) / 100, enc: null };
}
// the end: straight (horizontal or vertical) from the start, snapped onto the axis of a wall across its way
function fimDaParede(a, p) {
  const horiz = Math.abs(p.x - a.x) >= Math.abs(p.y - a.y);
  const q = encaixe(horiz ? { x: p.x, y: a.y } : { x: a.x, y: p.y }, horiz ? "y" : "x");
  return horiz ? { x: q.x, y: a.y, enc: q.enc } : { x: a.x, y: q.y, enc: q.enc };
}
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
