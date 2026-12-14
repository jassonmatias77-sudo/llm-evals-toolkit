"""Avaliação de trajetórias de agentes (tool calling)."""
import json
import sys
from pathlib import Path


def avaliar_tarefa(chamadas, esperado):
    """chamadas/esperado: listas de nomes de ferramentas, na ordem."""
    acertos = 0
    for i, e in enumerate(esperado):
        if i < len(chamadas) and chamadas[i] == e:
            acertos += 1
    extras = [c for c in chamadas if c not in esperado]
    return {
        "ferramenta_ok": acertos / len(esperado) if esperado else 1.0,
        "trajetoria_ok": chamadas[:len(esperado)] == esperado,
        "extras": len(extras),
    }


def avaliar(tarefas):
    n = len(tarefas)
    tot_f = tot_ok = tot_x = 0
    for t in tarefas:
        r = avaliar_tarefa(t["chamadas"], t["esperado"])
        tot_f += r["ferramenta_ok"]
        tot_ok += 1 if r["trajetoria_ok"] else 0
        tot_x += r["extras"]
    return {"tarefas": n,
            "acerto_ferramenta": round(tot_f / n, 3) if n else 0.0,
            "acerto_trajetoria": round(tot_ok / n, 3) if n else 0.0,
            "extras": tot_x}


def _dataset():
    return [
        {"esperado": ["buscar_pedido", "responder"],
         "chamadas": ["buscar_pedido", "responder"]},
        {"esperado": ["buscar_pedido", "enviar_email", "responder"],
         "chamadas": ["buscar_pedido", "responder"]},            # faltou enviar_email
        {"esperado": ["buscar_pedido", "responder"],
         "chamadas": ["listar_produtos", "buscar_pedido", "responder"]},  # extra no início
    ]


if __name__ == "__main__":
    if "--build" in sys.argv:
        pasta = Path(__file__).resolve().parent
        (pasta / "data").mkdir(parents=True, exist_ok=True)
        m = avaliar(_dataset())
        (pasta / "data" / "evidencia.json").write_text(
            json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
        print("ok", m)
