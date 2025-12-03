import json
from typing import Any, Dict, List

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.http import JsonResponse, HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from openai import OpenAI


_openai_client: OpenAI | None = None


def _get_openai_client() -> OpenAI:
    """Lazily instantiate and reuse the OpenAI client."""
    global _openai_client
    if _openai_client is None:
        if not settings.OPENAI_API_KEY:
            raise ImproperlyConfigured(
                "OPENAI_API_KEY is not configured. "
                "Set it in your environment before starting the server."
            )
        _openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
    return _openai_client


@ensure_csrf_cookie
def index(request: HttpRequest) -> HttpResponse:
    return render(request, "index.html")


@require_POST
def chat_completion(request: HttpRequest) -> JsonResponse:
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON payload."}, status=400)

    if not isinstance(payload, dict):
        return JsonResponse({"error": "Payload must be a JSON object."}, status=400)

    messages: List[Dict[str, Any]] = payload.get("messages", [])
    if not isinstance(messages, list) or not messages:
        return JsonResponse(
            {"error": "Request must include a non-empty 'messages' list."}, status=400
        )

    normalized_messages: List[Dict[str, str]] = []
    for message in messages:
        if not isinstance(message, dict):
            continue
        role = (message.get("role") or "user").strip()
        content = (message.get("content") or "").strip()
        if not content:
            continue
        normalized_messages.append({"role": role, "content": content})

    if not normalized_messages:
        return JsonResponse({"error": "Messages cannot be empty."}, status=400)

    try:
        client = _get_openai_client()
        response = client.responses.create(
            model=settings.OPENAI_MODEL,
            input=normalized_messages,
        )
        reply_text = response.output_text
    except ImproperlyConfigured as exc:
        return JsonResponse({"error": str(exc)}, status=500)
    except Exception as exc:  # pragma: no cover - defensive against SDK failures
        return JsonResponse(
            {"error": "OpenAI request failed.", "details": str(exc)}, status=502
        )

    return JsonResponse({"reply": reply_text})
