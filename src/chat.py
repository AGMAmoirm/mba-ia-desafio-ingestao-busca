import os
import sys

from langchain_google_genai import ChatGoogleGenerativeAI

from search import answer
from settings import count_chunks, open_store

# O cliente LangChain repete chamadas com 429/503 em backoff exponencial (até 60 s por espera).
LLM_MAX_RETRIES = int(os.getenv("GEMINI_CHAT_MAX_RETRIES", "3"))


def safe_answer(question, store, model):
    """Responde sem derrubar a CLI quando o provedor ou o banco falham."""
    try:
        return answer(question, store, model)
    except Exception as exc:  # noqa: BLE001 - a CLI precisa seguir viva para a próxima pergunta
        print(f"ERRO: não foi possível responder agora ({type(exc).__name__}: {exc}). "
              "Verifique a chave, a cota e a conexão e tente novamente.", file=sys.stderr)
        return None


def main():
    store = open_store()
    if count_chunks(store) == 0:
        raise SystemExit("Nenhum trecho ingerido para document.pdf com o modelo configurado. "
                         "Rode `python src/ingest.py` antes de abrir o chat.")
    model = ChatGoogleGenerativeAI(model=os.getenv("GEMINI_CHAT_MODEL", "gemini-3.1-flash-lite"),
                                   temperature=0, max_retries=LLM_MAX_RETRIES)
    print("Faça sua pergunta sobre document.pdf. Digite /sair para encerrar.")
    while True:
        try:
            question = input("PERGUNTA: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if question.casefold() == "/sair":
            return
        if question:
            reply = safe_answer(question, store, model)
            if reply is not None:
                print("RESPOSTA:", reply)


if __name__ == "__main__":
    main()
