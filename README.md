# llm-evals-toolkit

Três ferramentas determinísticas (somente stdlib) para **avaliar sistemas de IA** — cada uma com build mensurável e testes. Sem dependências externas: rodam em qualquer Python 3.10+.

| Ferramenta | O que mede | Evidência da demonstração |
|---|---|---|
| `avaliador_rag/` | Groundedness: se a resposta está ancorada no contexto recuperado (detecção de alucinação) | 5 itens, groundedness médio 0.60, 2 alucinações detectadas, precisão 1.0 / recall 1.0 contra conjunto rotulado |
| `avaliador_agentes/` | Trajetória de tool calls de um agente (não só a resposta final) | 3 tarefas, acerto de ferramenta 0.44, acerto de trajetória 0.33, 1 chamada extra |
| `analisador_logs/` | Parse robusto de logs em indicadores de incidente (taxa de erro por endpoint, p95) | 1000 linhas parseadas, malformadas contadas nunca rebentando |

## Por que existe

Avaliação é o elo que separa demo de produção em sistemas com LLM: sem métrica de groundedness, sem julgamento de trajetória de agente e sem observabilidade de logs, você não sabe se o sistema degradou. Estas ferramentas implementam o núcleo dessas medições de forma transparente e auditável.

## Como rodar

```bash
cd avaliador_rag
python main.py --build      # gera data/evidencia.json (medição real)
python -m unittest -v       # testes
```

(repetir em cada pasta — cada ferramenta é autônoma)

## Princípios

- **Evidência medida, não estimada**: todo número publicado vem de `data/evidencia.json` gerado pelo próprio build.
- **Determinístico**: mesmas entradas, mesmas saídas — avaliação reprodutível em CI.
- **Stdlib apenas**: zero dependência de rede ou de provedor de LLM.

## Limitações conhecidas

- O avaliador de RAG usa ancoragem por termos-chave, não por entailment semântico — o recall de alucinações é limitado por isso.
- O avaliador de agentes compara trajetórias esperadas vs. observadas; não julga qualidade semântica dos parâmetros das chamadas.
- O analisador de logs cobre formato de log comum (nível, timestamp, mensagem); formatos muito diferentes exigem adaptador.

## Licença

MIT — ver LICENSE.