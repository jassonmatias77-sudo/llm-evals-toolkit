"""Avaliador de groundedness de RAG (detecção de alucinação)."""
import json
import re
import sys
from pathlib import Path

STOP = set("a o e de da do que em um uma para com nao no se os as ao por mais como "
           "é ser sua seu foi são tem há pelo pela".split())


def _termos(t):
    return {w for w in re.findall(r"[a-zà-ÿ0-9]+", t.lower())
            if len(w) >= 3 and w not in STOP}


def _afirmacoes(resposta):
    partes = re.split(r"[.!?]\s+", resposta.strip())
    return [p.strip() for p in partes if p.strip()]


def groundedness(resposta, contextos):
    """Fração de afirmações cujo conteúdo aparece no contexto."""
    ctx = set()
    for c in contextos:
        ctx |= _termos(c)
    afs = _afirmacoes(resposta)
    if not afs:
        return 1.0
    ancoradas = 0
    for a in afs:
        terms = _termos(a)
        if not terms:
            continue
        cobertura = len(terms & ctx) / len(terms)
        if cobertura >= 0.5:
            ancoradas += 1
    # afirmações vazias contam como ancoradas (não há o que alucinar)
    total = max(1, len(afs))
    return round(ancoradas / total, 3)


def avaliar(itens, limiar=0.5):
    """itens: [{resposta, contextos, alucinou(bool)}] -> métricas."""
    tp = fp = fn = 0
    gs = []
    for it in itens:
        g = groundedness(it["resposta"], it["contextos"])
        gs.append(g)
        previsto = g < limiar          # baixo groundedness => alucinação
        real = bool(it["alucinou"])
        if previsto and real:
            tp += 1
        elif previsto and not real:
            fp += 1
        elif (not previsto) and real:
            fn += 1
    precisao = round(tp / (tp + fp), 3) if (tp + fp) else 0.0
    recall = round(tp / (tp + fn), 3) if (tp + fn) else 0.0
    return {"itens": len(itens), "groundedness_media": round(sum(gs) / len(gs), 3),
            "detectadas": tp + fp, "precisao": precisao, "recall": recall}


def _dataset():
    fatia = ("A política de reembolso permite devolução em até 30 dias. "
             "O frete é gratuito acima de 200 reais. ")
    return [
        {"resposta": "A devolução é permitida em até 30 dias.",
         "contextos": [fatia], "alucinou": False},
        {"resposta": "O frete é gratuito acima de 200 reais.",
         "contextos": [fatia], "alucinou": False},
        {"resposta": "O reembolso pode ser pedido a qualquer momento em 5 anos.",
         "contextos": [fatia], "alucinou": True},
        {"resposta": "Existe garantia vitalícia para todos os produtos.",
         "contextos": [fatia], "alucinou": True},
        {"resposta": "A devolução ocorre em até 30 dias e o frete é grátis acima de 200 reais.",
         "contextos": [fatia], "alucinou": False},
    ]


if __name__ == "__main__":
    if "--build" in sys.argv:
        pasta = Path(__file__).resolve().parent
        (pasta / "data").mkdir(parents=True, exist_ok=True)
        m = avaliar(_dataset())
        (pasta / "data" / "evidencia.json").write_text(
            json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
        print("ok", m)
