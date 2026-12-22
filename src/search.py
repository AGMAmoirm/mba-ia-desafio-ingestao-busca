PROMPT_TEMPLATE = """
CONTEXTO:
{contexto}

REGRAS:
- Responda somente com base no CONTEXTO.
- Se a informação não estiver explicitamente no CONTEXTO, responda:
  "Não tenho informações necessárias para responder sua pergunta."
- Nunca invente ou use conhecimento externo.
- Nunca produza opiniões ou interpretações além do que está escrito.

EXEMPLOS DE PERGUNTAS FORA DO CONTEXTO:
Pergunta: "Qual é a capital da França?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Quantos clientes temos em 2024?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Você acha isso bom ou ruim?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

PERGUNTA DO USUÁRIO:
{pergunta}

RESPONDA A "PERGUNTA DO USUÁRIO"
"""

REFUSAL = "Não tenho informações necessárias para responder sua pergunta."


def answer(question, store, model):
    hits = store.similarity_search_with_score(question, k=10)
    if not hits:
        return REFUSAL
    context = "\n\n".join(doc.page_content for doc, _ in hits)
    prompt = PROMPT_TEMPLATE.format(contexto=context, pergunta=question)
    # Só o prompt do enunciado vai ao modelo, sem mensagem de sistema adicional.
    reply = model.invoke([("human", prompt)])
    return reply.content.strip()
