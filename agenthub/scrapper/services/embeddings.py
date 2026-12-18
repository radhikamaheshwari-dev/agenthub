
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from django.conf import settings


def generate_embedding(text, task="search_document"):
    """
    Generate an embedding using Ollama's nomic-embed-text model.

    task:
        search_document - for knowledge documents
        search_query    - for user search queries
    """

    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")

    if task not in ("search_document", "search_query"):
        raise ValueError("Invalid embedding task.")

    base_url = getattr(
        settings,
        "OLLAMA_BASE_URL",
        "http://localhost:11434",
    )

    model = getattr(
        settings,
        "OLLAMA_EMBED_MODEL",
        "nomic-embed-text",
    )

    input_text = f"{task}: {text}"

    payload = {
        "model": model,
        "input": input_text,
    }

    request = Request(
        f"{base_url.rstrip('/')}/api/embed",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))

    except (HTTPError, URLError, TimeoutError) as error:
        raise RuntimeError(
            f"Could not connect to Ollama: {error}"
        ) from error

    embeddings = result.get("embeddings")

    if not embeddings or not embeddings[0]:
        raise RuntimeError("Ollama returned no embedding.")

    vector = embeddings[0]

    if len(vector) != 768:
        raise RuntimeError(
            f"Expected 768 dimensions, received {len(vector)}."
        )

    return vector
