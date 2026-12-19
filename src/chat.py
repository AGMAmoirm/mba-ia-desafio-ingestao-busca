import os

from langchain_openai import ChatOpenAI

from search import answer
from settings import open_store


def main():
    store = open_store()
    model = ChatOpenAI(model=os.getenv("OPENAI_CHAT_MODEL", "gpt-6.1-terra"))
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
