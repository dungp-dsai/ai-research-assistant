from langchain_core.runnables import RunnableLambda, RunnablePassthrough

def prepare_excerpt(record: dict):
    exceprt = record["excerpt"]
    return " ".join(exceprt.split())

def build_record_chain():
    cleanup = RunnableLambda(prepare_excerpt)
    return RunnablePassthrough.assign(clean_excerpt=cleanup)

def main():
    chain = build_record_chain()
    first = {"source": "paper-a", "page": 7, "excerpt": "Recall\n improved."}
    second = {"source": "paper-b", "page": 2, "excerpt": "Recall improved."}

    print(chain.invoke(first))
    print(chain.invoke(second))

if __name__ == "__main__":
    main()