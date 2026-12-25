import asyncio
import runpy
import time
from pathlib import Path
from threading import Lock

import pytest
from langchain_core.runnables import RunnableLambda
from pytest_socket import disable_socket, enable_socket

SCRIPT = Path(__file__).with_name("solution.py")
COMMON_ERRORS = (
    AttributeError, ImportError, KeyError, NameError, RuntimeError, SyntaxError, TypeError, ValueError,
)


def fail(step, target, inputs, expected, observed, reason, hint):
    pytest.fail(
        f"Exercise 014 · Step {step} · {target} · Input {inputs!r}\n"
        f"Expected {expected}. Observed {observed}.\n"
        f"{reason}\n👉 Check {hint}.",
        pytrace=False,
    )


@pytest.fixture
def learner(request, capsys):
    if not SCRIPT.is_file():
        fail(1, "solution.py", "import", "a learner file", "a missing file",
             "The tests load your lookup from this file.", "the path in Step 1")
    try:
        module = request.getfixturevalue("solution")
    except COMMON_ERRORS as error:
        fail("1–5", "solution.py", "import", "an importable file",
             f"{type(error).__name__}: {error}", "The tests need to load your functions.",
             "the reported line in the corresponding code block")
    # The event loop wakes itself using a Unix socket pair. Keep internet sockets blocked.
    enable_socket()
    disable_socket(allow_unix_socket=True)
    output = capsys.readouterr().out
    if output:
        fail(5, "solution.py", "import", "no printed lines", repr(output[:180]),
             "Callers should be able to import the lookup quietly.", "the final __name__ guard")
    return module


def check(step, target, inputs, action, expected, reason, hint):
    try:
        observed = action()
    except COMMON_ERRORS as error:
        description = f"{type(error).__name__}: {error}"
    else:
        if observed == expected:
            return
        description = repr(observed)
    fail(step, target, inputs, repr(expected), description, reason, hint)


@pytest.mark.parametrize("paper_id, expected", [
    ("paper-c", "Accuracy held steady."),
    ("paper-missing", "No excerpt found."),
])
@pytest.mark.parametrize("method", ["invoke", "ainvoke"])
def test_single_lookup(learner, method, paper_id, expected, monkeypatch):
    waits = []

    def sync_sleep(seconds):
        waits.append("sync")

    async def async_sleep(seconds):
        waits.append("async")

    monkeypatch.setattr(time, "sleep", sync_sleep)
    monkeypatch.setattr(asyncio, "sleep", async_sleep)

    def run():
        lookup = learner.build_lookup()
        result = getattr(lookup, method)(paper_id)
        if method == "ainvoke":
            result = asyncio.run(result)
        return result, waits

    path = "async" if method == "ainvoke" else "sync"
    check(
        "2–3", f"build_lookup().{method}()", paper_id, run, (expected, [path]),
        "The pair shows the excerpt and which wait ran.",
        "the dictionary fallback and which function you supplied as afunc",
    )


def run_batch(learner, method, lookup, ids, limit):
    if method == "batch":
        return learner.fetch_batch(lookup, ids, limit)
    return asyncio.run(learner.afetch_batch(lookup, ids, limit))


@pytest.mark.parametrize("method", ["batch", "abatch"])
@pytest.mark.parametrize("limit", [1, 2])
def test_batch_order_and_concurrency(learner, method, limit):
    lock = Lock()
    active = 0
    peak = 0
    submissions = []

    def start():
        nonlocal active, peak
        with lock:
            active += 1
            peak = max(peak, active)

    def finish():
        nonlocal active
        with lock:
            active -= 1

    def sync_lookup(paper_id):
        start()
        try:
            time.sleep(0.05)
            return f"sync {paper_id}"
        finally:
            finish()

    async def async_lookup(paper_id):
        start()
        try:
            await asyncio.sleep(0.05)
            return f"async {paper_id}"
        finally:
            finish()

    class ObservedLookup(RunnableLambda):
        def batch(self, inputs, config=None, **kwargs):
            submissions.append("batch")
            return super().batch(inputs, config=config, **kwargs)

        async def abatch(self, inputs, config=None, **kwargs):
            submissions.append("abatch")
            return await super().abatch(inputs, config=config, **kwargs)

    lookup = ObservedLookup(sync_lookup, afunc=async_lookup)
    ids = ["paper-c", "paper-missing", "paper-a", "paper-b"]
    prefix = "async" if method == "abatch" else "sync"

    def observe():
        results = run_batch(learner, method, lookup, ids.copy(), limit)
        return results, peak, submissions

    check(
        4, "afetch_batch()" if method == "abatch" else "fetch_batch()",
        (ids, limit), observe, ([f"{prefix} {i}" for i in ids], limit, [method]),
        "The three values show results in input order, the peak active count and the method used.",
        "the batch method, its config dictionary and the caller's limit",
    )


def test_empty_batches(learner):
    def run():
        lookup = learner.build_lookup()
        return [run_batch(learner, method, lookup, [], 2) for method in ("batch", "abatch")]

    check(4, "fetch_batch() and afetch_batch()", [], run, [[], []],
          "An empty request has no excerpt results.", "what each batch call returns")


def test_terminal_example(learner, monkeypatch, capsys):
    batch_calls = []
    batch = RunnableLambda.batch
    abatch = RunnableLambda.abatch

    def observe_batch(self, inputs, *args, **kwargs):
        batch_calls.append(("batch", inputs))
        return batch(self, inputs, *args, **kwargs)

    async def observe_abatch(self, inputs, *args, **kwargs):
        batch_calls.append(("abatch", inputs))
        return await abatch(self, inputs, *args, **kwargs)

    monkeypatch.setattr(RunnableLambda, "batch", observe_batch)
    monkeypatch.setattr(RunnableLambda, "abatch", observe_abatch)
    ids = ["paper-b", "paper-a", "paper-c"]
    results = ["Precision fell.", "Recall improved.", "Accuracy held steady."]

    def run():
        runpy.run_path(str(SCRIPT), run_name="__main__")
        return capsys.readouterr().out.splitlines(), batch_calls

    check(
        5, "solution.py", ids, run,
        (["Sync one Precision fell.", f"Sync batch {results}",
          "Async one Precision fell.", f"Async batch {results}"],
         [("batch", ids), ("abatch", ids)]),
        "The pair shows the printed results and the real batch calls that supplied the lists.",
        "the entry point, the sample IDs and the calls to both batch helpers",
    )
