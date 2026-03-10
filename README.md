# urlkit

Parse, build, and manipulate URLs from the command line.

One file. Zero deps. Dissects URLs.

## Usage

```bash
# Parse
python3 urlkit.py parse "https://example.com/path?q=hello#top"

# Extract single field
python3 urlkit.py parse "https://example.com/path" -f host

# Encode/decode
python3 urlkit.py encode "hello world"
python3 urlkit.py decode "hello%20world"

# Build from parts
python3 urlkit.py build --host example.com --path /api -q key=val -q other=123

# Manipulate query params
python3 urlkit.py query "https://x.com?a=1&b=2" --set c=3 --del a

# Join/resolve URLs
python3 urlkit.py join "https://example.com/api/" "../docs/index.html"
```

## Requirements

Python 3.8+. No dependencies.

## License

MIT
