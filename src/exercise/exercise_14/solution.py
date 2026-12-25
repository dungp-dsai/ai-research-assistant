import asyncio
import time

from langchain_core.runnables import RunnableLambda

EXCERPTS = {
    "paper-a": "Recall improved.",
    "paper-b": "Precision fell.",
    "paper-c": "Accuracy held steady.",
}

def lookup_excerpt(paper_id: str):
    time.sleep(0.02)
    return EXCERPTS.get(paper_id, "No excerpt found.")

async def alookup_excerpt(paper_id: str):
    await asyncio.sleep(0.02)
    return EXCERPTS.get(paper_id, "No excerpt found.")

def build_lookup():
    return RunnableLambda(lookup_excerpt, afunc=alookup_excerpt)

def fetch_batch(lookup: RunnableLambda, paper_ids: list, limit: int):
    return lookup.batch(paper_ids, config={"max_concurrency": limit})

async def afetch_batch(lookup: RunnableLambda, paper_ids: list, limit: int):
    return await lookup.abatch(paper_ids, config={"max_concurrency": limit})

async def preview_async(lookup: RunnableLambda, paper_ids: list):
    print("Async one", await lookup.ainvoke(paper_ids[0]))
    print("Async batch", await afetch_batch(lookup, paper_ids, 2))

def main():
    lookup = build_lookup()
    paper_ids = ["paper-b", "paper-a", "paper-c"]
    print("Sync one", lookup.invoke(paper_ids[0]))
    print("Sync batch", fetch_batch(lookup, paper_ids, 2))
    asyncio.run(preview_async(lookup, paper_ids))

if __name__ == "__main__":
    main()