# GGUF Check

A small offline utility for checking a downloaded GGUF before loading it on a phone or computer. It recognizes the fixed GGUF v2/v3 header, shows the file size and SHA-256, and can compare the file to a checksum from the model publisher. It reads in chunks and needs only Python 3.9+; no model weights, dependencies, account, or network connection are required.

## Run

```sh
python gguf_check.py "path/to/model.gguf"
python gguf_check.py "path/to/model.gguf" --sha256 EXPECTED_64_HEX_CHARACTERS
python -m unittest discover -s tests -v
```

On Termux, point the command at the existing file, e.g. `"$HOME/storage/downloads/model.gguf"`. On Windows use `py -3` in place of `python` if needed. Exit codes: 0 for success, 1 for a file or verification error, 2 for invalid arguments.

**Limits:** A recognized header alone does not prove the download is complete, loadable, safe, or authentic. This tool does not parse tensors or run inference. For integrity verification, compare with a trusted publisher checksum. Termux and Windows need device testing; automated tests use synthetic fixtures.

## Türkçe

Model dosyasını yeniden indirmeden önce başlığını, boyutunu ve SHA-256 özetini kontrol eder. Yayıncının verdiği doğru özeti biliyorsan `--sha256` ile karşılaştır. Bu araç modeli çalıştırmaz ve yalnızca başlığın okunması dosyanın eksiksiz olduğunu göstermez.

## Contribute

Report issues with Python version, platform, and sanitized output. Do not share model weights, tokens, or private file paths. For patches, include a synthetic regression test and run the test command above.

MIT licensed. See LICENSE.
