#!/usr/bin/env python3
"""urlkit - Parse, build, and manipulate URLs from the command line.

One file. Zero deps. Dissects URLs.

Usage:
  urlkit.py parse "https://example.com/path?q=hello&lang=en#section"
  urlkit.py encode "hello world/foo"
  urlkit.py decode "hello%20world%2Ffoo"
  urlkit.py build --scheme https --host example.com --path /api --query "key=val"
  urlkit.py query "https://x.com?a=1&b=2" --get a
  urlkit.py query "https://x.com?a=1" --set b=2 --del a
  urlkit.py join "https://example.com/api/" "../docs/index.html"
"""

import argparse
import json
import sys
from urllib.parse import (
    urlparse, urlunparse, urlencode, parse_qs, parse_qsl,
    quote, unquote, urljoin, quote_plus, unquote_plus,
)


def cmd_parse(args):
    """Parse a URL into components."""
    u = urlparse(args.url)
    result = {
        "scheme": u.scheme,
        "host": u.hostname or "",
        "port": u.port,
        "path": u.path,
        "query": u.query,
        "fragment": u.fragment,
        "username": u.username,
        "password": u.password,
        "params": dict(parse_qsl(u.query)),
    }

    if args.field:
        val = result.get(args.field)
        if val is not None:
            print(val if not isinstance(val, dict) else json.dumps(val))
        else:
            print(f"Unknown field: {args.field}", file=sys.stderr)
            return 1
    else:
        for k, v in result.items():
            if v is not None and v != "" and v != {}:
                print(f"  {k:10} {v}" if not isinstance(v, dict) else f"  {k:10} {json.dumps(v)}")
    return 0


def cmd_encode(args):
    """URL-encode a string."""
    if args.plus:
        print(quote_plus(args.text))
    else:
        print(quote(args.text, safe=args.safe or ""))
    return 0


def cmd_decode(args):
    """URL-decode a string."""
    if args.plus:
        print(unquote_plus(args.text))
    else:
        print(unquote(args.text))
    return 0


def cmd_build(args):
    """Build a URL from components."""
    query = ""
    if args.query:
        params = []
        for q in args.query:
            if '=' in q:
                params.append(tuple(q.split('=', 1)))
            else:
                params.append((q, ''))
        query = urlencode(params)

    url = urlunparse((
        args.scheme or "https",
        args.host or "",
        args.path or "/",
        "",
        query,
        args.fragment or "",
    ))
    print(url)
    return 0


def cmd_query(args):
    """Manipulate query parameters."""
    u = urlparse(args.url)
    params = parse_qsl(u.query, keep_blank_values=True)

    if args.get:
        for key, val in params:
            if key == args.get:
                print(val)
                return 0
        return 1

    # Modifications
    if args.delete:
        for d in args.delete:
            params = [(k, v) for k, v in params if k != d]

    if args.set:
        for s in args.set:
            key, val = s.split('=', 1) if '=' in s else (s, '')
            params = [(k, v) for k, v in params if k != key]
            params.append((key, val))

    new_query = urlencode(params)
    new_url = urlunparse((u.scheme, u.netloc, u.path, u.params, new_query, u.fragment))
    print(new_url)
    return 0


def cmd_join(args):
    """Join/resolve a URL against a base."""
    print(urljoin(args.base, args.ref))
    return 0


def main():
    parser = argparse.ArgumentParser(description="Parse, build, and manipulate URLs")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("parse", help="Parse URL into components")
    p.add_argument("url")
    p.add_argument("-f", "--field", help="Extract single field")

    e = sub.add_parser("encode", help="URL-encode text")
    e.add_argument("text")
    e.add_argument("--plus", action="store_true", help="Use + for spaces")
    e.add_argument("--safe", help="Characters to not encode")

    d = sub.add_parser("decode", help="URL-decode text")
    d.add_argument("text")
    d.add_argument("--plus", action="store_true", help="Decode + as spaces")

    b = sub.add_parser("build", help="Build URL from parts")
    b.add_argument("--scheme", default="https")
    b.add_argument("--host", required=True)
    b.add_argument("--path", default="/")
    b.add_argument("--query", "-q", action="append")
    b.add_argument("--fragment")

    q = sub.add_parser("query", help="Manipulate query params")
    q.add_argument("url")
    q.add_argument("--get", help="Get param value")
    q.add_argument("--set", action="append", help="Set param (key=val)")
    q.add_argument("--del", "--delete", dest="delete", action="append", help="Delete param")

    j = sub.add_parser("join", help="Resolve URL reference")
    j.add_argument("base")
    j.add_argument("ref")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return 1

    cmds = {"parse": cmd_parse, "encode": cmd_encode, "decode": cmd_decode,
            "build": cmd_build, "query": cmd_query, "join": cmd_join}
    return cmds[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
