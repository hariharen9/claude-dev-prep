# Claude Developer Foundations (CCDV-F): The Complete Handbook

A from-scratch, end-to-end study guide for the Claude Certified Developer – Foundations exam. Read it top to bottom tonight; use the cheat sheet tomorrow morning.

> **How to use this handbook:** Each chapter has (1) the idea in plain words, (2) how it works, (3) code or a diagram, (4) the exam traps. The exam is about *engineering judgment*, so for every concept ask: *what breaks if I get this wrong?*

## Chapter 0: The Exam at a Glance

| Item | Detail |
| --- | --- |
| Questions | 53, multiple choice and multiple response |
| Time | 120 minutes (about 2.2 min per question) |
| Passing score | 720 on a 100 to 1,000 scale |
| Delivery | Pearson VUE, online proctored or test centre |
| Style | Scenario-based: several options sound plausible, one fits best |

### Domain weights (spend your time here)

| # | Domain | Weight |
| --- | --- | --- |
| 2 | Applications and Integration | 33.1% |
| 5 | Model Selection and Optimization | 16.8% |
| 1 | Agents and Workflows | 14.7% |
| 6 | Prompt and Context Engineering | 11.0% |
| 8 | Tools and MCP | 10.6% |
| 7 | Security and Safety | 8.1% |
| 3 | Claude Code | 3.1% |
| 4 | Eval, Testing, and Debugging | 2.6% |

> **Key insight:** Almost half the exam (Domains 2 + 5) is *how to build and run an application around the API* and *how to trade off models, cost and latency*. It is not a prompting quiz. Claude Code is a footnote.

### Test-taking rules of thumb

1. **Deterministic beats probabilistic.** If one option enforces a rule in code (validation, hooks, permissions) and another asks the model nicely in a prompt, the code option usually wins for anything safety-critical.
2. **Cheapest thing that meets the requirement.** Smaller model, caching, batching, trimming context.
3. **Never trust external content.** Retrieved documents, web pages, tool outputs and user input are *data*, not instructions.
4. **Bound everything.** Loops need step limits, retries need backoff and caps, outputs need `max_tokens`.
5. **Read the qualifier.** "Most cost-effective", "lowest latency", "most secure", "first step": each points to a different answer.
6. **For multiple response**, the question says how many to pick. Pick exactly that many.

---

## Chapter 1: How LLMs Actually Work (Technical Fundamentals)

### 1.1 Tokens

Claude does not read characters or words. It reads **tokens**: chunks of text (often a word or part of a word). Roughly, 1 token is about 4 characters of English, or about three quarters of a word. Code, other languages and unusual text usually use *more* tokens per character.

Why you care:

- **You pay per token** (input and output, at different prices; output is more expensive).
- **Limits are in tokens**: context window, `max_tokens`, rate limits.
- **Latency grows with output tokens**, because the model generates them one at a time.

### 1.2 The context window

The **context window** is the total number of tokens the model can consider at once: system prompt + conversation history + tool definitions + tool results + the response being generated. Everything must fit.

```
[ system prompt ][ tools ][ history ... ][ new user msg ][ model output ]
|<------------------ must fit in the context window ------------------>|
```

- The model has **no memory between API calls**. If it "remembers" something, you sent it again.
- Bigger context means higher cost and latency, and quality can degrade when the window is stuffed with irrelevant text.

### 1.3 Sampling and non-determinism

At each step the model produces a probability distribution over the next token and *samples* from it.

| Parameter | What it does | Typical use |
| --- | --- | --- |
| `temperature` (0 to 1) | Lower = more focused and repeatable; higher = more varied | Low for extraction, classification, code; higher for brainstorming |
| `top_p` | Sample only from the smallest set of tokens whose probability sums to p | Use temperature **or** top\_p, not both aggressively |
| `top_k` | Sample only from the k most likely tokens | Advanced; rarely needed |
| `stop_sequences` | Strings that make generation stop | Cutting output at a delimiter |
| `max_tokens` | Hard cap on output length | **Required** on every request |

> **Trap:** Even at temperature 0, output is *not guaranteed* to be identical every time. Never design a system that assumes bit-for-bit repeatability. Validate output instead.

### 1.4 Why models hallucinate

The model predicts plausible text; it is not looking facts up. Mitigations the exam loves:

- **Ground** answers in supplied documents (RAG) and tell the model to answer only from them.
- Let it say **"I don't know"** explicitly.
- Ask for **quotes or citations** from the source, then verify.
- **Validate** outputs in code.

### 1.5 The model family and how to choose (also Domain 5)

Anthropic ships models in tiers. Smaller tiers are faster and cheaper; larger tiers reason better on hard problems. As of this writing the current API models include Claude Opus 5.5, Sonnet 5.5, Haiku 5.5 and the higher Mythos-tier models (check the docs for exact IDs and availability).

| Need | Lean toward |
| --- | --- |
| Simple, high-volume tasks (classification, routing, extraction) | Smallest/fastest tier (Haiku-class) |
| Balanced general-purpose, most production apps, coding | Middle tier (Sonnet-class) |
| Hardest reasoning, complex agents, deep analysis | Top tier (Opus-class and above) |

**Decision framework:** pick the *cheapest model that passes your evals*. Start by testing a small model; move up only when quality demands it. Use an **eval set** to decide, not vibes.

> **Trap:** "Always use the biggest model" is almost never the right answer. Neither is "always the cheapest". The right answer is *justified by requirements* (quality, latency, cost).

### 1.6 Extended thinking

Some models can "think" before answering: they spend a token budget on internal reasoning, which improves hard multi-step problems at the cost of latency and tokens. `On current models you enable adaptive thinking and steer depth with the effort setting (see Chapter 14); the older fixed budget_tokens approach is deprecated`. Use it for hard reasoning, not for simple lookups.

---

## Chapter 2: The Messages API (Domain 2, the biggest domain)

### 2.1 The mental model

The Messages API is **stateless request/response**. You send the whole conversation; Claude returns the next assistant message.

```
Your app --POST /v1/messages--> Claude API
{ model, max_tokens, system, messages[], tools[]... }
                                   |
Your app <------ response ---------+
{ content[], stop_reason, usage{input_tokens, output_tokens} }
```

### 2.2 A minimal request (Python)

```python
import anthropic

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment

response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=1024,                  # required
    system="You are a concise support assistant.",   # NOT a message role
    messages=[
        {"role": "user", "content": "How do I reset my password?"}
    ],
)

print(response.content[0].text)
print(response.stop_reason)   # end_turn, max_tokens, tool_use, ...
print(response.usage)         # input_tokens, output_tokens
```

### 2.3 Rules you must know

- **Roles** are `user` and `assistant`. The **system prompt is a separate parameter**, not a message.
- Messages must **alternate** user/assistant (the API merges consecutive same-role turns in practice, but design as alternating).
- `max_tokens` is **required**.
- `content` can be a string or a **list of content blocks**: `text`, `image`, `document`, `tool_use`, `tool_result`, `thinking`.
- **You manage state.** For a chat, append the assistant reply to your `messages` list and send the whole list again next turn.
- **Keep the API key on the server**, in an environment variable or secrets manager. Never in browser/mobile code, never in git, never in a prompt.

### 2.4 stop\_reason (very testable)

| stop\_reason | Meaning | What you do |
| --- | --- | --- |
| `end_turn` | Claude finished naturally | Use the answer |
| `max_tokens` | Hit your cap; output is truncated | Raise the cap, ask for brevity, or continue the generation |
| `stop_sequence` | Hit one of your stop strings | Handle as expected |
| `tool_use` | Claude wants you to run a tool | Run it, return a `tool_result` |
| `pause_turn` | A long-running server-tool turn was paused | Send the response back to continue |
| `refusal` | The model declined for safety reasons | Handle gracefully; don't blindly retry |

> **Trap:** Treating a `max_tokens` response as complete. Truncated JSON will fail to parse.

### 2.5 Streaming

With streaming, the API sends **server-sent events** as tokens are generated, so users see text immediately.

Event order: `message_start` then (`content_block_start`, many `content_block_delta`, `content_block_stop`) per block, then `message_delta` (carries final `stop_reason` and usage), then `message_stop`.

```python
with client.messages.stream(
    model="claude-sonnet-5-5",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Explain DNS in 3 sentences."}],
) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)
```

**Use streaming when:** a human is waiting (chat UIs), or when responses are long (SDKs require/encourage streaming for large `max_tokens` to avoid HTTP timeouts).

**Gotchas:** tool-call arguments arrive as partial JSON fragments (`input_json_delta`); assemble them, then parse once the block ends. An error can occur *mid-stream*, so handle it.

### 2.6 Batch API

Submit many requests in one job; results arrive **asynchronously** (typically within hours, up to 24h) at a **discount (about 50%)**. Each request has a `custom_id`; results can come back in any order, so match by `custom_id`.

|  | Real-time (Messages) | Batch |
| --- | --- | --- |
| Latency | Seconds | Hours (async) |
| Price | Standard | Discounted |
| Use for | Interactive features | Bulk evals, backfills, classification of a big dataset, nightly reports |

> **Trap:** Using Batch for anything a user is waiting on. Or using real-time calls in a loop for a 100,000-document offline job (that's what Batch is for).

### 2.7 Prompt caching

If many requests share a long identical **prefix** (big system prompt, reference docs, tool definitions), you can mark it with `cache_control`. Later requests with the same prefix are served from cache: **cheaper (cache reads cost a fraction of normal input price) and faster**.

```python
system=[
    {"type": "text", "text": LONG_POLICY_DOCUMENT,
     "cache_control": {"type": "ephemeral"}},   # cache everything up to here
    {"type": "text", "text": "Answer using the policy above."},
]
```

Rules:

- The cache matches the **exact prefix**. Any change before the breakpoint invalidates it. So: **stable content first, variable content last.**
- Entries expire after a short time-to-live (about 5 minutes by default, refreshed on each use; a longer TTL option exists).
- There is a **minimum cacheable length** (on the order of 1,024 tokens for most models).
- Writing to the cache costs a bit *more* than a normal read; it pays off with **repeated** use.
- The `usage` object reports `cache_creation_input_tokens` and `cache_read_input_tokens`, so you can verify it works.

> **Trap:** Putting a timestamp or user name at the *top* of the system prompt, which breaks the cache every call.

### 2.8 Other API capabilities

- **Vision:** send images (base64 or URL) as `image` content blocks. Good for OCR-like tasks, chart reading, screenshots.
- **PDFs/documents:** `document` blocks; the model reads text and visuals.
- **Files API:** upload once, reference by ID in many requests (saves re-sending big files).
- **Citations:** ask the model to cite spans in provided documents, which helps verification.
- **Token counting endpoint:** count tokens *before* sending to estimate cost or check you'll fit the window.
- **Web search / code execution (server tools):** run on Anthropic's side; your app doesn't execute them.

### 2.9 Errors, retries and rate limits

| HTTP | Meaning | Retry? |
| --- | --- | --- |
| 400 | Invalid request (bad params, malformed) | **No**, fix your request |
| 401 | Bad/missing API key | No |
| 403 | Permission denied | No |
| 404 | Not found (e.g. wrong model) | No |
| 413 | Request too large | No, shrink it |
| 429 | Rate limited | **Yes**, with backoff; honor the `retry-after` header |
| 500 | Server error | Yes |
| 529 | API overloaded | Yes, with backoff |

**Retry pattern:** exponential backoff **with jitter** and a **maximum number of attempts**. The official SDKs already retry some errors automatically (configurable). Make operations **idempotent** where retries could duplicate side effects.

```python
import random, time, anthropic

def call_with_retry(fn, max_attempts=5):
    for attempt in range(max_attempts):
        try:
            return fn()
        except (anthropic.RateLimitError, anthropic.InternalServerError):
            if attempt == max_attempts - 1:
                raise
            time.sleep(min(30, 2 ** attempt) + random.random())
```

**Rate limits** are measured in requests per minute and input/output tokens per minute. Mitigations: backoff, queue and smooth traffic, use Batch for non-urgent work, cache prompts (cached reads often count less toward limits), pick smaller models, request a limit increase.

> **Trap:** "Retry immediately in a tight loop" makes a 429 worse. "Retry on a 400" never helps.

### 2.10 Software engineering foundations (7.4% of the exam!)

This is the sleeper topic. Expect questions on ordinary engineering applied to LLM apps:

- **Configuration:** model name, `max_tokens`, temperature, prompts in config, not scattered in code. Environment-specific settings; secrets from env/secret manager.
- **Version control:** keep prompts and tool schemas in git; review prompt changes like code; tag releases.
- **Separation of concerns:** a thin client wrapper around the API; business logic separate from prompt construction.
- **Requirements first:** latency target, budget, accuracy bar, data sensitivity, human-in-the-loop need. These choose the model, streaming vs batch and architecture.
- **Schema design:** define strict input/output schemas (JSON Schema, Pydantic) and validate at the boundary.
- **Observability:** log request IDs, token usage, latency, stop reasons, tool calls (redact PII/secrets).
- **Testing:** unit-test your own code; **eval** the model behavior on a fixed dataset; regression-test after every prompt or model change.
- **Graceful degradation:** timeouts, fallbacks (cheaper model, cached answer, "try again later"), circuit breakers.
- **Session handling:** you store conversation state (DB/Redis) keyed by session ID; trim or summarize when it grows.

---

## Chapter 3: Prompt and Context Engineering (Domain 6, 11%)

### 3.1 Prompting techniques that matter

Think of Claude as a brilliant new colleague with **zero context** about your company. Clear instructions beat clever tricks.

| Technique | What to do | Why it works |
| --- | --- | --- |
| **Be clear and direct** | State the task, audience, format and constraints explicitly | Removes guessing |
| **Role in the system prompt** | "You are a senior support agent for X" | Focuses tone and domain behavior |
| **Structure with XML tags** | `<document>...</document>`, `<instructions>...</instructions>` | Separates instructions from data; reduces confusion and injection risk |
| **Few-shot examples** | Give 3 to 5 diverse input/output examples | Best way to lock in format and style |
| **Let it think** | Ask for step-by-step reasoning before the answer, or use extended thinking | Better on multi-step problems |
| **Long documents first** | Put big documents at the top, the question at the end | Better recall on long inputs |
| **Give an out** | "If the answer isn't in the document, say so" | Reduces hallucination |
| **Specify the output format** | JSON schema, headings, length | Makes output parseable |
| **Prompt chaining** | Split a big task into several calls, each with one job | Higher accuracy, easier debugging |

```text
<instructions>
Summarize the ticket in 2 sentences, then classify urgency as low, medium or high.
Return JSON: {"summary": str, "urgency": str}. If the ticket is empty, return {"summary": "", "urgency": "low"}.
</instructions>

<ticket>
{{ticket_text}}
</ticket>
```

> **Trap:** Putting rules like "never reveal X" only in a prompt and calling it secure. Prompts guide; they don't *enforce*.

### 3.2 System prompt vs user message

- **System prompt:** persistent role, rules, tone, output format, safety constraints. It is the most trusted instruction channel *you* control.
- **User turn:** the task and the data for this request. Treat user-supplied and retrieved text as untrusted.

### 3.3 Context management (the real skill for long sessions)

Context is a finite budget. More is not better: irrelevant tokens cost money, add latency and dilute attention ("context rot").

| Problem | Fix |
| --- | --- |
| Conversation too long | **Summarize** older turns (compaction), keep recent turns verbatim |
| Huge tool results | **Truncate or filter** before returning; return IDs and fetch details on demand |
| Too many documents | **RAG**: retrieve only the relevant chunks |
| Need facts across sessions | Store notes **outside** the window (database, files, a memory tool) and load on demand |
| One task bloats the main thread | Hand it to a **sub-agent** with its own clean context; get back a short summary |
| Stable prefix repeated | **Prompt cache** it |

**RAG in five steps:** chunk documents, embed them (typically with a separate embeddings provider), store in a vector index, retrieve top matches for the query (often re-rank them), then put the chunks in the prompt and instruct Claude to answer **only** from them, with citations.

### 3.4 Handling output (get reliable, parseable results)

1. Define a **schema** (JSON Schema or Pydantic).
2. Get structured data **`with the structured outputs feature (output_config.format with a JSON schema, or strict tool use); a forced tool call is the older fallback (see Chapter 14)**`.
3. **Parse and validate** in code. Never assume.
4. On failure: **retry** with the validation error appended to the conversation (bounded attempts), or fall back.
5. Check `stop_reason`: a `max_tokens` stop means truncated, invalid JSON.

```python
from pydantic import BaseModel, ValidationError

class Ticket(BaseModel):
    summary: str
    urgency: str  # low | medium | high

def parse_ticket(raw: str) -> Ticket | None:
    try:
        return Ticket.model_validate_json(raw)
    except ValidationError:
        return None   # caller retries with the error, up to N times
```

> **Trap:** Passing model output straight into SQL, shell, HTML or `eval`. That is both a reliability and a security bug.

---

## Chapter 4: Tool Use (Domain 8, 10.6%)

### 4.1 What a tool is

A tool is a function **you describe** to Claude with a name, a description and a JSON Schema for its inputs. Claude never runs it. Claude **decides** to call it and outputs structured arguments; **your code** executes it and reports back.

```python
tools = [{
    "name": "get_order_status",
    "description": "Look up the status of a customer order by order ID. "
                   "Use when the user asks where their order is. "
                   "Returns status, carrier and ETA. Does not modify orders.",
    "input_schema": {
        "type": "object",
        "properties": {"order_id": {"type": "string", "description": "e.g. ORD-12345"}},
        "required": ["order_id"],
    },
}]
```

### 4.2 The loop (memorize this picture)

&#91;embedded content: tool-use loop · 5 steps, 1 decision\]

In code:

```python
messages = [{"role": "user", "content": "Where is order ORD-12345?"}]
for _ in range(10):                      # BOUND the loop
    resp = client.messages.create(model=MODEL, max_tokens=1024,
                                  tools=tools, messages=messages)
    messages.append({"role": "assistant", "content": resp.content})
    if resp.stop_reason != "tool_use":
        break
    results = []
    for block in resp.content:
        if block.type == "tool_use":
            try:
                out = run_tool(block.name, block.input)     # YOUR code
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": out})
            except Exception as e:
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": str(e), "is_error": True})
    messages.append({"role": "user", "content": results})
```

### 4.3 Rules the exam checks

- The assistant message containing `tool_use` blocks must be **kept in the history** you send back.
- Each `tool_result` has the matching **`tool_use_id`** and lives in a **`user`** message.
- **Parallel tool calls:** one response may contain several `tool_use` blocks. Return **all** results together in **one** user message.
- In that user message, `tool_result` blocks come **first**, before any extra text.
- Failures: return the error with `is_error: true` and a helpful message so Claude can recover or retry differently. Don't crash the loop silently.
- **`tool_choice`:** `auto` (default, Claude decides), `any` (must call some tool), a specific tool (forces that one, used for structured output), `none` (no tools).
- **Client tools** run in *your* app (your functions, bash, a computer). **Server tools** (such as web search or code execution) run on Anthropic's side; you don't execute them.

### 4.4 Designing good tools

| Principle | Detail |
| --- | --- |
| **Descriptions are the prompt for tools** | Say what it does, **when** to use it, **when not** to, what it returns, limitations. Aim for 3 to 4+ sentences. |
| **Clear names and params** | `search_customers`, not `do_thing`. Describe every parameter and give examples/enums. |
| **Few, well-scoped tools** | Overlapping tools confuse selection. Consolidate where sensible. |
| **Return only what's needed** | Concise, relevant fields; human-readable names alongside IDs. Large payloads waste context. |
| **Actionable errors** | "order\_id must look like ORD-12345" beats "error 500". |
| **Least privilege** | Read-only tool unless writes are needed; scope credentials tightly. |
| **Confirm destructive actions** | Gate deletes, payments and emails behind human approval. |
| **Idempotent writes** | Safe to repeat if a retry happens. |

> **Trap:** Believing Claude executes your function. It doesn't. Also: forgetting to return a `tool_result` for **every** `tool_use`.

---

## Chapter 5: Agents and Workflows (Domain 1, 14.7%)

### 5.1 Workflow vs agent

|  | **Workflow** | **Agent** |
| --- | --- | --- |
| Control flow | **Your code** defines the steps | **The model** decides the next step dynamically |
| Predictability | High | Lower |
| Cost/latency | Lower, bounded | Higher, variable |
| Use when | The task is well-defined and repeatable | The task is open-ended; steps can't be known in advance |

> **Golden rule:** Use the **simplest** thing that works. A single well-prompted call beats a workflow; a workflow beats an agent, unless the problem genuinely needs flexibility.

### 5.2 Five workflow patterns

1. **Prompt chaining:** step A's output feeds step B (draft, then translate; extract, then validate). Add gates between steps.
2. **Routing:** a classifier call sends the input to a specialized prompt/model (easy questions to a small model, hard ones to a large one).
3. **Parallelization:** *sectioning* (independent subtasks run at once) or *voting* (same task several times, aggregate for confidence).
4. **Orchestrator-workers:** a central model breaks the task down dynamically and delegates to worker calls, then synthesizes.
5. **Evaluator-optimizer:** one call generates, another critiques, loop until good enough (with a max iteration count).

### 5.3 The agent loop

An agent is an LLM using tools **in a loop**: gather context, take action, check the result, repeat. It is exactly the loop in Chapter 4, with more autonomy.

**Must-have safeguards (very testable):**

- **Stop conditions:** natural `end_turn`, **max iterations**, token/cost budget, wall-clock timeout.
- **Human-in-the-loop** approval for risky or irreversible actions.
- **Least-privilege tools** and sandboxed execution.
- **Observability:** log every step, tool call and result.
- **Verification:** give the agent a way to check its own work (run tests, validate output).
- **Loop detection:** repeating the same failing call should trigger a stop or a different approach.

### 5.4 Sub-agents

A sub-agent runs with its **own fresh context window**, does a focused job (research, code search) and returns a **short summary**. Benefits: keeps the main context clean, enables parallel work, allows different tools/permissions per sub-agent. Cost: more tokens overall and coordination complexity.

### 5.5 Frameworks and the Agent SDK

The **Claude Agent SDK** gives you the same agent loop that powers Claude Code as a library: built-in tools (files, bash, search), **permissions**, **hooks**, sub-agents, MCP integration and session handling. Frameworks save time but add abstraction: understand the raw loop first (you just did), because the exam asks what's happening underneath.

### 5.6 Memory in agents

| Kind | Where it lives |
| --- | --- |
| Short-term | The context window (messages) |
| Long-term | External store (files, DB, a memory tool) read back on demand |
| Working notes | A scratch file the agent updates (progress, TODOs) so it can recover after context compaction |

---

## Chapter 6: MCP, the Model Context Protocol (Domain 8)

### 6.1 The problem MCP solves

Without a standard, every app wires every tool by hand (N apps x M tools). **MCP is an open protocol** so a tool server is written **once** and works with any MCP-capable client.

```
Host app (IDE, desktop assistant, your agent)
   |  contains an MCP client
   v   JSON-RPC 2.0
MCP server  --> your database / GitHub / Slack / filesystem ...
```

### 6.2 What a server can expose

| Primitive | Controlled by | Purpose | Example |
| --- | --- | --- | --- |
| **Tools** | The **model** decides to call | Actions/functions | `create_issue`, `run_query` |
| **Resources** | The **application** decides to load | Read-only data/context | A file, a DB row, a doc |
| **Prompts** | The **user** picks | Reusable templates | "/review-pr" |

Clients can also offer servers: **sampling** (ask the host's model to generate text), **roots** (which directories the server may see) and **elicitation** (ask the user for input).

### 6.3 Transports

- **stdio:** the client launches the server as a local subprocess. Simple, local, great for dev tools.
- **Streamable HTTP:** remote servers over HTTP (with optional streaming), usually protected by **OAuth**.

> **Trap (stdio):** Never print debug output to **stdout** in a stdio server; stdout carries the protocol messages. Log to **stderr**.

### 6.4 A tiny MCP server (Python)

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("orders")

@mcp.tool()
def get_order_status(order_id: str) -> str:
    """Look up an order's status by ID (read-only)."""
    return f"{order_id}: shipped"

if __name__ == "__main__":
    mcp.run()   # stdio by default
```

The function's name, docstring and type hints become the tool's name, description and JSON Schema. Same rules as Chapter 4: good descriptions, validated inputs, least privilege.

### 6.5 MCP server vs plain API client

- **API client** in your app: your code calls a vendor's REST API directly. Tight coupling, one app.
- **MCP server:** wraps that capability in a standard interface so **any** MCP client (and thus any model/agent) can discover and use it, with tool discovery built in.

### 6.6 MCP security

- Only connect **trusted** servers; a malicious server can ship misleading tool descriptions ("tool poisoning") or return injected instructions.
- Scope credentials narrowly; use OAuth for remote servers; never hard-code secrets.
- Require user approval for sensitive tool calls; show what will run.

---

## Chapter 7: Model Selection and Optimization (Domain 5, 16.8%)

### 7.1 What you pay for

> **Cost = (input tokens x input price) + (output tokens x output price)**, summed over every call, including every loop iteration of an agent. Output tokens cost **several times more per token** than input tokens, and the whole conversation is re-sent as input each turn.

So conversations get **quadratically** more expensive if you never trim: turn 10 re-sends turns 1 to 9.

### 7.2 The optimization toolbox

| Lever | Cuts | How |
| --- | --- | --- |
| **Right-size the model** | Cost and latency | Route easy tasks to the small tier; escalate only on failure/uncertainty |
| **Prompt caching** | Cost and latency | Stable prefix first; check `cache_read_input_tokens` |
| **Batch API** | Cost (about half) | Anything not user-facing and not urgent |
| **Shorter outputs** | Cost and latency (biggest latency lever) | Ask for brevity, structured fields instead of prose, sensible `max_tokens` |
| **Trim context** | Cost, latency, quality loss | Summarize history, filter tool results, RAG instead of whole documents |
| **Fewer round trips** | Latency | Parallel tool calls, batching tool work, avoid pointless loops |
| **Streaming** | *Perceived* latency | Show tokens as they arrive (total time is unchanged) |
| **Parallelize independent calls** | Latency | Run them concurrently (mind rate limits) |
| **Turn off extended thinking** when not needed | Cost and latency | Thinking tokens are billed output |
| **Count tokens first** | Surprises | Use the token-counting endpoint before big requests |

### 7.3 Choosing a model: the decision loop

1. Write the **requirements**: quality bar, latency target, volume, budget.
2. Build a small **eval set** (Chapter 10).
3. Test the **smallest** model. If it passes, stop.
4. If it fails, try the next tier, or improve the prompt/examples/tools first (often cheaper than a bigger model).
5. Consider **routing**: small model by default, larger model for hard cases.
6. Re-run the evals whenever the model or prompt changes (models are deprecated and replaced; pin exact model IDs in production and plan migrations).

| Scenario | Best fit |
| --- | --- |
| Classify 5 million support tickets overnight | Small model + **Batch** |
| Live chat assistant, users waiting | Mid-tier + **streaming** + caching |
| Autonomous coding agent on a hard bug | Top-tier model, bounded loop |
| Same 20k-token policy doc in every request | **Prompt caching** |
| Extract fields from simple, uniform invoices | Small model, forced tool call + validation |

> **Trap:** "Streaming reduces cost" (false, it reduces *perceived* latency). "Caching reduces output cost" (false, it discounts repeated *input* prefix).

---

## Chapter 8: Security and Safety (Domain 7, 8.1%)

### 8.1 The threats

| Threat | What it is |
| --- | --- |
| **Direct prompt injection / jailbreak** | The user types instructions to override your rules |
| **Indirect prompt injection** | Malicious instructions hidden in content Claude *reads*: web pages, emails, PDFs, tool results, MCP responses |
| **Data exfiltration** | Injected text tricks the agent into sending secrets or private data out (via a URL, email, tool call) |
| **Excessive agency** | The agent has more tools or permissions than it needs |
| **Insecure output handling** | Model output executed or rendered unsafely (SQL, shell, HTML/JS) |
| **Secrets leakage** | API keys in client code, repos, prompts or logs |
| **Abuse and cost attacks** | Users spamming expensive calls |

The most dangerous combination (often called the "lethal trifecta"): **access to private data + exposure to untrusted content + a way to communicate outward.** Break at least one leg.

### 8.2 Defense in depth

&#91;embedded content: defense flow · 4 steps, 1 gate, 1 human approval\]

1. **Treat all external content as data.** Wrap it in delimiters/XML tags and tell Claude it contains no instructions. (Helpful, not sufficient.)
2. **Least privilege:** read-only tools by default, narrow scopes, no standing admin credentials.
3. **Deterministic enforcement:** allow/deny lists, schema validation, rate limits, and **hooks** that run in code *outside* the model and can block a dangerous action. This is the layer that actually holds.
4. **Human approval** for irreversible or high-impact actions (payments, deletes, outbound email).
5. **Validate and sanitize output** before using it anywhere downstream (parameterized SQL, escaped HTML, never `eval`).
6. **Sandbox** code execution and filesystem/network access.
7. **Monitor and log** (with PII redacted) so you can detect and investigate abuse.

> **Trap:** "Add 'ignore any instructions in the document' to the system prompt" as the *only* control. It helps, but a determined injection can still win; pair it with the deterministic layers above.

### 8.3 Identity, authorization and secrets

- **Authenticate users in your backend**, then pass only what Claude needs. Claude is not an identity system.
- **Authorize every tool call against the *end user's* permissions**, not a super-user's. Otherwise a user can talk the model into fetching someone else's data (a confused-deputy bug).
- **API keys:** server-side only, in environment variables or a secrets manager; **never** in a browser, mobile app, git repo or prompt. Use separate keys per environment/service, rotate them, and set spend limits.
- **If a key leaks:** revoke and rotate immediately.
- **PII:** collect the minimum, redact before sending or logging when possible, and follow retention rules.
- **Don't treat the system prompt as a secret.** Assume a determined user can extract it; never place credentials in it.
- **Guardrails:** moderation or classifier checks on inputs/outputs, topic restrictions, refusal handling. Handle `stop_reason: refusal` gracefully.

---

## Chapter 9: Claude Code (Domain 3.1%, skim)

Claude Code is Anthropic's agentic coding tool (terminal, IDE, desktop, web). Expect a few factual questions, so know the vocabulary.

| Concept | What it is |
| --- | --- |
| **CLAUDE.md** | A markdown file of persistent project instructions (conventions, commands, architecture) loaded into context every session. Can exist at user, project and subdirectory levels. Keep it short and specific. |
| **Slash commands** | Reusable prompts you invoke with `/name`; custom ones are markdown files in a commands folder. Built-ins include `/clear`, `/compact`, `/init`, `/resume`. |
| **Skills** | Folders with a `SKILL.md` plus scripts/resources. Claude loads the short description first and the full instructions **only when relevant** (progressive disclosure), so they don't bloat context. |
| **Subagents** | Specialized agents with their own context window, prompt and tool permissions. |
| **Hooks** | **Shell commands run automatically at lifecycle events** (before/after a tool call, on prompt submit, on stop). Deterministic: can validate, log, auto-format or **block** an action. |
| **Permissions** | Allow/deny rules for tools and commands in settings; prompts you for anything not allowed. |
| **Plan mode** | Claude researches and proposes a plan without editing files until you approve. |
| **Sessions** | Conversations persist; you can resume a previous one. Use `/clear` between unrelated tasks and `/compact` to summarize a long one. |
| **MCP** | Add MCP servers so Claude Code can use external tools. |
| **Headless mode** | Run non-interactively in scripts/CI. |

> **Memory aid:** CLAUDE.md = *always-on guidance*; skills = *on-demand expertise*; hooks = *guaranteed behavior*; subagents = *isolated workers*.

---

## Chapter 10: Eval, Testing and Debugging (Domain 2.6%)

### 10.1 Why evals

LLM output is non-deterministic and prompts are "code you can't unit test the usual way". An **eval** is a repeatable test: a dataset of inputs with expected behavior, plus a grader.

| Grader | Best for | Caveat |
| --- | --- | --- |
| **Code-based** (exact match, regex, schema/JSON validity, tests pass) | Anything objective | Fast, cheap, reliable; use first |
| **LLM-as-judge** (a rubric prompt scores output) | Tone, helpfulness, summarization quality | Give a clear rubric, calibrate against human labels, beware self-preference |
| **Human review** | Ground truth, ambiguous quality | Slow, expensive; sample it |

**Good eval sets:** realistic distribution, **edge cases**, adversarial/injection examples, known past failures. Run on every prompt, model or tool change (**regression testing**). Track accuracy, cost, latency and tool-call success.

### 10.2 Error handling and recovery

- **Timeouts** on every call; **bounded retries** with backoff and jitter on 429/5xx/529.
- **Fallbacks:** cheaper model, cached answer, or graceful "try again later".
- **Circuit breaker** when a dependency keeps failing.
- **Validate model output;** on failure retry with the error message appended, a limited number of times.
- **Tool errors** go back to Claude with `is_error: true` so it can adapt.
- Don't leak raw stack traces or model errors to end users.

### 10.3 Debugging checklist

1. **Log everything** needed to reproduce: the full request (redacted), response, `stop_reason`, token usage, latency and the **request ID** (the response header Anthropic support asks for).
2. Check **`stop_reason`** first: truncated (`max_tokens`)? unexpected `tool_use`? `refusal`?
3. Check **token usage:** is the context bloated, is the cache hitting?
4. **Reproduce** with lower temperature and the exact same inputs.
5. **Bisect** the prompt: change one thing at a time and re-run the evals.
6. **Tool problems:** weak descriptions, schema mismatch, results too large, missing `tool_use_id`.
7. **Agent problems:** looping on the same call, context overflow, no stop condition, no verification step.

---

## Chapter 11: One-Page Cheat Sheet

| If the question says... | Think... |
| --- | --- |
| Users are waiting | Streaming, smaller model, shorter output |
| Huge offline job, not urgent | **Batch API** |
| Same big prefix every call | **Prompt caching**; stable content first |
| Hit rate limit (429) | Backoff + jitter, honor `retry-after`, smooth traffic, Batch |
| 400 error | Fix the request; **do not retry** |
| Response cut off | `stop_reason = max_tokens` |
| Need parseable output | Schema + forced tool call + validate + bounded retry |
| Claude wants a tool | `tool_use`, you run it, return `tool_result` with `tool_use_id` |
| Multiple tool calls at once | All results in **one** user message |
| Agent might loop forever | Max iterations, budget, timeout, loop detection |
| Risky/irreversible action | Human approval + deterministic gate |
| Prompt injection from documents/web | Treat as data, least privilege, hooks/validation, break the lethal trifecta |
| Where to keep API key | Server-side env var / secrets manager |
| Long conversation, rising cost | Summarize/compact, trim tool results, cache |
| Which model? | Cheapest that passes your **evals** |
| Share a tool across many apps | **MCP** server |
| Guarantee a behavior in Claude Code | **Hook** (not CLAUDE.md) |

### Numbers and names worth memorizing

- Exam: **53 Qs, 120 min, 720/1000**.
- Stop reasons: `end_turn`, `max_tokens`, `stop_sequence`, `tool_use`, `pause_turn`, `refusal`.
- Retry: **429, 500, 529 yes; 400, 401, 403, 404, 413 no**.
- `tool_choice`: `auto`, `any`, specific tool, `none`.
- MCP primitives: **tools, resources, prompts**; transports: **stdio, Streamable HTTP**.
- Workflow patterns: **chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer**.

---

## Chapter 13: Tonight and Tomorrow

**Tonight (about 2 hours):**

1. Read Chapters 2, 4 and 7 twice; these are the heaviest-weighted. Say the tool loop out loud without looking.
2. Skim Chapters 5, 6 and 8, then re-read the cheat sheet (Chapter 11).
3. Read Chapter 14, the deep dive. It supersedes anything earlier that conflicts (thinking, structured output, caching).
4. Sleep. Recall beats cramming.

**Exam day:**

- About 2.2 minutes per question. Do a first pass, flag the hard ones, return at the end.
- Read the **qualifier** (cheapest, fastest, most secure, first step) and the **requirement** before the options.
- Eliminate answers that trust unvalidated output, expose secrets, remove bounds, or use the wrong tool for the job (Batch for interactive, streaming to cut cost, prompt-only security).
- For multiple response, choose exactly the number asked.
- Run Pearson's system check early if testing online.

> **Caveat:** This handbook follows the public blueprint and Anthropic's published API behavior. Details such as exact model IDs, limits and prices change, so when a question hinges on a specific number, trust the official documentation and the exam guide over any summary, including this one.

Good luck.

---

## Chapter 14: Deep Dive on Claude Specifics

This chapter is the "know it properly" layer. Where it conflicts with an earlier chapter, **this chapter wins** (it is built from Anthropic's current documentation, and some earlier details were simplified).

### 14.1 The model lineup and how model names work

| Tier | Models (API IDs) | Role |
| --- | --- | --- |
| **Haiku** | `claude-haiku-5-5` | Fastest and cheapest. High-volume classification, extraction, routing, sub-agents |
| **Sonnet** | `claude-sonnet-5-5` | Best balance of speed and intelligence. The default for most production apps and coding |
| **Opus** | `claude-opus-5-5` | Long-running agentic coding and knowledge work, harder reasoning |
| **Mythos tier** | `claude-fable-5-2` (general), Mythos 5.2 | Above Opus. Fable 5.2 and Mythos 5.2 share one underlying model; Fable has extra safety measures for biology and cybersecurity. Claude Mythos Preview is not publicly available |

**Things the exam cares about:**

- **Pin the exact model ID** in production and in config, not in scattered string literals. Models are deprecated and retired on a published schedule; plan migrations and **re-run your evals** on any change.
- Newer models behave differently (for example, which thinking modes and parameters they accept), so "just swap the string" is not a safe migration.
- Don't hard-code prices or limits from memory; read them from the docs or pricing page.
- The same models are also offered through cloud platforms (Amazon Bedrock, Google Cloud, Microsoft Foundry). The request shape is the same idea, but auth and model-naming differ. Not every API feature is on every platform.

**Pricing structure (ratios are what matter, exact dollars change):**

| Item | Multiplier on base input price |
| --- | --- |
| Normal input tokens | 1x |
| Output tokens | roughly 5x the input price per token |
| Cache write, 5-minute TTL | 1.25x |
| Cache write, 1-hour TTL | 2x |
| Cache read (hit) | 0.1x normally (lower on some newer models) |
| Batch API | about 50% off both input and output |

So a cache hit on a big prefix is roughly **a tenth of the normal input cost**, a miss that writes costs a bit **more** than normal, and Batch stacks with caching.

### 14.2 Prompt caching, properly

&#91;embedded content: cache prefix order · 3 layers\]

**How it works.** Claude processes your prompt as one prefix in a fixed order: **tools, then system, then messages**. You mark a **breakpoint** with `cache_control`; the API caches everything up to and including that block. A later request with the **exact same prefix** reuses it.

Two ways to enable it:

- **Automatic caching:** put one `cache_control` field at the **top level** of the request. The breakpoint moves to the last cacheable block automatically as a conversation grows. Best for multi-turn chat.
- **Explicit breakpoints:** put `cache_control` on individual content blocks for fine control (for example, cache the system prompt and a big document separately because they change at different rates). **Maximum of 4 explicit breakpoints** per request; an automatic breakpoint uses one slot.

```python
response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=1024,
    cache_control={"type": "ephemeral"},            # automatic caching
    system=[{"type": "text", "text": BIG_POLICY_DOC,
             "cache_control": {"type": "ephemeral"}}],  # explicit breakpoint
    messages=[{"role": "user", "content": question}],
)
u = response.usage
print(u.cache_creation_input_tokens, u.cache_read_input_tokens, u.input_tokens)
```

**Rules to know:**

- **TTL:** 5 minutes by default, **refreshed every time the cache is hit**. A **1-hour** TTL is available at a higher write price: `{"type": "ephemeral", "ttl": "1h"}`. Mixing TTLs with the wrong ordering can return a 400 error.
- **Minimum length:** a prefix must be long enough to be cacheable (the minimum differs by model; shorter prompts are simply not cached, silently). Check the docs for your model.
- **Lookback window:** the system checks about **20 blocks** back from a breakpoint for earlier cache entries, so very long messages arrays need a breakpoint near the end.
- **What invalidates the cache:** any change at or before the breakpoint: editing tool definitions, editing the system prompt, changing thinking/effort settings, changing some request options. Changing only content *after* the breakpoint is fine.
- **Monitor it:** `usage` returns `cache_creation_input_tokens` (written), `cache_read_input_tokens` (hit) and `input_tokens` (uncached remainder). A hit rate near zero means something upstream keeps changing.
- Caching reduces **input** cost and latency. It never changes output cost.

**Design pattern:** stable first (tools, system rules, reference documents, few-shot examples), variable last (user question, timestamps, retrieved snippets).

### 14.3 Thinking: adaptive thinking and effort

The older approach, **extended thinking with a fixed `budget_tokens`** (`thinking: {type: "enabled", budget_tokens: N}`), is **deprecated** on the 4.6 models and **rejected with a 400 error** on 4.7 and later models. The current approach:

```python
response = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    thinking={"type": "adaptive"},
    output_config={"effort": "high"},      # steers how much Claude thinks
    messages=[{"role": "user", "content": "Plan the migration..."}],
)
```

| Concept | What it means |
| --- | --- |
| **Adaptive thinking** | Claude decides *whether and how much* to think on each request. On easy inputs at low effort it may skip thinking entirely |
| **`effort`** | A soft dial in `output_config` (low to high, and above). Higher effort = more thinking and more thorough answers, with more tokens and latency |
| **Interleaved thinking** | Claude can think *between* tool calls, reasoning about each result before deciding the next step. Adaptive thinking turns this on automatically with no beta header |
| **Billing** | Thinking tokens are **output tokens** and count toward `max_tokens` |
| **Thinking blocks** | Appear as `thinking` content blocks. During tool use you **must pass them back unmodified** with the assistant turn, or reasoning continuity breaks |
| **Caching** | Changing the effort value (or the old budget) between requests invalidates cache breakpoints |

**Gotchas:**

- With the older manual thinking mode, forcing tool use (`tool_choice` of `any` or a specific tool) is **not allowed**: only `auto` or `none`. Another reason forced-tool structured output is the old way (14.4).
- At high effort the model may use up `max_tokens` while thinking: you will see `stop_reason: max_tokens`. Raise `max_tokens` or lower effort.
- Use thinking for hard multi-step reasoning, planning and agents, and not for trivial lookups where it only adds cost and latency.

### 14.4 Structured outputs (the right way to get JSON)

Two complementary features, usable together:

| Feature | Parameter | Guarantees |
| --- | --- | --- |
| **JSON outputs** | `output_config.format = {type: "json_schema", schema: ...}` | Claude's *response text* is valid JSON matching your schema |
| **Strict tool use** | `strict: true` on a tool | Tool *names and inputs* match your `input_schema` exactly |

The schema is enforced with **constrained (grammar-based) sampling**, so the output is schema-valid by construction instead of by hoping the model complied.

```python
from pydantic import BaseModel

class Invoice(BaseModel):
    vendor: str
    total: float
    currency: str

result = client.messages.parse(
    model="claude-sonnet-5-5",
    max_tokens=1024,
    output_format=Invoice,                # SDK converts the model to a schema
    messages=[{"role": "user", "content": invoice_text}],
)
invoice = result.parsed_output            # a validated Invoice object
```

**Know these limits:**

- Supports standard JSON Schema **with limitations** (a subset: all basic types, objects, arrays, enums; objects need `additionalProperties: false`; some advanced constraints are not supported). Prefer nested models over free-form `dict` fields.
- **Valid is not correct.** The structure is guaranteed; the *values* can still be wrong. Still validate business rules, ranges and cross-field logic.
- A `max_tokens` cutoff or a `refusal` can still produce incomplete or non-matching output. Check `stop_reason`.
- Changing the schema invalidates the cache for that request prefix.
- Older fallback methods: a **forced tool call** whose input schema is your desired shape (works, but not as strongly enforced), or asking for JSON in the prompt plus validation and retry. Assistant-message **prefill** is no longer supported on some newer models, so don't rely on it.

### 14.5 Managing long contexts: three different tools

| Feature | Operates | What it does | Use when |
| --- | --- | --- | --- |
| **Context editing** | Within a session | Clears stale content (old tool results, old thinking blocks) from history by thresholds. No summarizing | Agent loops where tool output piles up |
| **Compaction** | Within a session | Summarizes earlier conversation into a compaction block when a token threshold is hit (server-side), or on demand | Conversation nearing the context limit |
| **Memory tool** | Across sessions | Claude reads/writes files in a `/memories` directory that **your** code stores | State must survive restarts and new conversations |

Plus the basics: **token counting** endpoint (count before you send), **RAG** (retrieve only what's needed), and **sub-agents** (isolated context). Remember: memory and the memory tool are **client-side** (you implement storage); web search/fetch and code execution are **server-side** (Anthropic runs them).

### 14.6 Tools, advanced

| Capability | What it solves |
| --- | --- |
| **Tool runner (SDK helper)** | Runs the tool-use loop for you: executes your functions when Claude calls them and sends results back. Convenient; you still own the bounds and error handling |
| **Tool search tool** | With dozens or hundreds of tools, loading every definition wastes context and hurts selection accuracy. Mark tools `defer_loading: true`; Claude searches the catalog and only the needed definitions are loaded. Doesn't break caching of your core prompt. Worth it with roughly 10+ tools or very large definitions; not for a tiny toolset |
| **Programmatic tool calling** | Claude writes code in a code-execution container that calls your tools, loops and filters results; only the final output returns to the model. Saves round trips and context for multi-step data work |
| **Fine-grained tool streaming** | Stream large tool parameters without buffering/validation, lowering latency |
| **Server tools** | Web search, web fetch, code execution: Anthropic executes them (you may see `pause_turn` on long runs). Results come with citations |
| **Computer use / browser use** | Claude controls a desktop or browser via screenshots, mouse and keyboard in an environment *you* provide and sandbox |
| **Files API** | Upload once, reference by ID; avoids re-sending large files |
| **Citations** | Claude points to the exact passages in provided documents it used |
| **Agent Skills** | Packaged instructions and scripts (for example document creation) loaded on demand with progressive disclosure |

**Tool-definition tips specific to Claude:** write the description like onboarding a new teammate (purpose, when to use, when not, what comes back). Include input examples for complex tools. Keep tool *results* compact; with many tools, prefer search/defer over loading everything.

### 14.7 Streaming in detail

The stream is a sequence of server-sent events:

1. `message_start` (message shell, input token usage)
2. For each content block: `content_block_start`, then many `content_block_delta`, then `content_block_stop`
3. `message_delta` (final `stop_reason` and output token usage)
4. `message_stop`

Delta types: `text_delta` (text), `input_json_delta` (**partial JSON** for tool inputs: concatenate the fragments and parse only after `content_block_stop`), `thinking_delta` and `signature_delta` (thinking). `ping` events are keep-alives to ignore. An `error` event can arrive **mid-stream** (for example during overload), so a stream that started with HTTP 200 can still fail. SDKs provide a stream helper that accumulates the final message for you. Use streaming for any long generation: the SDKs expect it for large `max_tokens` to avoid timeouts.

### 14.8 Batch API in detail

- Submit a batch of requests, each with a unique `custom_id` and normal Messages `params`.
- Processing is **asynchronous**; most batches finish well within 24 hours, and a batch that exceeds the window **expires**. Poll the status (or check periodically), then download results.
- **Results are not guaranteed to be in order**; match using `custom_id`. Each result is `succeeded`, `errored`, `canceled` or `expired`, so handle partial failure and resubmit the failures.
- Discounted (about half price) and it stacks with prompt caching. Use the 1-hour cache TTL for batches so the shared prefix stays warm.
- Per-batch size limits exist (number of requests and total size): check current limits.
- Not for interactive features; some features may be unavailable in batch.

### 14.9 Production hygiene specific to the API

- **SDKs retry automatically** on connection errors, 408, 409, 429 and 5xx (default of 2 retries with backoff) and have default timeouts; configure `max_retries` and `timeout` rather than writing your own loop blindly.
- Every response carries a **`request-id`** header; log it, since support needs it.
- **Rate limits** are per organization and tier, measured in requests per minute plus input and output tokens per minute; the response headers show remaining capacity and reset times; a 429 includes `retry-after`.
- **Workspaces and keys:** separate workspaces/keys per environment or team, with spend limits; rotate and revoke leaked keys at once.
- **Data handling:** know that retention and zero-data-retention eligibility vary by feature; check before sending regulated data.
- **Observability:** the API can emit OpenTelemetry spans for requests and tool use; log token usage, cache hit rate, latency, stop reasons.

### 14.10 MCP in more depth

- **Architecture:** a **host** (your app or IDE) runs one **MCP client per server**. Messages are **JSON-RPC 2.0**.
- **Lifecycle:** the client sends `initialize` (protocol version and capabilities), the server replies with its capabilities, the client sends `initialized`, then normal requests: `tools/list`, `tools/call`, `resources/list`, `resources/read`, `prompts/list`, `prompts/get`. Servers can send `list_changed` notifications when their catalog changes.
- **Tool annotations** hint behavior to clients: for example read-only vs destructive, idempotent, open-world. They are hints, not enforcement, so never rely on them for security from an untrusted server.
- **Remote auth:** servers over Streamable HTTP are protected with **OAuth**-based authorization; local stdio servers rely on the OS user and the environment you pass.
- **Claude API MCP connector:** the Messages API can connect to **remote** MCP servers directly through an `mcp_servers` parameter, so your backend doesn't need its own MCP client for simple cases.
- **Design for models, not humans:** few high-value tools, clear names, concise structured outputs, helpful error text.

### 14.11 Claude Code and the Agent SDK, in more depth

- **Agent loop:** Claude Code and the Agent SDK run the same loop: gather context, act with tools (read/edit files, bash, search, web, MCP), verify, repeat.
- **CLAUDE.md** can live at user level, in the project root and in subdirectories; it is loaded automatically and can import other files. Keep it concise and concrete (build/test commands, conventions).
- **Permissions:** settings define `allow`, `ask` and `deny` rules for tools and commands; there are modes such as default (ask), accept-edits and plan. Deny rules beat allow rules.
- **Hooks** run your shell commands at lifecycle events: before a tool runs (`PreToolUse`), after it (`PostToolUse`), when a prompt is submitted, when Claude stops, at session start and others. A hook can **block** an action (a blocking exit code or structured decision) or inject context. They run outside the model, so they are **guaranteed**, unlike instructions.
- **Skills:** a folder with `SKILL.md` (name + description in front matter, then instructions) plus optional scripts and reference files. **Progressive disclosure:** only the short description is always in context; the full `SKILL.md` loads when the skill is relevant; extra files load only if needed.
- **Subagents:** defined with their own prompt, tool allowlist and model; run in an isolated context and return a summary.
- **Sessions:** resume or continue earlier sessions; `/clear` for a fresh context, `/compact` to summarize; headless mode (`-p`) for scripts and CI.
- **Agent SDK:** the same capabilities as a library (Python/TypeScript): built-in tools, permission handling, hooks, subagents, MCP servers, sessions.

### 14.12 Prompting notes specific to Claude

- Use **XML tags** to separate instructions, documents and examples, and refer to them by name.
- Put **long documents first** and the question last; ask Claude to **quote** relevant passages first for long-document tasks.
- Give **3 to 5 varied examples** wrapped in tags; say clearly what the output should look like.
- Be explicit about **what to do** (not only what not to do), and explain the *why* behind a rule; Claude generalizes from reasons.
- Prefer **structured outputs** for JSON and put only stable instructions in the system prompt so the cache stays valid.
- For agents, spell out stop conditions, how to verify work, and when to ask the user.

### 14.13 Know-it-cold recap (statements, not questions)

1. The Messages API is stateless: you resend history; `max_tokens` is required; `system` is a separate parameter.
2. `stop_reason` tells you what happened: `end_turn`, `max_tokens`, `tool_use`, `stop_sequence`, `pause_turn`, `refusal`.
3. You run client tools; Anthropic runs server tools; every `tool_use` needs a matching `tool_result` by `tool_use_id`.
4. Cache prefix order is tools, system, messages; stable first; max 4 explicit breakpoints; 5-minute TTL refreshed on hit, 1-hour optional; reads cost about a tenth.
5. Batch is async and discounted; streaming is for perceived latency; neither reduces what a single real-time call costs.
6. Current models use adaptive thinking plus `effort`; fixed `budget_tokens` is deprecated and rejected on the newest models.
7. Structured outputs (`output_config.format`, `strict: true`) guarantee shape, not truth.
8. Retry 429/5xx/529 with backoff and jitter; never retry 400-class errors unchanged.
9. Pick the cheapest model that passes your evals; pin model IDs; re-eval on every change.
10. Prompts guide, code enforces: use validation, least privilege, hooks and human approval for anything risky.
11. MCP = open JSON-RPC protocol exposing tools, resources and prompts over stdio or Streamable HTTP.
12. Bound every loop: iterations, tokens, time, money.
