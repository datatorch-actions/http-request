import sys
import json
import ssl
import urllib.request
import urllib.error

try:
    import certifi

    _SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    _SSL_CONTEXT = None


def main():
    inputs = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}

    url = inputs.get("url")
    if not url:
        print("Input 'url' is required.", file=sys.stderr)
        sys.exit(1)

    method = (inputs.get("method") or "GET").upper()

    headers_raw = inputs.get("headers") or "{}"
    try:
        headers = json.loads(headers_raw)
    except json.JSONDecodeError as error:
        print(f"Input 'headers' is not valid JSON: {error}", file=sys.stderr)
        sys.exit(1)

    body = inputs.get("body") or ""
    data = body.encode("utf-8") if body else None

    request = urllib.request.Request(
        url, data=data, method=method, headers=headers
    )

    try:
        with urllib.request.urlopen(request, context=_SSL_CONTEXT) as response:
            status = response.status
            response_body = response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        status = error.code
        response_body = error.read().decode("utf-8")
    except urllib.error.URLError as error:
        print(f"Request failed: {error.reason}", file=sys.stderr)
        sys.exit(1)

    print(f"::status::{json.dumps(status)}")
    print(f"::body::{json.dumps(response_body)}")


if __name__ == "__main__":
    main()
