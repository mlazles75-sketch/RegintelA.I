"""Talking to Gemini: tool calling, retries, backup models and the citation check."""

import random
import time
from dataclasses import dataclass, field

import streamlit as st

from regintel.citations import check_citations, collect_urls, normalize
from regintel.config import PREFERRED_MODELS, secret
from regintel.tools import TOOL_LABELS, TOOLS

TEMPORARY_ERRORS = ("429", "500", "503", "UNAVAILABLE", "RESOURCE_EXHAUSTED",
                    "high demand", "overloaded")

_last_good_model = None   # try the model that worked last time first


@dataclass
class Answer:
    text: str | None = None              # final answer (after the citation check)
    model: str | None = None             # which Gemini model wrote it
    errors: list = field(default_factory=list)
    tool_calls: list = field(default_factory=list)    # [(tool_name, args), ...]
    sources: set = field(default_factory=set)         # every URL the tools returned
    removed_links: list = field(default_factory=list)  # links the citation check removed
    source_info: dict = field(default_factory=dict)   # url -> {"title", "kind", "date"} for display


SOURCE_KIND = {
    "search_sec_press_releases": "SEC",
    "search_federal_register": "Federal Register",
    "search_congress_bills": "Congress",
    "get_bill_status": "Congress",
    "search_edgar_filings": "EDGAR",
    "search_recent_deal_filings": "EDGAR",
    "get_company_filings": "EDGAR",
}


def describe_sources(tool_name: str, result: dict) -> dict:
    """Title, source type and date for each link a tool returned (used for the source cards)."""
    if not isinstance(result, dict):
        return {}
    items = result.get("results") if isinstance(result.get("results"), list) else [result]
    info = {}
    for item in items:
        if not isinstance(item, dict):
            continue
        for key in ("link", "filing_index"):
            url = item.get(key)
            if not url:
                continue
            title = item.get("title") or item.get("company") or item.get("bill") or url
            if tool_name in ("search_edgar_filings", "search_recent_deal_filings"):
                title = f"{item.get('company', '')} · {item.get('form', '')}".strip(" ·")
            elif tool_name == "get_company_filings":
                title = f"{result.get('company', '')} · {item.get('form', '')} · {item.get('description', '')}".strip(" ·")
            elif item.get("bill") and item.get("title"):
                title = f"{item['bill']}: {item['title']}"
            date = item.get("date") or item.get("published") or item.get("filed") or item.get("introduced") or ""
            info[normalize(url)] = {"title": title, "kind": SOURCE_KIND.get(tool_name, "Source"),
                                    "date": str(date), "url": url}
    return info


def get_gemini():
    """Return (client, model_order) or (None, []) if no API key is configured."""
    key = secret("GEMINI_API_KEY")
    if not key:
        return None, []
    return _connect_gemini(key)


@st.cache_resource(show_spinner=False)
def _connect_gemini(key):
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=key, http_options=types.HttpOptions(timeout=45_000))  # 45s max per request
    try:
        available = {m.name.replace("models/", "") for m in client.models.list()
                     if "generateContent" in (m.supported_actions or [])}
        models = [m for m in PREFERRED_MODELS if m in available]
    except Exception:
        models = []
    return client, models or PREFERRED_MODELS


def _run_with_tools(client, model, contents, config, use_tools, on_status, answer: Answer):
    """One model attempt. If tools are on, let the model call them (up to 5 rounds)."""
    from google.genai import types

    for _ in range(5 if use_tools else 1):
        resp = client.models.generate_content(model=model, contents=contents, config=config)
        calls = resp.function_calls if use_tools else None
        if not calls:
            return resp.text
        contents.append(resp.candidates[0].content)   # keep the model's tool request
        parts = []
        for call in calls:
            args = dict(call.args or {})
            answer.tool_calls.append((call.name, args))
            if on_status:
                hint = args.get("query") or args.get("bill_number") or ""
                on_status(f"{TOOL_LABELS.get(call.name, call.name)}… {hint}".strip())
            fn = TOOLS.get(call.name)
            try:
                result = fn(**args) if fn else {"error": f"Unknown tool {call.name}"}
            except Exception as e:
                result = {"error": str(e)[:300]}
            answer.sources |= collect_urls(result)
            answer.source_info.update(describe_sources(call.name, result))
            parts.append(types.Part.from_function_response(name=call.name, response={"result": result}))
        contents.append(types.Content(role="user", parts=parts))
    # Too many lookups: ask for a final answer with what it has
    final_cfg = config.model_copy(update={"tools": None})
    return client.models.generate_content(model=model, contents=contents, config=final_cfg).text


def ask_gemini(contents, system_instruction=None, retries_per_model=2, on_status=None,
               use_tools=False, trusted_urls=()) -> Answer:
    """Ask Gemini. With use_tools=True it can search live sources, and every link in
    the answer is checked against the URLs those searches (plus `trusted_urls`) returned."""
    global _last_good_model
    answer = Answer()
    client, models = get_gemini()
    if client is None:
        answer.errors.append("GEMINI_API_KEY is not set.")
        return answer
    from google.genai import types

    if isinstance(contents, str):
        contents = [{"role": "user", "parts": [{"text": contents}]}]
    base_contents = [c if isinstance(c, types.Content) else types.Content.model_validate(c) for c in contents]
    cfg = {"system_instruction": system_instruction} if system_instruction else {}
    if use_tools:
        cfg["tools"] = list(TOOLS.values())
        cfg["automatic_function_calling"] = types.AutomaticFunctionCallingConfig(disable=True)
    config = types.GenerateContentConfig(**cfg)

    order = sorted(models, key=lambda m: m != _last_good_model)
    for model in order[:3]:   # at most 3 models, so a bad moment can't hang for minutes
        for attempt in range(retries_per_model):
            if on_status:
                on_status(f"Asking {model}…" if attempt == 0 else f"{model} is busy, retrying…")
            answer.tool_calls, answer.sources, answer.source_info = [], set(), {}
            try:
                text = _run_with_tools(client, model, list(base_contents), config, use_tools, on_status, answer)
                if text:
                    _last_good_model = model
                    answer.model = model
                    if use_tools:
                        text, answer.removed_links = check_citations(text, answer.sources | set(trusted_urls))
                    answer.text = text
                    return answer
                break
            except Exception as e:
                msg = str(e)
                if attempt == retries_per_model - 1 or not any(c in msg for c in TEMPORARY_ERRORS):
                    answer.errors.append(f"{model}: {msg[:300]}")
                if "API_KEY_INVALID" in msg or "PERMISSION_DENIED" in msg:
                    return answer   # bad key: no point trying other models
                if any(code in msg for code in TEMPORARY_ERRORS):
                    time.sleep(2 + random.uniform(0, 1))
                else:
                    break
    return answer
