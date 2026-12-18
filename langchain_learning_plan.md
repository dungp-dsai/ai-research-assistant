# LangChain and LangGraph roadmap for the AI Research Assistant

## 1. LangChain fundamentals and single-paper Q&A

- [x] 001 — Chat model invocation, response text and metadata
- [x] 002 — System, human and AI message roles
- [x] 003 — Message history, follow-up questions and session isolation
- [x] 004 — Reusable text prompts with `PromptTemplate`
- [x] 005 — Role-based chat prompts with `ChatPromptTemplate`
- [x] 006 — Few-shot prompting and example selection for missing evidence
- [x] 007 — Output parsers, empty responses and malformed answers
- [x] 008 — Structured findings with Pydantic and schema validation
- [x] 009 — The Runnable interface and LangChain Expression Language (LCEL)
- [ ] 010 — Sequential validation and inference with `RunnableSequence`
- [ ] 011 — Parallel extraction of objectives and limitations with `RunnableParallel`
- [ ] 012 — Input transformation and source preservation with `RunnableLambda` and `RunnablePassthrough`
- [ ] 013 — Missing-evidence routing with `RunnableBranch`
- [ ] 014 — Synchronous, asynchronous and batch execution with bounded concurrency
- [ ] 015 — Token streaming, event streams and cancellation
- [ ] 016 — Per-request configuration, configurable fields and alternatives
- [ ] 017 — Callbacks, lifecycle events and request correlation
- [ ] 018 — Retry policies, backoff and model fallbacks
- [ ] 019 — Single-paper CLI with token budgets, response caching and cache invalidation

## 2. Retrieval-augmented generation and citations

- [ ] 020 — LangChain documents, stable source IDs, versions and provenance
- [ ] 021 — Document loaders, lazy ingestion and unreadable files
- [ ] 022 — Chunk boundaries, overlap and section references
- [ ] 023 — Embeddings, vector dimensions and similarity metrics
- [ ] 024 — Vector stores, upserts and deletion by chunk ID
- [ ] 025 — Similarity search and maximal marginal relevance (MMR)
- [ ] 026 — Retriever interfaces, ranked results and empty collections
- [ ] 027 — Metadata filtering by collection, year and document version
- [ ] 028 — Sparse retrieval with BM25 and dense semantic retrieval
- [ ] 029 — Hybrid retrieval, rank fusion and deduplication
- [ ] 030 — Multi-query retrieval and query budgets
- [ ] 031 — Parent-document retrieval and surrounding context
- [ ] 032 — Contextual compression with source attribution
- [ ] 033 — Reranking and distractor rejection
- [ ] 034 — Incremental indexing, duplicate detection and stale chunk removal
- [ ] 035 — Grounded RAG with passage citations and abstention
- [ ] 036 — Conversational RAG, question rewriting and history isolation
- [ ] 037 — Multimodal retrieval from PDF text, tables and figures
- [ ] 038 — Retrieval evaluation with recall@k, citation accuracy and unanswerable questions

## 3. LangChain tools, agents and context

- [ ] 039 — Tool definitions, descriptions and argument schemas
- [ ] 040 — Tool binding, tool choice and model capabilities
- [ ] 041 — Parallel tool calls, call IDs and `ToolMessage` correlation
- [ ] 042 — Tool execution, validation errors and service failures
- [ ] 043 — Custom literature search tools and normalized paper metadata
- [ ] 044 — `ToolRuntime`, injected dependencies and trusted user context
- [ ] 045 — Model Context Protocol (MCP) clients and local tool discovery
- [ ] 046 — `create_agent`, the model–tool loop and stopping conditions
- [ ] 047 — Agent state, runtime context and persistent memory
- [ ] 048 — Custom middleware, model hooks and tool-call limits
- [ ] 049 — Dynamic model selection by capability, cost and task
- [ ] 050 — Dynamic tool selection and permission checks
- [ ] 051 — Structured agent responses with `ProviderStrategy` and `ToolStrategy`
- [ ] 052 — Short-term memory, message trimming and valid tool history
- [ ] 053 — Long-term memory and user-specific research preferences
- [ ] 054 — Conversation summarization with source IDs and unresolved questions
- [ ] 055 — Guardrails for untrusted papers and tool results
- [ ] 056 — Human approval before report export
- [ ] 057 — Agent progress streams and private context filtering
- [ ] 058 — Agent trajectory evaluation with scripted models and tool side-effect checks

## 4. LangGraph workflow design and execution

- [ ] 059 — Workflow decomposition and `StateGraph`
- [ ] 060 — State schemas with `TypedDict`, dataclasses and Pydantic
- [ ] 061 — Nodes, partial state updates and isolated node tests
- [ ] 062 — Edges, `START`, `END` and reachable paths
- [ ] 063 — Conditional edges and clarification routes
- [ ] 064 — Reducers, concurrent state updates and `Overwrite`
- [ ] 065 — `MessagesState`, `add_messages` and message replacement by ID
- [ ] 066 — Graph compilation and topology validation
- [ ] 067 — Input, output and private state schemas
- [ ] 068 — Runtime context, configuration and dependency injection
- [ ] 069 — Sequential retrieval, synthesis and review
- [ ] 070 — Parallel branches, synchronization and partial failures
- [ ] 071 — Fan-out, fan-in and deterministic evidence aggregation
- [ ] 072 — Dynamic paper assignment with `Send`
- [ ] 073 — State updates and routing with `Command`
- [ ] 074 — Cycles, termination conditions and recursion limits
- [ ] 075 — Subgraphs, shared state and schema translation
- [ ] 076 — Graph visualization and route debugging
- [ ] 077 — Pregel supersteps, parallel writes and state visibility
- [ ] 078 — Functional API entrypoints and tasks compared with Graph API workflows

## 5. LangGraph persistence, human review and recovery

- [ ] 079 — Checkpointers and checkpoint boundaries
- [ ] 080 — Thread IDs and isolated review sessions
- [ ] 081 — State snapshots, history and failure diagnosis
- [ ] 082 — Persistent checkpoint storage with SQLite and PostgreSQL
- [ ] 083 — Durable execution, deterministic replay and durability modes
- [ ] 084 — Dynamic interrupts and review payloads
- [ ] 085 — Resuming the correct thread with `Command`
- [ ] 086 — Human approval, edits and rejection paths
- [ ] 087 — State inspection, corrections and reducer behavior
- [ ] 088 — Time travel and replay from a checkpoint
- [ ] 089 — State forks for comparing review strategies
- [ ] 090 — Stores, namespaces and user data isolation
- [ ] 091 — Cross-thread memory and saved preferences
- [ ] 092 — Semantic memory search within authorized collections
- [ ] 093 — Streaming modes for state, updates and messages
- [ ] 094 — Custom progress events for long reviews
- [ ] 095 — Nested streams and subgraph attribution
- [ ] 096 — Node retries, timeouts and error handlers
- [ ] 097 — Idempotent side effects and duplicate report prevention
- [ ] 098 — Node caching, cache keys and evidence freshness
- [ ] 099 — Graph integration tests for interruption, process restart and safe resumption

## 6. Research workflows and multi-agent systems

- [ ] 100 — Prompt chaining from evidence extraction to synthesis
- [ ] 101 — Routing factual lookups and multi-paper questions
- [ ] 102 — Parallel methods and limitations reviews
- [ ] 103 — Orchestrator–worker research plans and task tracking
- [ ] 104 — Evaluator–optimizer loops with bounded revisions
- [ ] 105 — ReAct agents and observation-driven search
- [ ] 106 — Planning, execution and replanning after missing sources
- [ ] 107 — Reflection and evidence-based correction of numerical claims
- [ ] 108 — Adaptive RAG and retrieval depth
- [ ] 109 — Corrective RAG for irrelevant search results
- [ ] 110 — Agentic RAG with evidence thresholds and search budgets
- [ ] 111 — Multi-agent review and conflicting assessments
- [ ] 112 — Supervisor routing and stalled delegation
- [ ] 113 — Agent handoffs and context isolation
- [ ] 114 — Agent skills and progressive disclosure of instructions
- [ ] 115 — Research reports with claim-level citations, limitations and evidence gaps

## 7. Evaluation, observability and model providers

- [ ] 116 — LangSmith traces, nested runs and sensitive data redaction
- [ ] 117 — Versioned evaluation datasets and held-out research questions
- [ ] 118 — Custom evaluators for groundedness, citation validity and numerical accuracy
- [ ] 119 — LLM judges, human calibration and disagreement analysis
- [ ] 120 — Regression tests for prompts, retrievers and agent behavior
- [ ] 121 — Token usage, cost per report and latency budgets
- [ ] 122 — Provider abstraction for local models, Gemini and Amazon Bedrock
- [ ] 123 — Bedrock chat requests, content blocks and throttling with a stubbed client
- [ ] 124 — Bedrock embeddings and index compatibility with recorded vectors
- [ ] 125 — Cross-provider contract tests for tool calls, structured output and failures

## 8. Local AWS deployment with Floci and Docker Compose

- [ ] 126 — Floci service checks, local-only endpoints and dummy credentials
- [ ] 127 — S3 storage for versioned papers, checksums and reports
- [ ] 128 — DynamoDB job state, ownership and conditional writes
- [ ] 129 — Secrets management, least-privilege IAM policies and credential redaction
- [ ] 130 — HTTP API for paper submission, job status and report access
- [ ] 131 — Reproducible container builds, non-root execution and readiness checks
- [ ] 132 — Repeatable local resource provisioning and API deployment
- [ ] 133 — Correlated logs, metrics and traces across the API, graph and storage
- [ ] 134 — Cross-user access controls and prompt injection defenses
- [ ] 135 — End-to-end API verification with persisted reports and service restarts

## 9. Asynchronous jobs and release automation

- [ ] 136 — SQS job submission, containerized LangGraph workers and acknowledgments
- [ ] 137 — At-least-once delivery, duplicate jobs and idempotent publication
- [ ] 138 — Unsent jobs, dead-letter queues and redrive after repair
- [ ] 139 — Local Lambda packaging and invocation for submission and status handlers
- [ ] 140 — API Gateway proxy integration, authorization and HTTP error contracts
- [ ] 141 — Infrastructure as code and repeatable local stack creation
- [ ] 142 — Continuous integration with unit tests, evaluations and deployment smoke tests
- [ ] 143 — Versioned releases and rollback without job loss
- [ ] 144 — Worker interruption, queue backlog and checkpoint recovery
- [ ] 145 — Local AWS release rehearsal from a clean checkout through teardown

## 10. Diagnosing and tuning a running assistant

- [ ] 146 — Trace-based diagnosis of retrieval, prompt, tool and model failures
- [ ] 147 — Reproducible failure cases from sanitized traces and deterministic fixtures
- [ ] 148 — Context engineering with dynamic prompts, message selection and tool result trimming
- [ ] 149 — Middleware ordering and interactions between retries, limits and approval checks
- [ ] 150 — Custom LangGraph tool loops with `ToolNode` and `tools_condition`
- [ ] 151 — Backpressure, rate limits and cancellation under concurrent research requests
- [ ] 152 — Side-by-side evaluation of a fixed workflow, a single agent and a multi-agent system

## 11. Maintaining long-running LangGraph applications

- [ ] 153 — Concurrent requests on the same thread and stale approval handling
- [ ] 154 — Parallel interrupts and matching decisions to pending reviews
- [ ] 155 — Subgraph checkpoint scope and memory isolation between invocations
- [ ] 156 — Checkpoint retention, memory deletion and user data lifecycle
- [ ] 157 — Backward-compatible graph state and checkpoint schema evolution
- [ ] 158 — Node renames, routing changes and paused threads across releases
- [ ] 159 — LangChain and LangGraph dependency upgrades with compatibility tests
- [ ] 160 — End-to-end upgrade and rollback with in-flight reviews and exactly one published report
