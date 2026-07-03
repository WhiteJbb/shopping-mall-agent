import os

import httpx


PROVIDERS = ["claude", "gpt", "gemini", "skt_ax_k1"]

PROVIDER_LABELS = {
    "claude": "Claude",
    "gpt": "GPT",
    "gemini": "Gemini",
    "skt_ax_k1": "SKT AX K1",
}

# gpt/gemini/skt_ax_k1은 모두 OpenAI 호환 chat completions 스펙을 쓰므로 설정만 다르게 둔다.
# Gemini는 구글이 제공하는 OpenAI 호환 엔드포인트(v1beta/openai/chat/completions)를 사용한다.
_OPENAI_COMPATIBLE = {
    "gpt": {
        "url": "https://api.openai.com/v1/chat/completions",
        "key_env": "OPENAI_API_KEY",
        "model_env": "OPENAI_MODEL",
        "default_model": "gpt-4o-mini",
    },
    "gemini": {
        "url": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
        "key_env": "GEMINI_API_KEY",
        "model_env": "GEMINI_MODEL",
        "default_model": "gemini-2.5-flash",
    },
    "skt_ax_k1": {
        "url": "https://awf-gw.adot.ai/v1/chat/completions",
        "key_env": "SKT_AX_API_KEY",
        "model_env": "SKT_AX_MODEL",
        "default_model": "A.X-K1",
    },
}


class ModelAdapterError(Exception):
    def __init__(self, message: str, provider: str | None = None):
        super().__init__(message)
        self.provider = provider


def resolve_model(provider: str) -> str:
    """트레이스 기록용으로, 실제 호출에 쓰인 모델명을 돌려준다."""
    if provider == "claude":
        return os.environ.get("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001")
    if provider in _OPENAI_COMPATIBLE:
        config = _OPENAI_COMPATIBLE[provider]
        return os.environ.get(config["model_env"], config["default_model"])
    return provider


def generate(provider: str, system_prompt: str, messages: list[dict]) -> str:
    if provider == "claude":
        return _generate_claude(system_prompt, messages)
    if provider in _OPENAI_COMPATIBLE:
        return _generate_openai_compatible(provider, system_prompt, messages)
    raise ModelAdapterError(f"지원하지 않는 모델 provider입니다: {provider}", provider)


def _generate_claude(system_prompt: str, messages: list[dict]) -> str:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ModelAdapterError("ANTHROPIC_API_KEY 환경변수가 설정되어 있지 않습니다.", "claude")

    model = os.environ.get("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001")
    response = httpx.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "system": system_prompt,
            "messages": messages,
            "max_tokens": 800,
        },
        timeout=30.0,
    )
    data = response.json()
    if response.status_code >= 400:
        message = (data.get("error") or {}).get("message", "Claude 호출에 실패했습니다.")
        raise ModelAdapterError(message, "claude")

    parts = data.get("content", [])
    return "".join(part.get("text", "") for part in parts if part.get("type") == "text").strip()


def _generate_openai_compatible(provider: str, system_prompt: str, messages: list[dict]) -> str:
    config = _OPENAI_COMPATIBLE[provider]
    api_key = os.environ.get(config["key_env"])
    if not api_key:
        raise ModelAdapterError(f"{config['key_env']} 환경변수가 설정되어 있지 않습니다.", provider)

    model = os.environ.get(config["model_env"], config["default_model"])
    payload_messages = [{"role": "system", "content": system_prompt}, *messages]
    response = httpx.post(
        config["url"],
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={"model": model, "messages": payload_messages, "temperature": 0.3},
        timeout=30.0,
    )
    data = response.json()
    # Gemini 등 일부 OpenAI 호환 엔드포인트는 에러 응답을 배열로 감싸서 준다 (예: [{"error": {...}}]).
    if isinstance(data, list):
        data = data[0] if data else {}
    if response.status_code >= 400:
        error = data.get("error") if isinstance(data, dict) else None
        message = error.get("message") if isinstance(error, dict) else (data.get("message") if isinstance(data, dict) else None)
        raise ModelAdapterError(message or f"{PROVIDER_LABELS.get(provider, provider)} 호출에 실패했습니다.", provider)

    choices = data.get("choices") or []
    if not choices:
        raise ModelAdapterError(f"{PROVIDER_LABELS.get(provider, provider)} 응답 형식이 올바르지 않습니다.", provider)
    return choices[0]["message"]["content"].strip()
