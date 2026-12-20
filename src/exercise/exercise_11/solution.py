from typing import Any


from langchain_core.runnables import RunnableLambda, RunnableParallel

def extract_field(abstract: str, label: str):
    for line in abstract.splitlines():
        heading, separator, text = line.partition(":")
        if separator and heading.strip() == label:
            return text.strip() or None
    return None

def build_review():
    objective = RunnableLambda(
        lambda abstract: extract_field(abstract, "Objective")
    )
    limitations = RunnableLambda(
        lambda abstract: extract_field(abstract, "Limitations")
    )
    return RunnableParallel[Any](objective=objective, limitations=limitations)

def main():
    review = build_review()
    complete = "Objective: Compare two reading schedules.\nLimitations: One classroom."
    incomplete = "Objective: Measure reading time."

    print(review.invoke(complete))
    print(review.invoke(incomplete))

if __name__ == "__main__":
    main()