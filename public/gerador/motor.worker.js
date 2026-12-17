// The document generator's engine: the repo's own Python (ferramentas/), run in the browser by Pyodide.
// Same engine as the builder on the PC (one source; the publish script only copies it here).
let py = null;

async function iniciar() {
  const base = new URL("./", self.location.href);
  const { loadPyodide } = await import(new URL("/build-your-house/pyodide/pyodide.mjs", self.location.origin).href);
  py = await loadPyodide({ indexURL: new URL("/build-your-house/pyodide/", self.location.origin).href });
  const lista = await (await fetch(new URL("motor/lista.json", base))).json();
  for (const f of lista) {
    const txt = await (await fetch(new URL(`motor/${f}`, base))).text();
    const partes = f.split("/");
    let dir = "/bob";
    for (const p of partes.slice(0, -1)) { dir += "/" + p; try { py.FS.mkdirTree(dir); } catch { /* exists */ } }
    py.FS.writeFile(`/bob/${f}`, txt);
  }
  py.runPython(`
import sys, json, shutil
from pathlib import Path
sys.path.insert(0, "/bob")
from ferramentas.documentos import de_desenhos as DD
CANDIDATOS = []

def analisar(caminhos_json):
    """Every plan found in every file dropped (user 2026-12-10: several documents at once), best first. A project in
    separate files (user 2026-12-17: 10+ files) is read plans first, elevations and sections left out (de_desenhos)."""
    global CANDIDATOS
    from js import progresso
    caminhos = json.loads(caminhos_json)
    motivos = []
    nome = lambda c: Path(c).name.split("_", 1)[1]
    aviso = (lambda i, n, c: progresso(f"A ler {nome(c)} ({i} de {n})…")) if len(caminhos) > 1 else None
    CANDIDATOS = DD.candidatos_de_varios(caminhos, tempo_total=300.0, motivos=motivos, progresso=aviso)
    for c in CANDIDATOS:
        c["ficheiro"] = nome(c["caminho"]) if len(caminhos) > 1 else ""
    out = []
    for c in CANDIDATOS:
        ps = c["planta"]["paredes"]
        out.append({"ficheiro": c["ficheiro"], "folha": c["folha"], "nome": c["nome"], "escala": c["escala"], "nota": c["nota"],
                    "largura": c["planta"]["contorno"][1], "profundidade": c["planta"]["contorno"][3],
                    "paredes": len(ps), "exteriores": sum(p["exterior"] for p in ps),
                    "vaos": sum(len(p["aberturas"]) for p in ps), "svg": DD.svg_planta(c["planta"], 420),
                    "cobertura": (c["planta"].get("cobertura_desenho") or {}).get("resumo"),
                    "planta": {"contorno": c["planta"]["contorno"], "paredes": ps}})
    return json.dumps({"candidatos": out, "obliquas": len([m for m in motivos if m["motivo"] == "obliquas"]),
                       "abertas": len([m for m in motivos if m["motivo"] == "aberta"]),
                       "saltados": [nome(m["ficheiro"]) for m in motivos if m["motivo"] == "nao_planta"],
                       "sem_tempo": [nome(m["ficheiro"]) for m in motivos if m["motivo"] == "sem_tempo"]},
                      ensure_ascii=False)

def fundo(indice):
    """The drawing's lines under the chosen plan, for the review step (None when the file does not allow it)."""
    c = CANDIDATOS[indice]
    try:
        return json.dumps(DD.fundo_svg(c["planta"], c["caminho"]))
    except Exception:
        return "null"

def gerar(indice, escolhas_json, paredes_json="null"):
    """The documents from the chosen plan, with the walls and openings as corrected in the review step."""
    escolhas = json.loads(escolhas_json)
    planta = dict(CANDIDATOS[indice]["planta"])
    paredes = json.loads(paredes_json)
    if paredes:
        planta["paredes"] = paredes
    casa, avisos = DD.planta_para_casa(planta, escolhas)
    saida = Path("/saida")
    shutil.rmtree(saida, ignore_errors=True)
    fich, notas, ver = DD.gerar(casa, saida, escolhas)
    return json.dumps({"ficheiros": fich, "notas": notas, "avisos": avisos, **ver}, ensure_ascii=False)
`);
}

// the engine says which file it is reading (a project in many files takes minutes)
self.progresso = (txt) => self.postMessage({ tipo: "progresso", txt });
const pronto = iniciar();

self.onmessage = async ({ data }) => {
  try {
    await pronto;
    if (data.tipo === "analisar") {
      try { py.FS.mkdirTree("/entrada"); } catch { /* exists */ }
      for (const velho of py.FS.readdir("/entrada")) if (velho !== "." && velho !== "..") py.FS.unlink("/entrada/" + velho);
      const caminhos = data.ficheiros.map(({ nome, bytes }, k) => {
        const c = `/entrada/${k}_` + nome.replace(/[^\w.-]+/g, "_");
        py.FS.writeFile(c, new Uint8Array(bytes));
        return c;
      });
      const r = JSON.parse(py.globals.get("analisar")(JSON.stringify(caminhos)));
      self.postMessage({ tipo: "candidatos", candidatos: r.candidatos, obliquas: r.obliquas, abertas: r.abertas, saltados: r.saltados, semTempo: r.sem_tempo });
    } else if (data.tipo === "fundo") {
      self.postMessage({ tipo: "fundo", indice: data.indice, fundo: JSON.parse(py.globals.get("fundo")(data.indice)) });
    } else if (data.tipo === "gerar") {
      const r = JSON.parse(py.globals.get("gerar")(data.indice, JSON.stringify(data.escolhas), JSON.stringify(data.paredes || null)));
      const ficheiros = r.ficheiros.map((f) => ({ nome: f.split("/").pop(), bytes: py.FS.readFile(f) }));
      self.postMessage({ tipo: "documentos", ficheiros, notas: r.notas, avisos: r.avisos,
        verificacao: r.verificacao, pecas: r.pecas, contorno: r.contorno });
    } else if (data.tipo === "estado") {
      self.postMessage({ tipo: "pronto" });
    }
  } catch (e) {
    const msg = String(e && e.message || e);
    self.postMessage({ tipo: "erro", erro: msg.split("\n").filter(Boolean).slice(-3).join("\n") });
  }
};
