from langchain_core.runnables import RunnableBranch
from collections.abc import Callable

def is_missing(record: dict):
    text = record.get("clean_excerpt") or ""
    return text.strip() == ""

def quote_excerpt(record: dict):
    return f'{record["source"]}: "{record["clean_excerpt"]}"'

def build_router(quote: Callable):
    return RunnableBranch(
        (is_missing, lambda record: "No evidence available."),
        quote,
    )

def main():
    router = build_router(quote=quote_excerpt)
    present = {"source": "paper-a", "clean_excerpt": "Recall improved."}
    blank =  {"source": "paper-b", "clean_excerpt": ""}
    print(router.invoke(present))
    print(router.invoke(blank))

if __name__ == "__main__":
    main()