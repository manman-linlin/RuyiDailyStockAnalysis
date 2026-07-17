#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_api_key.py - LLM API Key validation script
================================================

Test whether a configured API key can successfully call the LLM provider.

Usage:
  # Auto-detect from .env
  python scripts/test_api_key.py

  # Specify key + model directly
  python scripts/test_api_key.py --key sk-xxx --model deepseek/deepseek-chat

  # List configured providers from .env
  python scripts/test_api_key.py --list
"""

import argparse
import os
import sys
import time


def env_config_source():
    """Locate the project .env relative to this script (project root)."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(script_dir, "..", ".env"),
        os.path.join(os.getcwd(), ".env"),
    ]
    for p in candidates:
        if os.path.isfile(p):
            return os.path.normpath(p)
    return None


def load_dotenv(env_path):
    """Minimal .env parser."""
    vars_ = {}
    if not os.path.isfile(env_path):
        return vars_
    with open(env_path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k and v:
                vars_[k] = v
    return vars_


def list_configs(env_path):
    """Print LLM-related env vars."""
    if not env_path or not os.path.isfile(env_path):
        print("No .env file found.")
        return
    vars_ = load_dotenv(env_path)
    llm_keys = [
        "DEEPSEEK_API_KEY", "DEEPSEEK_API_KEYS",
        "OPENAI_API_KEY", "OPENAI_API_KEYS",
        "GEMINI_API_KEY", "GEMINI_API_KEYS",
        "ANTHROPIC_API_KEY", "ANTHROPIC_API_KEYS",
        "ANSPIRE_API_KEYS", "AIHUBMIX_KEY",
        "LITELLM_MODEL", "LITELLM_CONFIG",
        "OPENAI_BASE_URL", "OPENAI_MODEL",
        "LLM_CHANNELS",
    ]
    print(f"Config file: {env_path}\n")
    found = False
    for k in llm_keys:
        v = vars_.get(k, "")
        if v:
            masked = v[:8] + "***" + v[-4:] if len(v) > 16 else v[:4] + "***"
            print(f"  {k} = {masked}")
            found = True
    if not found:
        print("  (No LLM env vars configured)")


def build_targets(args, env_path):
    """Build test targets from args or .env."""
    if args.key and args.model:
        return [{
            "model": args.model,
            "api_key": args.key,
            "api_base": args.base_url or None,
            "label": f"CLI: {args.model}",
        }]

    targets = []
    if not env_path:
        return targets
    vars_ = load_dotenv(env_path)

    # DeepSeek
    dk = vars_.get("DEEPSEEK_API_KEY") or (
        vars_.get("DEEPSEEK_API_KEYS", "").split(",")[0].strip()
    )
    if dk:
        model = vars_.get("LITELLM_MODEL") or "deepseek/deepseek-chat"
        targets.append({"model": model, "api_key": dk, "label": f"DeepSeek: {model}"})

    # OpenAI-compatible (OpenAI / AIHubmix / Anspire)
    openai_key = (
        vars_.get("OPENAI_API_KEY")
        or (vars_.get("OPENAI_API_KEYS", "").split(",")[0].strip())
        or vars_.get("AIHUBMIX_KEY")
        or (vars_.get("ANSPIRE_API_KEYS", "").split(",")[0].strip())
    )
    if openai_key:
        base_url = vars_.get("OPENAI_BASE_URL")
        model = vars_.get("LITELLM_MODEL") or vars_.get("OPENAI_MODEL") or "openai/gpt-5.5"
        targets.append({
            "model": model, "api_key": openai_key,
            "api_base": base_url or None,
            "label": f"OpenAI-compat: {model}" + (f" @ {base_url}" if base_url else ""),
        })

    # Gemini
    gk = vars_.get("GEMINI_API_KEY") or (
        vars_.get("GEMINI_API_KEYS", "").split(",")[0].strip()
    )
    if gk:
        model = vars_.get("LITELLM_MODEL") or "gemini/gemini-3.1-pro-preview"
        targets.append({"model": model, "api_key": gk, "label": f"Gemini: {model}"})

    # Anthropic
    ak = vars_.get("ANTHROPIC_API_KEY") or (
        vars_.get("ANTHROPIC_API_KEYS", "").split(",")[0].strip()
    )
    if ak:
        model = vars_.get("LITELLM_MODEL") or "anthropic/claude-sonnet-4-6"
        targets.append({"model": model, "api_key": ak, "label": f"Anthropic: {model}"})

    return targets


def test_single(target, timeout=30):
    """Test a single API key via litellm completion."""
    import litellm

    result = {
        "label": target["label"],
        "model": target["model"],
        "success": False,
        "response": "",
        "error": "",
        "elapsed": 0.0,
        "usage": {},
    }

    messages = [{"role": "user", "content": "Hi! Reply with just: OK"}]
    kwargs = {
        "model": target["model"],
        "messages": messages,
        "max_tokens": 16,
        "temperature": 0.0,
        "timeout": timeout,
    }
    if target.get("api_key"):
        kwargs["api_key"] = target["api_key"]
    if target.get("api_base"):
        kwargs["api_base"] = target["api_base"]

    t0 = time.time()
    try:
        resp = litellm.completion(**kwargs)
        elapsed = time.time() - t0
        content = resp.choices[0].message.content or ""
        result["success"] = True
        result["response"] = content.strip()
        result["elapsed"] = elapsed
        result["model_used"] = getattr(resp, "model", target["model"])
        result["usage"] = getattr(resp, "usage", {}) or {}
    except Exception as e:
        result["elapsed"] = time.time() - t0
        result["error"] = f"{type(e).__name__}: {e}"
        if len(result["error"]) > 300:
            result["error"] = result["error"][:300] + "..."

    return result


def main():
    parser = argparse.ArgumentParser(description="Test LLM API key availability")
    parser.add_argument("--key", help="API Key")
    parser.add_argument("--model", help="LiteLLM model string, e.g. deepseek/deepseek-chat")
    parser.add_argument("--base-url", help="API base URL for OpenAI-compatible endpoints")
    parser.add_argument("--timeout", type=int, default=30, help="Request timeout in seconds")
    parser.add_argument("--list", action="store_true", help="Only list env configs (no network)")
    args = parser.parse_args()

    env_path = env_config_source()

    if args.list:
        list_configs(env_path)
        return

    targets = build_targets(args, env_path)
    if not targets:
        print("\nNo API keys found in .env.")
        print("Usage: python scripts/test_api_key.py --key sk-xxx --model deepseek/deepseek-chat")
        print("       python scripts/test_api_key.py --list")
        return

    print(f"\n{'='*55}")
    print(f"  LLM API Key Validation")
    print(f"{'='*55}")
    print(f"  {len(targets)} target(s) to test\n")

    all_ok = True
    for i, t in enumerate(targets, 1):
        label = t["label"]
        print(f"  [{i}/{len(targets)}] Testing {label} ...", end=" ", flush=True)

        result = test_single(t, timeout=args.timeout)

        if result["success"]:
            model_used = result.get("model_used", t["model"])
            resp_preview = result["response"][:80]
            print(f"OK ({result['elapsed']:.1f}s)")
            print(f"      Actual model: {model_used}")
            print(f"      Response: {resp_preview}")
            usage = result.get("usage", {})
            if usage:
                pt = usage.get("prompt_tokens", "?")
                ct = usage.get("completion_tokens", "?")
                print(f"      Tokens: prompt={pt}, completion={ct}")
        else:
            all_ok = False
            print(f"FAIL ({result['elapsed']:.1f}s)")
            print(f"      Error: {result['error']}")
        print()

    print(f"{'='*55}")
    if all_ok:
        print(f"  ALL TESTS PASSED ({len(targets)}/{len(targets)})")
    else:
        print(f"  Some tests FAILED")
    print(f"{'='*55}\n")


if __name__ == "__main__":
    main()
