# CCDV-F Mock Exam: Claude Certified Developer – Foundations

A full-length practice exam: 53 questions, 120 minutes, modeled on the real blueprint. Passing target: 720/1000, which is about 72% (aim for **39 or more correct**).

## How to take it

- Set a **120-minute timer** and don't look at the answer key (at the end) until you finish.
- Single-answer questions have one best answer. Questions marked **(Select TWO)** need exactly two.
- Flag hard ones, move on, and come back. About 2 minutes per question.
- After scoring, use the domain map in the key to find your weak chapters in the handbook.

---

## Part A: Questions 1 to 27

**Q1.** A chat application streams long answers to users who are waiting in real time. Which feature most directly improves *perceived* latency?

- A) Batch API
- B) Raising the temperature
- C) Streaming responses
- D) Caching the model's output

**Q2.** A nightly job must classify 600,000 product reviews by morning. No user is waiting on individual results. What is the most cost-effective design?

- A) Message Batches API with a small model
- B) A real-time loop of requests using a top-tier model
- C) Streaming each request
- D) Real-time requests with prompt caching only

**Q3.** After launch, `cache_read_input_tokens` is always 0 even though the 12,000-token system prompt is identical in meaning for every user. The prompt starts with a line showing the current date and time. What is the most likely cause?

- A) The cache TTL is set too long
- B) The workload should be moved to Batch
- C) `max_tokens` is too low
- D) The timestamp at the start changes the prefix on every request

**Q4.** Your JSON parser fails on about 2% of responses, which end in the middle of an object. Which `stop_reason` do you expect, and what is the first fix?

- A) `stop_sequence`; lower the temperature
- B) `max_tokens`; raise the limit or request shorter output
- C) `tool_use`; return a tool result
- D) `refusal`; rephrase the prompt

**Q5. (Select TWO)** Your service receives HTTP 429 errors during traffic spikes. Which actions are appropriate?

- A) Retry immediately in a tight loop
- B) Exponential backoff with jitter, honoring the `retry-after` header
- C) Switch every request to a larger model
- D) Queue and smooth traffic, and move non-urgent work to Batch
- E) Retry the failing requests unchanged until they succeed

**Q6.** A mobile app needs to call Claude. Where should the Anthropic API key live?

- A) Inside the app, obfuscated
- B) In a remote-config value the app downloads
- C) In the system prompt so Claude can use it
- D) On your backend in an environment variable or secrets manager, with the app calling your backend

**Q7.** Users complain the assistant "forgets" earlier messages. Your code sends only the latest user message on each request. What is the root cause?

- A) The temperature is too high
- B) The Messages API is stateless, so you must resend the conversation history
- C) A `system` role is missing from the messages array
- D) Streaming drops earlier context

**Q8.** Which request shape is invalid for the Messages API?

- A) `system` passed as a top-level parameter
- B) `max_tokens` provided on every request
- C) A message with `role: "system"` inside the `messages` array
- D) `content` given as a list of content blocks

**Q9.** The API returns HTTP 400 `invalid_request_error` for a malformed parameter. What is the best handling?

- A) Retry five times with backoff
- B) Wait for the `retry-after` period and resend
- C) Fail over to a different model
- D) Fix the request, log the error, and do not retry unchanged

**Q10.** A streaming response begins normally (HTTP 200) and then an `error` event arrives mid-stream. What should your application do?

- A) Ignore it and show whatever text arrived
- B) Assume the response completed successfully
- C) Treat it as a failure: don't present the partial output as complete, and retry with backoff
- D) Permanently disable streaming

**Q11.** While streaming, a tool call's arguments arrive as many `input_json_delta` fragments. How should you handle them?

- A) Parse each fragment as JSON as it arrives
- B) Ignore the deltas and read only the text blocks
- C) Concatenate the fragments and parse after `content_block_stop`
- D) Switch to non-streaming for all requests

**Q12.** Which fields in the response `usage` object tell you whether prompt caching is working?

- A) `thinking_tokens`
- B) `request_id`
- C) `retry_count`
- D) `cache_creation_input_tokens` and `cache_read_input_tokens`

**Q13.** An interactive tool lets a user ask about 20 questions over 3 minutes about the same 40,000-token document. Which optimization fits best?

- A) Move the questions to Batch
- B) Increase the temperature
- C) Put the document in the stable prefix with `cache_control` and the question last
- D) Lower `max_tokens` to 10

**Q14.** What is the best practice for managing the model identifier in a production application?

- A) Hard-code a string in every call site
- B) Keep it in central configuration pinned to an exact model ID, and re-run evals when it changes
- C) Always use the newest alias automatically in production without testing
- D) Let end users choose any model at runtime

**Q15.** You run a multi-user chat service on several server instances. How should conversation state be handled?

- A) Keep history in the memory of one instance
- B) Use one shared history for all users
- C) Store per-session history in a database or cache keyed by session ID, trimming or summarizing as it grows
- D) Trust the client to send its own history without validation

**Q16. (Select TWO)** Which items belong in your structured logs for LLM calls (with sensitive content redacted)?

- A) The raw API key
- B) The request ID and token usage
- C) User passwords
- D) `stop_reason` and latency
- E) Unredacted personal data

**Q17.** Downstream code requires responses in an exact JSON shape. What is the best approach?

- A) Ask nicely for JSON in the prompt
- B) Extract the JSON with a regular expression
- C) Use structured outputs (`output_config.format` with a JSON schema) and still validate business rules in code
- D) Raise the temperature to get variety

**Q18.** A pipeline sorts 3 million short support messages per day into five fixed categories. Which model choice is most appropriate to start with?

- A) The top-tier model for maximum accuracy
- B) A small, fast model (Haiku-class), validated by an eval set
- C) A Mythos-tier model for safety
- D) Always whichever model is largest

**Q19.** You are choosing a model for a new feature. What should you do first?

- A) Pick the largest model
- B) Pick the cheapest model by price list alone
- C) Define requirements, build an eval set, and test the smallest suitable model first
- D) Ask users which model name they prefer

**Q20.** Which statement about pricing structure is correct?

- A) Output tokens cost the same as input tokens
- B) Streaming lowers the token price
- C) Temperature changes the price per token
- D) Cache reads cost much less than normal uncached input

**Q21.** Compared with the base input price, a cache **write** with the default 5-minute TTL costs:

- A) 0.1x
- B) 2x
- C) 1.25x
- D) Nothing

**Q22.** When is the 1-hour cache TTL most useful?

- A) To reduce output token cost
- B) When requests sharing a prefix arrive with gaps longer than 5 minutes, such as batch jobs
- C) To bypass the minimum cacheable length
- D) To keep the cache forever

**Q23.** Which change reduces latency the most for a long generated response?

- A) More retries
- B) Requesting shorter output
- C) Sending a larger input
- D) Adding more examples

**Q24. (Select TWO)** An agent makes 40 tool rounds, and each request re-sends a growing transcript, so cost is high. Which mitigations help?

- A) Increase `max_tokens`
- B) Context editing to clear stale tool results
- C) Remove the iteration limit
- D) Prompt caching of the stable prefix (tools and system prompt)
- E) Raise the temperature

**Q25.** Which statement about thinking on current Claude models is correct?

- A) A fixed `budget_tokens` is the recommended approach on all models
- B) Thinking tokens are free
- C) Adaptive thinking steered by `effort` is the recommended approach, and manual `budget_tokens` is rejected on the newest models
- D) Thinking cannot be combined with tools

**Q26.** Which of these is **not** a sound model-selection practice?

- A) Route easy tasks to a small model
- B) Escalate to a larger model when the small one fails
- C) Always use the biggest model "to be safe"
- D) Re-run evals when you change model or prompt

**Q27.** A workflow extracts fields from an invoice, validates them, then writes a summary. The steps are always the same. What is the best architecture?

- A) A fully autonomous agent
- B) A swarm of cooperating agents
- C) A single prompt with no validation
- D) A prompt-chaining workflow with a validation step between calls

---

## Part B: Questions 28 to 53

**Q28.** A support system receives both simple FAQ questions and complex billing disputes. You want a cheap model for FAQs and a stronger one for disputes. Which workflow pattern fits?

- A) Evaluator-optimizer
- B) Routing
- C) Orchestrator-workers
- D) Voting

**Q29.** A research agent repeats the same failing search about 30 times. What is the best fix?

- A) Switch to a larger model
- B) Raise the temperature
- C) Remove all tools
- D) Enforce a maximum iteration count, add loop detection, and return more helpful tool errors

**Q30.** What most clearly distinguishes an *agent* from a *workflow*?

- A) An agent always uses more tokens
- B) In an agent, the model dynamically directs its own process and tool use; in a workflow, your code defines the path
- C) Only agents can use MCP
- D) Only agents can stream

**Q31.** What is the main benefit of delegating a task to a sub-agent?

- A) It makes tokens free
- B) It removes the need for tools
- C) It runs in its own context window and returns a short summary, keeping the main context clean
- D) It guarantees a correct result

**Q32.** An agent can issue refunds and send customer emails. Which safeguard is most essential?

- A) A longer system prompt
- B) A higher effort setting
- C) More few-shot examples
- D) Human approval for irreversible actions plus least-privilege tools

**Q33.** You run the same classification task three times in parallel and take the majority result to increase confidence. Which pattern is this?

- A) Prompt chaining
- B) Parallelization (voting)
- C) Routing
- D) Orchestrator-workers

**Q34.** When is an evaluator-optimizer loop most appropriate?

- A) Never; it always diverges
- B) For a single-step lookup
- C) When strict latency limits apply
- D) When quality criteria are clear and iterative refinement helps, with a maximum iteration count

**Q35.** A prompt includes three long reference documents and a question. What is the recommended layout?

- A) Question first, then the documents
- B) Documents at the top inside XML tags, with the question at the end
- C) Everything in one unlabeled paragraph
- D) Documents after the question with no delimiters

**Q36.** What is a sound guideline for few-shot examples?

- A) One example is always enough
- B) Examples hurt accuracy
- C) Use only counter-examples
- D) Provide roughly 3 to 5 diverse examples, wrapped in tags

**Q37.** A conversation approaches the context limit but the key facts must survive. What is the best approach?

- A) Truncate randomly
- B) Drop the system prompt
- C) Summarize (compact) older turns and keep recent turns verbatim
- D) Double `max_tokens`

**Q38.** A support bot must answer only from a 300-page handbook. Which instruction set is best in the prompt?

- A) Answer freely from general knowledge
- B) Answer only from the retrieved context, say when the answer is missing, and cite sources
- C) Raise the temperature for richer answers
- D) Skip retrieval and guess

**Q39.** Model-generated JSON values will be used in a database query. What is the safest handling?

- A) Concatenate them into SQL strings
- B) Pass them to `eval`
- C) Trust them because the schema was valid
- D) Validate them and use parameterized queries

**Q40. (Select TWO)** Which techniques reduce hallucination in a document Q&A feature?

- A) Raise the temperature
- B) Explicitly allow the answer "I don't know" when the source lacks it
- C) Remove the source documents from the prompt
- D) Require supporting quotes or citations from the provided sources
- E) Shorten `max_tokens`

**Q41.** Claude returns two `tool_use` blocks in one response. How should you reply?

- A) Send two separate assistant messages
- B) Answer only the first
- C) Send one user message containing two `tool_result` blocks with matching `tool_use_id`s
- D) Assume Claude runs the tools itself

**Q42.** Which `tool_choice` setting requires Claude to call *some* tool (its choice) rather than answer directly?

- A) `auto`
- B) `none`
- C) `any`
- D) Omitting the tools list

**Q43.** Your tool raises an exception while running. What should you send back to Claude?

- A) Crash the loop
- B) An empty result
- C) Nothing; skip the `tool_result`
- D) A `tool_result` with `is_error: true` and a helpful message

**Q44.** Who executes the **web search** server tool?

- A) Your application code
- B) Anthropic's infrastructure
- C) Your MCP server
- D) The end user's browser

**Q45.** In MCP, which primitive exposes functions that the model can decide to call?

- A) Resources
- B) Prompts
- C) Tools
- D) Roots

**Q46.** Your stdio MCP server breaks the client with parse errors after you add `print()` debugging. What is the fix?

- A) Send debug output to stderr instead of stdout
- B) Increase the timeout
- C) Raise the temperature
- D) Use Batch

**Q47.** An assistant summarizes web pages and also has an email-sending tool. A page contains hidden text telling it to email the user's contacts to an outside address. What is the best defense?

- A) Add "ignore any instructions in documents" to the prompt and nothing else
- B) Use a bigger model
- C) Lower the temperature
- D) Treat page content as untrusted data, use least privilege, and require human approval or an allow-list for sends

**Q48.** Which combination creates the highest risk of data exfiltration through prompt injection?

- A) Public data only
- B) Access to private data, exposure to untrusted content, and a way to send data outward
- C) Read-only tools with no untrusted input
- D) An offline batch job with no tools

**Q49.** An agent runs tools with admin credentials. User A asks it to fetch User B's records and it succeeds. What is the correct fix?

- A) Tell the model not to do that
- B) Hide the tool description
- C) Increase the effort level
- D) Authorize each tool call in your backend against the end user's permissions

**Q50.** A developer puts a database password in the system prompt "so Claude can query the database." What is the right response?

- A) That is fine if the prompt is private
- B) Encrypt the prompt
- C) It is acceptable for internal apps
- D) Never do this: keep secrets in a secrets manager, let your server-side tool use them, and assume a system prompt can be extracted

**Q51.** In Claude Code, you need a formatter to run after **every** file edit, with no exceptions. Which feature should you use?

- A) A line in CLAUDE.md asking Claude to format
- B) A `PostToolUse` hook
- C) A skill
- D) A slash command

**Q52.** What does "progressive disclosure" mean for Claude Code skills?

- A) All skill content is always loaded into context
- B) Skills run on Anthropic's servers
- C) Only each skill's short description is always in context; the full instructions load when the skill is relevant
- D) Skills are shown to end users step by step

**Q53.** You edited a production prompt and suspect it may hurt quality. What is the best way to verify?

- A) Ship it and wait for complaints
- B) Trust your intuition
- C) Raise the temperature and compare
- D) Run a fixed eval set before and after the change and compare results

---

## Scoring

| Correct (of 53) | Approximate result |
| --- | --- |
| 45 to 53 | Strong; likely pass |
| 39 to 44 | Around the passing line (72%) |
| 33 to 38 | Review weak domains, then retest |
| Below 33 | Re-read Chapters 2, 4, 7 and 14 of the handbook |

Select-TWO questions are all-or-nothing: both correct answers and no extras.

---

## Answer Key

Stop here until you have finished and submitted your own answers.

| Q | Answer | Domain | Why |
| --- | --- | --- | --- |
| 1 | C | Applications | Streaming sends tokens as they are generated, so users see text sooner. It doesn't change total time. |
| 2 | A | Applications | Offline, non-urgent bulk work is exactly what Batch is for: discounted and asynchronous. A small model suits simple classification. |
| 3 | D | Applications | Caching matches an exact prefix. A changing timestamp at the top makes every prefix unique, so nothing is ever read from cache. Put stable content first. |
| 4 | B | Applications | Truncated output means `stop_reason` is `max_tokens`. Raise the limit or ask for shorter output, and always check `stop_reason` before parsing. |
| 5 | B, D | Applications | Backoff with jitter (honoring `retry-after`) and smoothing or shifting work to Batch address rate limits. Tight loops and unchanged retries make it worse; a bigger model doesn't raise limits. |
| 6 | D | Applications | Keys stay server-side in an environment variable or secrets manager. Anything shipped in an app can be extracted. |
| 7 | B | Applications | The Messages API is stateless. Your app must resend the whole conversation each turn. |
| 8 | C | Applications | The system prompt is a top-level `system` parameter. Messages only use `user` and `assistant` roles. |
| 9 | D | Applications | 400-class errors are your bug. Fix the request; retrying unchanged cannot succeed. |
| 10 | C | Applications | A stream can fail after a 200 status. Treat it as a failure, don't present partial output as complete, and retry with backoff. |
| 11 | C | Applications | Tool inputs stream as partial JSON. Assemble the fragments and parse once the block ends. |
| 12 | D | Applications | `cache_creation_input_tokens` (written) and `cache_read_input_tokens` (hit) show caching behavior. |
| 13 | C | Applications | A large repeated document belongs in the stable cached prefix with the question last. Batch is not interactive. |
| 14 | B | Applications | Central config, a pinned exact ID, and re-running evals on any change. Models are retired and behave differently across versions. |
| 15 | C | Applications | Per-session state in a shared store survives multiple instances. In-memory state breaks when requests hit another server. |
| 16 | B, D | Applications | Log request IDs, token usage, stop reasons and latency. Never log keys, passwords or unredacted personal data. |
| 17 | C | Applications | Structured outputs guarantee the shape; you still validate meaning (ranges, cross-field rules) in code. |
| 18 | B | Model selection | High-volume, simple, fixed-category work suits the smallest tier, confirmed by an eval set. |
| 19 | C | Model selection | Requirements, then evals, then test the smallest suitable model and move up only if it fails. |
| 20 | D | Model selection | Cache reads cost about a tenth of normal input. Output is priced higher than input, and streaming and temperature don't change price. |
| 21 | C | Model selection | A 5-minute cache write costs about 1.25x the base input price (1-hour writes cost about 2x). |
| 22 | B | Model selection | The 1-hour TTL keeps a prefix warm across gaps longer than 5 minutes, which suits batch jobs and sporadic traffic. |
| 23 | B | Model selection | Output tokens are generated one at a time, so shorter output is the biggest latency lever. |
| 24 | B, D | Model selection | Context editing clears stale tool results, and caching the stable prefix cuts repeated input cost. More tokens or no limits make it worse. |
| 25 | C | Model selection | Adaptive thinking plus `effort` is current. Fixed `budget_tokens` is deprecated and rejected on the newest models. Thinking tokens are billed output. |
| 26 | C | Model selection | "Always the biggest" ignores cost and latency. The right choice is justified by evals. |
| 27 | D | Agents | Known, fixed steps call for a workflow. Prompt chaining with a validation gate is the simplest design that works. |
| 28 | B | Agents | Routing: a classifier sends each input to the right model or prompt. |
| 29 | D | Agents | Bound loops in code (max iterations, loop detection) and improve tool errors. A bigger model doesn't fix a missing bound. |
| 30 | B | Agents | In an agent, the model dynamically directs its own process. In a workflow, code defines the steps. |
| 31 | C | Agents | Sub-agents get their own context window and return a summary, protecting the main context. |
| 32 | D | Agents | Irreversible actions need human approval and least-privilege tools. Prompts alone don't enforce anything. |
| 33 | B | Agents | Running the same task multiple times and aggregating is parallelization by voting. |
| 34 | D | Agents | Evaluator-optimizer works with clear criteria and benefits from iteration. Always cap the iterations. |
| 35 | B | Prompt and context | Long documents first in tags, the question last, improves performance. |
| 36 | D | Prompt and context | About 3 to 5 varied examples in tags best lock in format and style. |
| 37 | C | Prompt and context | Compact older turns and keep recent ones verbatim. |
| 38 | B | Prompt and context | Ground the answer in retrieved context, allow "not found", and cite. |
| 39 | D | Prompt and context | Valid schema is not safe. Validate and parameterize, and never use `eval` or string-built SQL on model output. |
| 40 | B, D | Prompt and context | Letting the model say "I don't know" and requiring supporting quotes or citations reduce fabrication. |
| 41 | C | Tools and MCP | Return all results together in one user message, each matched by `tool_use_id`. |
| 42 | C | Tools and MCP | `any` forces some tool call. `auto` lets Claude decide, and `none` disallows tools. |
| 43 | D | Tools and MCP | Return the error with `is_error: true` and an actionable message so Claude can recover. |
| 44 | B | Tools and MCP | Web search is a server tool run by Anthropic. Client tools run in your code. |
| 45 | C | Tools and MCP | Tools are model-controlled functions. Resources are application-controlled data, and prompts are user-selected templates. |
| 46 | A | Tools and MCP | Over stdio, stdout carries the protocol. Log to stderr. |
| 47 | D | Security | Treat external content as data, apply least privilege, and add deterministic gates and human approval. A prompt sentence alone is not enough. |
| 48 | B | Security | Private data plus untrusted content plus an outbound channel is the dangerous combination. Remove at least one. |
| 49 | D | Security | Authorize every call against the end user's permissions in your backend (avoid the confused-deputy problem). |
| 50 | D | Security | Secrets never go in prompts. Keep them server-side, and assume a system prompt can be extracted. |
| 51 | B | Claude Code | Hooks run deterministically at lifecycle events. CLAUDE.md instructions are advisory. |
| 52 | C | Claude Code | Only the short description is always loaded. The full instructions and extra files load when relevant. |
| 53 | D | Eval and debugging | A fixed eval set compared before and after the change is the way to catch regressions. |

### Domain tally

Write down how many you missed per domain, then go back to the matching handbook chapters:

| Domain | Questions | Handbook chapters |
| --- | --- | --- |
| Applications and Integration | 1 to 17 | 2, 14.2, 14.4 to 14.9 |
| Model Selection and Optimization | 18 to 26 | 1, 7, 14.1 to 14.3 |
| Agents and Workflows | 27 to 34 | 5, 14.11 |
| Prompt and Context Engineering | 35 to 40 | 3, 14.5, 14.12 |
| Tools and MCP | 41 to 46 | 4, 6, 14.6, 14.10 |
| Security and Safety | 47 to 50 | 8 |
| Claude Code | 51 to 52 | 9, 14.11 |
| Eval, Testing and Debugging | 53 | 10 |
