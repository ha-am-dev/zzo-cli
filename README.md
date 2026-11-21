# zzo-cli

Command line client for the [ZZO](https://zzo.kr) link service — shorten URLs, fetch a QR image, no API key needed for the public endpoints.

## Install

```bash
git clone https://github.com/ha-am-dev/zzo-cli.git
cd zzo-cli
# no dependencies, Python 3.9+
python3 zzo.py --help
```

Optional, as a shell command:

```bash
install -m 755 zzo.py ~/.local/bin/zzo
zzo shorten https://example.com/a/very/long/url
```

## Usage

```bash
# create a short link
python3 zzo.py shorten https://example.com/a/very/long/url
# {"code": "Ab3d", "url": "https://zzo.kr/Ab3d"}

# custom code
python3 zzo.py shorten https://example.com/docs --alias my-docs

# QR image for a short link (PNG)
python3 zzo.py qr https://zzo.kr/Ab3d -o link.png --size 512
```

## API behind it

| Command | Endpoint |
| --- | --- |
| `shorten` | `POST https://zzo.kr/api/shorten` with `{"url": "...", "alias": "..."}` |
| `qr` | `GET https://zzo.kr/api/qr/download?url=<encoded>&size=512` |

Rate limits and link lifetimes are documented at <https://zzo.kr/ko/url/api>. Short codes without an account use the default lifetime; see <https://zzo.kr/ko/url/faq> for details.

## Exit codes

- `0` success
- `1` HTTP or network error (message on stderr)
- `2` invalid usage

## Notes

- `zzo.kr` destinations are rejected by the service (no self-shortening).
- The client sends a plain library user agent and follows nothing else; it does not retry, so rate limits surface immediately.
- Want server-to-server use with an API key? The REST spec is at <https://zzo.kr/api/openapi.json>.

## License

MIT — see [LICENSE](LICENSE).
