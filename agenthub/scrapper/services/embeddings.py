
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from django.conf import settings


def generate_embeddings(texts, task="search_document"):
    """
    Generate embeddings for multiple texts using Ollama.

    texts: List of strings.
    task: search_document or search_query.
    """

    if not texts:
        return []

    if task not in ("search_document", "search_query"):
        raise ValueError("Invalid embedding task.")

    if any(not text or not text.strip() for text in texts):
        raise ValueError("Texts cannot be empty.")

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

    input_texts = [
        f"{task}: {text}"
        for text in texts
    ]

    payload = {
        "model": model,
        "input": input_texts,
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

    if not embeddings or len(embeddings) != len(texts):
        raise RuntimeError(
            "Ollama returned an unexpected number of embeddings."
        )

    expected_dim = settings.EMBEDDING_DIM

    for vector in embeddings:
        if not vector or len(vector) != expected_dim:
            raise RuntimeError(
                f"Expected {expected_dim} dimensions."
            )

    return embeddings


def generate_embedding(text, task="search_document"):
    """
    Generate an embedding for a single text.
    """

    embeddings = generate_embeddings([text], task=task)

    if not embeddings:
        raise RuntimeError("Ollama returned no embedding.")

    return embeddings[0]
