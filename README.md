# OpenAI Chat Service (Django)

An interactive web application that proxies chat-style conversations through a Django backend. The Python server owns the OpenAI API key, exposes a JSON endpoint at `/api/chat/`, and the browser-only frontend simply renders messages and forwards user prompts back to the backend.

## Features
- Django 5 backend with a dedicated `chat` app and CSRF-protected `/api/chat/` endpoint.
- Server-side OpenAI `responses.create` calls using the official `openai` Python SDK.
- Lightweight HTML/JS frontend that keeps the conversation context in the browser and renders assistant/user bubbles.
- Environment-variable driven configuration for `OPENAI_API_KEY` and optional `OPENAI_MODEL`.

## Getting Started
```bash
# 1. Activate the existing virtual environment (or create your own)
source Venv/bin/activate

# 2. Install backend dependencies
pip install -r requirements.txt

# 3. Set your OpenAI credentials (use a shell-safe method)
export OPENAI_API_KEY="sk-your-secret-key"
# Optional override (defaults to gpt-4.1-mini)
export OPENAI_MODEL="gpt-4.1-mini"

# 4. Apply database migrations
python manage.py migrate

# 5. Start the development server
python manage.py runserver
```

Visit http://127.0.0.1:8000/ to try the chat interface. The frontend script automatically sends CSRF-protected `POST` requests to `/api/chat/` with the conversation history so the assistant stays in context.

## API Contract
- **Endpoint:** `POST /api/chat/`
- **Payload shape:**
  ```json
  {
    "messages": [
      {"role": "system", "content": "context"},
      {"role": "user", "content": "message"}
    ]
  }
  ```
- **Response shape (200):**
  ```json
  {"reply": "Assistant response text"}
  ```
- **Failure cases:** returns `{ "error": "..." }` with HTTP 4xx/5xx if validation fails or the OpenAI call errors out.

## Customization Tips
- Update the system prompt in `templates/index.html` to steer the assistant's behavior.
- Pin a different OpenAI model via `OPENAI_MODEL` or extend `chat/views.py` to select models dynamically.
- Drop additional endpoints (e.g., logging, saved chats) inside `chat/urls.py`.
- Because every browser request flows through Django, your OpenAI key never leaves the server and you can safely add auth, rate limiting, or billing in one place.
