"""Gemini through Vertex AI or an API key, set up the same way as apartment-estimator."""
import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()


def get_model(timeout=240, name=None, tries=2):
    # name: which model, e.g. "google_genai:gemini-4-hydrogen" (default: AI_MODEL from .env)
    # tries: how many times one call is sent before it counts as failed (2 = first try + 1 re-send)
    # timeout: seconds to wait for one answer; after it the call is sent again
    # With GOOGLE_API_KEY set the model is reached with that key; otherwise through Vertex AI with the Google login
    # in GOOGLE_APPLICATION_CREDENTIALS (`make login`).
    name = name or os.environ["AI_MODEL"]
    if os.environ.get("GOOGLE_API_KEY"):
        return init_chat_model(name, max_retries=tries, timeout=timeout)
    return init_chat_model(
        name,
        vertexai=True,
        project=os.environ["GOOGLE_CLOUD_PROJECT"],
        location=os.environ.get("GOOGLE_CLOUD_LOCATION", "global"),
        max_retries=tries,
        timeout=timeout,
    )


def ask(model, answer, content, usage=None):
    """The model's answer as an `answer` (a pydantic class). An unreadable answer is asked for once more.
    usage: a dict that collects the calls and tokens."""
    asked = model.with_structured_output(answer, include_raw=True)
    for _ in range(2):
        out = asked.invoke([{"role": "user", "content": content}])
        used = getattr(out["raw"], "usage_metadata", None) or {}
        if usage is not None:
            usage["calls"] = usage.get("calls", 0) + 1
            for k in ("input_tokens", "output_tokens"):
                usage[k] = usage.get(k, 0) + used.get(k, 0)
        if out.get("parsed") and not out.get("parsing_error"):
            return out["parsed"]
    raise ValueError(f"unreadable answer: {out.get('parsing_error')}")


if __name__ == "__main__":
    reply = get_model().invoke("Say hello in Georgian.")
    print(reply.text)
    print(reply.usage_metadata)
