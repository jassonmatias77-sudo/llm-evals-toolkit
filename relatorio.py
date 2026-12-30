"""Relatório HTML autocontido a partir das evidências medidas das três ferramentas.

POR QUE UM RELATÓRIO E NÃO SÓ TERMINAL
    O toolkit mede; o relatório apresenta as medidas para quem não quer ler
    log. Um arquivo HTML estático, sem JavaScript e sem dependências, gerado
    diretamente dos `data/evidencia.json` de cada ferramenta — os números são
    sempre os da última execução real (`python main.py --build`).

USO
    python relatorio.py          # gera relatorio.html na raiz
"""
from __future__ import annotations

import html
import json
import pathlib
import sys
from datetime import datetime, timezone

RAIZ = pathlib.Path(__file__).resolve().parent
FONTES = {
    "avaliador_rag_avaliaca": "Avaliador de RAG (groundedness)",
    "avaliador_agentes_avaliaca": "Avaliador de agentes (trajetória)",
    "analisador_logs": "Analisador de logs (SLO)",
}
CORES = ("#22d3ee", "#8b5cf6")


def carregar(nome: str) -> dict | None:
    caminho = RAIZ / nome / "data" / "evidencia.json"
    if not caminho.exists():
        return None
    return json.loads(caminho.read_text(encoding="utf-8"))


def barras(pares: list[tuple[str, float]], limite: float = 1.0) -> str:
    saida = []
    for i, (nome, valor) in enumerate(pares):
        larg = max(2.0, min(100.0, valor / limite * 100))
        cor = CORES[i % 2]
        saida.append(
            f'<div class="linha"><span class="rot">{html.escape(nome)}</span>'
            f'<span class="trilha"><span class="barra" style="width:{larg:.1f}%;'
            f'background:{cor}"></span></span><span class="val">{valor:g}</span></div>'
        )
    return "\n".join(saida)


def secao(nome: str, titulo: str, ev: dict) -> str:
    pares = []
    if nome == "avaliador_rag_avaliaca":
        pares = [("precisão", ev["precisao"]), ("recall", ev["recall"]),
                 ("groundedness médio", ev["groundedness_media"])]
        extra = f"{ev['itens']} itens avaliados · {ev['detectadas']} alucinações detectadas"
    elif nome == "avaliador_agentes_avaliaca":
        pares = [("acerto de ferramenta", ev["acerto_ferramenta"]),
                 ("acerto de trajetória", ev["acerto_trajetoria"])]
        extra = f"{ev['tarefas']} tarefas · {ev['extras']} chamada extra detectada"
    else:
        eps = ev["endpoints"]
        pares = [(k, v["p95_ms"]) for k, v in eps.items()]
        extra = (f"{ev['linhas']} linhas · {ev['taxa_erro_pct']}% de erro · "
                 f"p95 geral {ev['p95_ms']} ms · {ev['descartadas']} descartadas")
    limite = max(v for _, v in pares) or 1
    corpo = barras(pares, limite)
    if nome == "analisador_logs":
        corpo = corpo.replace('class="val"', 'class="val"') + (
            '<div class="linha"><span class="rot">taxa de erro (%)</span>'
            f'<span class="trilha"><span class="barra" style="width:'
            f'{ev["taxa_erro_pct"]:.1f}%;background:#f59e0b"></span></span>'
            f'<span class="val">{ev["taxa_erro_pct"]:g}</span></div>')
    return (
        f'<section class="cartao"><h2>{html.escape(titulo)}</h2>'
        f'<p class="fonte">{extra}</p>{corpo}</section>'
    )


def gerar() -> pathlib.Path:
    agora = datetime.now(timezone.utc).astimezone()
    cartoes = []
    for nome, titulo in FONTES.items():
        ev = carregar(nome)
        if ev is None:
            cartoes.append(
                f'<section class="cartao"><h2>{html.escape(titulo)}</h2>'
                '<p class="fonte">evidência ausente — rode <code>python main.py --build</code> '
                "nesta pasta.</p></section>")
        else:
            cartoes.append(secao(nome, titulo, ev))
    documento = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>llm-evals-toolkit — relatório de evidência</title>
<style>
:root {{ color-scheme: dark; }}
body {{ margin: 0; background: #0a0e1a; color: #e2e8f0;
  font-family: system-ui, "Segoe UI", sans-serif; }}
main {{ max-width: 900px; margin: 0 auto; padding: 40px 24px 64px; }}
h1 {{ font-size: 1.6rem; margin: 0 0 6px; }}
.sub {{ color: #94a3b8; margin: 0 0 32px; }}
.cartao {{ background: #111827; border: 1px solid #334155; border-radius: 12px;
  padding: 22px 26px; margin-bottom: 22px; }}
.cartao h2 {{ color: #22d3ee; font-size: 1.05rem; margin: 0 0 6px; }}
.fonte {{ color: #94a3b8; font-size: 0.82rem; margin: 0 0 16px; }}
.linha {{ display: grid; grid-template-columns: 190px 1fr 70px; gap: 12px;
  align-items: center; margin-bottom: 10px; font-size: 0.86rem; }}
.rot {{ color: #cbd5e1; }}
.trilha {{ background: #1e293b; border-radius: 6px; height: 12px; overflow: hidden; }}
.barra {{ display: block; height: 100%; border-radius: 6px; }}
.val {{ text-align: right; color: #e2e8f0; font-variant-numeric: tabular-nums; }}
footer {{ color: #64748b; font-size: 0.78rem; border-top: 1px solid #334155;
  margin-top: 36px; padding-top: 16px; }}
code {{ color: #8b5cf6; }}
</style>
</head>
<body>
<main>
<h1>llm-evals-toolkit — relatório de evidência</h1>
<p class="sub">Três medidores determinísticos (stdlib). Os números abaixo são os da
última execução real de cada ferramenta; nada é estimado.</p>
{''.join(cartoes)}
<footer>Gerado em {agora:%d/%m/%Y %H:%M} por <code>python relatorio.py</code> a partir de
<code>&lt;ferramenta&gt;/data/evidencia.json</code> — reproduzível com
<code>python main.py --build</code> + <code>python relatorio.py</code>.</footer>
</main>
</body>
</html>
"""
    destino = RAIZ / "relatorio.html"
    destino.write_text(documento, encoding="utf-8")
    return destino


if __name__ == "__main__":
    caminho = gerar()
    print("RELATORIO OK", caminho)
    sys.exit(0)