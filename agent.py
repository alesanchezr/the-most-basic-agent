"""
Minimal agent loop: observe → decide → act → observe → repeat until done.
Single tool: GET request to any API URL.
"""
import os
import json
import requests

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


def call_groq(messages: list, model: str = "llama-3.1-70b-versatile", tools: list | None = None, tool_choice: str = "auto") -> dict:
    """Call Groq chat completions API. Returns the assistant message dict."""
    api_key = os.environ.get("GROQ_API_KEY")
    payload = {"model": model, "messages": messages}
    if tools is not None:
        payload["tools"] = tools
        payload["tool_choice"] = tool_choice
    resp = requests.post(
        GROQ_URL,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json=payload,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]


# --- Single tool: GET request to an API ---

def get_request(url: str) -> str:
    """Perform a GET request to the given URL. Returns status code and response body."""
    resp = requests.get(url)
    return json.dumps({"status": resp.status_code, "body": resp.text})

TOOLS = {"get_request": get_request}

TOOL_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "get_request",
            "description": "Perform a GET request to a URL (e.g. a REST API). Use this to fetch data from any public API.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Full URL to request (e.g. https://api.example.com/data)"},
                },
                "required": ["url"],
            },
        },
    },
]


def run_tool(name: str, arguments: dict) -> str:
    """Execute a tool by name with given arguments."""
    if name not in TOOLS:
        return f"Unknown tool: {name}"
    fn = TOOLS[name]
    try:
        result = fn(**arguments)
        return str(result)
    except Exception as e:
        return f"Tool error: {e}"


def run_agent(user_message: str, max_steps: int = 10) -> str:
    """
    Basic agent loop:
    1. Observe: current messages (user input + any tool results)
    2. Decide: LLM returns either a final answer or a tool call
    3. Act: if tool call, run it and append result
    4. Repeat until done or max_steps
    """
    messages = [{"role": "user", "content": user_message}]

    for step in range(max_steps):
        message = call_groq(messages, tools=TOOL_SCHEMA)

        # No tool calls → we're done
        tool_calls = message.get("tool_calls") or []
        if not tool_calls:
            return message.get("content") or "(no response)"

        # Act: run each tool call and collect results
        messages.append(
            {
                "role": "assistant",
                "content": message.get("content") or "",
                "tool_calls": [
                    {
                        "id": tc["id"],
                        "type": "function",
                        "function": {"name": tc["function"]["name"], "arguments": tc["function"]["arguments"]},
                    }
                    for tc in tool_calls
                ],
            }
        )
        # Possible yield here if we want the user to see agent thinking and acting in real time
        # but right now we just run the tools and append the results to the messages, the user will only see the final result
        for tc in tool_calls:
            name = tc["function"]["name"]
            args = json.loads(tc["function"]["arguments"]) if tc["function"].get("arguments") else {}
            result = run_tool(name, args)
            messages.append({"role": "tool", "tool_call_id": tc["id"], "content": result})

    return "(max steps reached)"


if __name__ == "__main__":
    import sys
    prompt = sys.argv[1] if len(sys.argv) > 1 else "Fetch https://api.github.com and tell me the current_user_url."
    print("User:", prompt)
    print("Agent:", run_agent(prompt))
