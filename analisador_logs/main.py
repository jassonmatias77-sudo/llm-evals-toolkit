"""Analisador de logs: parse robusto + indicadores de incidente."""
import json
import re
import sys
from pathlib import Path

RE_LINHA = re.compile(
    r"^(?P<ts>\S+) (?P<metodo>[A-Z]+) (?P<endpoint>\S+) (?P<status>\d{3}) (?P<ms>\d+)ms$"
)


def parsear(linhas):
    """Devolve (registos, descartadas). Linha que não casa é descartada, não lança."""
    regs, desc = [], 0
    for ln in linhas:
        m = RE_LINHA.match(ln.strip())
        if not m:
            desc += 1
            continue
        regs.append({
            "ts": m.group("ts"), "metodo": m.group("metodo"),
            "endpoint": m.group("endpoint"), "status": int(m.group("status")),
            "ms": int(m.group("ms")),
        })
    return regs, desc


def _p95(vals):
    if not vals:
        return 0
    s = sorted(vals)
    # método do vizinho mais próximo (sem interpolação) para ser determinístico
    idx = max(0, min(len(s) - 1, int(round(0.95 * (len(s) - 1)))))
    return s[idx]


def indicadores(regs, desc):
    total = len(regs)
    erros = sum(1 for r in regs if 500 <= r["status"] < 600)
    por_ep = {}
    for r in regs:
        por_ep.setdefault(r["endpoint"], []).append(r["ms"])
    taxa = round(100.0 * erros / total, 2) if total else 0.0
    return {
        "linhas": total,
        "erros": erros,
        "taxa_erro_pct": taxa,
        "p95_ms": _p95([r["ms"] for r in regs]),
        "descartadas": desc,
        "endpoints": {ep: {"pedidos": len(v), "p95_ms": _p95(v)}
                      for ep, v in sorted(por_ep.items())},
    }


def _dados_sinteticos():
    import random
    rnd = random.Random(42)
    eps = ["/login", "/api/pedidos", "/api/pagamentos", "/health"]
    linhas = []
    for i in range(1000):
        ep = rnd.choice(eps)
        status = 200
        if ep == "/api/pagamentos" and rnd.random() < 0.35:
            status = 500
        elif rnd.random() < 0.05:
            status = 400
        linhas.append("2026-12-07T10:%02d:00 GET %s %d %dms"
                      % (i % 60, ep, status, rnd.randint(20, 400)))
    # ruído deliberado: linhas malformadas que o parser tem de aguentar
    linhas += ["lixo no meio", "2026-12-07 POST /x", "", "HTTP/1.1 200"]
    rnd.shuffle(linhas)
    return linhas


def construir(pasta):
    pasta = Path(pasta)
    (pasta / "data").mkdir(parents=True, exist_ok=True)
    linhas = _dados_sinteticos()
    regs, desc = parsear(linhas)
    ind = indicadores(regs, desc)
    (pasta / "data" / "evidencia.json").write_text(
        json.dumps(ind, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ok", ind["linhas"], "linhas")


if __name__ == "__main__":
    if "--build" in sys.argv:
        construir(Path(__file__).resolve().parent)
