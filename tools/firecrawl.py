#!/usr/bin/env python3
"""Fetch one public URL via Firecrawl v2; return JSON, never print credentials."""

import argparse
import ipaddress
import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

API = "https://api.firecrawl.dev/v2/scrape"
ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 10 * 1024 * 1024


def api_key():
    value = os.environ.get("FIRECRAWL_API_KEY", "").strip()
    if value:
        return value
    env_file = ROOT / ".env"
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            name, sep, value = line.partition("=")
            if sep and name.strip() == "FIRECRAWL_API_KEY":
                value = value.strip()
                if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                    value = value[1:-1]
                return value.strip()
    return ""


def validate_url(url):
    parsed = urlsplit(url)
    host = (parsed.hostname or "").lower().rstrip(".")
    if parsed.scheme not in ("http", "https") or not host or parsed.username or parsed.password:
        raise ValueError("Provide a public HTTP(S) URL without credentials.")
    if host == "localhost" or host.endswith((".localhost", ".local", ".internal")) or "." not in host:
        raise ValueError("Only public website URLs are supported.")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return
    if not address.is_global:
        raise ValueError("Non-public IP addresses are not supported.")


class NoRedirect(HTTPRedirectHandler):
    """Never forward an Authorization header to a redirected API host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def scrape(url, key):
    validate_url(url)
    if not key or key == "YOUR_FIRECRAWL_API_KEY":
        raise ValueError("Set FIRECRAWL_API_KEY in your environment or local .env.")
    payload = json.dumps({
        "url": url,
        "formats": ["markdown", "links"],
        "onlyMainContent": False,
        "maxAge": 0,
        "timeout": 45000,
    }).encode("utf-8")
    req = Request(API, data=payload, method="POST", headers={
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json",
    })
    with build_opener(NoRedirect()).open(req, timeout=55) as response:
        body = response.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError("Firecrawl response exceeds the configured size limit.")
    result = json.loads(body)
    if not isinstance(result, dict) or result.get("success") is not True:
        raise ValueError("Firecrawl did not return a successful scrape.")
    data = result.get("data") or {}
    if not isinstance(data, dict) or not isinstance(data.get("markdown"), str) or not data["markdown"].strip():
        raise ValueError("No usable Markdown returned by Firecrawl.")
    metadata = data.get("metadata") or {}
    if not isinstance(metadata, dict):
        metadata = {}
    status = metadata.get("statusCode")
    if isinstance(status, int) and not 200 <= status < 300:
        raise ValueError("The target page returned HTTP " + str(status) + ".")
    return {
        "success": True,
        "url": url,
        "markdown": data["markdown"],
        "links": data.get("links", []),
        "metadata": metadata,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="A public news listing or article URL")
    args = parser.parse_args()
    try:
        result = scrape(args.url, api_key())
    except HTTPError as exc:
        print(json.dumps({"success": False, "error": "Firecrawl HTTP " + str(exc.code)}))
        return 1
    except (URLError, TimeoutError, OSError):
        print(json.dumps({"success": False, "error": "Firecrawl unavailable or timed out."}))
        return 1
    except (ValueError, TypeError):
        # Do not echo arbitrary exception text or upstream error payloads.
        print(json.dumps({"success": False, "error": "Invalid URL, missing key or unusable response. Check local configuration and source status."}))
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
