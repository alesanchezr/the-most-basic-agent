# Conversation log

Summary of the conversation that led to this codebase.

---

## 1. Most basic agent loop

**Q:** What is the most basic agent loop we can build?

**A:** The minimal loop is: **observe → decide → act → observe** until done.

- **Observe:** current state / user message
- **Decide:** LLM chooses next action (answer or call a tool)
- **Act:** run the chosen action (e.g. tool)
- **Observe:** get result, append to context, repeat

In code: keep a `messages` list, call the LLM each turn; if it returns tool calls, run them, append results to `messages`, and loop until the model responds with text only (or max steps).

---

## 2. Build it in Python

**Q:** Let’s build it in Python.

**A:** Implemented:

- `agent.py` — minimal agent loop with message history, LLM call, and tool execution.
- `requirements.txt` — `openai>=1.0.0`.
- `README.md` — setup and run instructions.

Initially included two tools: `get_current_time` and `run_calculator`.

---

## 3. One tool only: GET request to an API

**Q:** I want only one tool for GET requesting to an API.

**A:** Replaced the two tools with a single tool:

- **`get_request(url)`** — performs a GET to the given URL (using `urllib`), returns status and body. Tool schema and agent loop updated to use only this tool.

---

## 4. Use the Python `requests` package

**Q:** Use the Python requests package.

**A:** Switched the GET tool to `requests.get(url)` and added `requests>=2.28.0` to `requirements.txt`. Kept the same behavior: return status code and response body.

---

## 5. Remove error handling (keep it minimal)

**Q:** Let’s remove error handling, only the most basic.

**A:** Simplified `get_request` to:

- `resp = requests.get(url)`
- `return json.dumps({"status": resp.status_code, "body": resp.text})`

No try/except, no timeout, no truncation. Failures propagate as usual.

---

## 6. OpenAI via `requests.post` instead of SDK

**Q:** What would be the alternative using `request.post` to OpenAI, instead of using the SDK?

**A:** Use a direct HTTP call to the OpenAI Chat Completions API:

- **URL:** `https://api.openai.com/v1/chat/completions`
- **Method:** POST
- **Headers:** `Authorization: Bearer <OPENAI_API_KEY>`, `Content-Type: application/json`
- **Body:** `model`, `messages`, `tools`, `tool_choice` (same shape as SDK)

Parse `response.json()["choices"][0]["message"]` for content and `tool_calls`. This avoids the OpenAI SDK and uses only `requests`.

---

## 7. Groq using the `requests` package

**Q:** What about Groq using the requests package?

**A:** Switched the agent to Groq via `requests.post`:

- **URL:** `https://api.groq.com/openai/v1/chat/completions`
- **Headers:** `Authorization: Bearer <GROQ_API_KEY>`, `Content-Type: application/json`
- **Body:** same structure (model, messages, tools, tool_choice)
- **Model:** `llama-3.1-70b-versatile`
- **Env:** `GROQ_API_KEY`

Removed the OpenAI SDK from the project; only `requests` is used. Updated README for Groq.

---

## 8. Abstract the Groq API into a function

**Q:** Let’s abstract the Groq API into a function.

**A:** Added **`call_groq(messages, model="llama-3.1-70b-versatile", tools=None, tool_choice="auto")`**:

- Builds the payload (optionally with `tools` and `tool_choice`).
- Sends the POST request.
- Returns the assistant message dict (`choices[0].message`).

`run_agent()` now uses `message = call_groq(messages, tools=TOOL_SCHEMA)` instead of inlined request code. The Groq call is reusable elsewhere (e.g. different models or no tools).

---

## 9. Should we use the `yield` function in Python?

**Q:** Should we use the yield function in Python?

**A:** Use **`yield`** when you want:

- **Streaming:** expose intermediate steps (e.g. each assistant turn or tool result) so the caller can process or display them as they happen.
- **Token streaming:** if using Groq’s streaming API, consume the stream and `yield` chunks of text.

Use a normal **`return`** when you only need the final answer and don’t care about streaming or step-by-step progress. For a minimal agent that just returns the final string, `return` is enough; `yield` is optional for a nicer UX (e.g. printing each step).

---

## 10. Add CONVERSATION.md

**Q:** Add a CONVERSATION.md with our conversation.

**A:** This file — a log of the conversation and the decisions that shaped the current agent and codebase.
