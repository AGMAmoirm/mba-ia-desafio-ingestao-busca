import os

from langchain_google_genai import ChatGoogleGenerativeAI

from search import answer
from settings import open_store


def main():
    store = open_store()
    model = ChatGoogleGenerativeAI(model=os.getenv("GEMINI_CHAT_MODEL", "gemini-3.1-flash-lite"), temperature=0)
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
            print("RESPOSTA:", answer(question, store, model))


if __name__ == "__main__":
    main()
