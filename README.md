# 1TB of Humanity

**Turn a spare drive into a portable offline library.** Ask a local AI a question, check its answer against Wikipedia, or look up a Python function with Wi-Fi off.

Start with **592 MB** in an ordinary folder. Add full English Wikipedia, a stronger chat model, or hundreds of gigabytes of open weights for a future machine. The largest selection takes **891.52 GB**.

**v0.1 · Apple Silicon Mac · Python 3.11+ · Terminal and Finder**

## Build your first library

1. [Download the project ZIP](https://github.com/pabloiocom/1tb-of-humanity/archive/refs/heads/main.zip) and unzip it. Use a Mac with an M-series chip, macOS 14 or newer and native [Python 3.11 or newer](https://www.python.org/downloads/macos/).
2. Review the scripts, then open **Build.command** in Finder. Choose an existing folder on your Mac or an external drive. Use a trusted writable APFS volume for best results. The builder creates a folder called **Humanity**. It never partitions or formats a drive.
3. Press Return for the starter pack. Check the destination, required space and terms below. Type **YES** to download. Wait for the file checks to finish.
4. Open **Humanity → READ ME FIRST.txt**. Double-click **Light chat.command**, wait for the prompt, then ask a question. Type `/exit` to close it.
5. Open the Kiwix disk image in **Tools**, copy Kiwix to Applications and open a **Code** file. Try the Python manual. Switch off Wi-Fi and repeat both tests.

These are unsigned scripts. If macOS blocks a file, keep your security settings in place. Review the source and use the Terminal instructions below if you trust it. Install and test the tools on every Mac you plan to use before losing internet access.

## Choose a library

Enter pack names separated by spaces. Light chat is included with every build. The sizes below are incremental, in decimal GB.

| Pack | GB | What you get |
|---|---:|---|
| `chat` | 0.550 | Small Qwen 3.5 0.8B chat and llama.cpp |
| `reference` | 0.043 | Kiwix for Mac and 12 DevDocs manuals |
| `plus` | 6.599 | Qwen 3.5 9B chat and optional vision weights. Try 16 GB RAM or more |
| `wiki` | 127.421 | English Wikipedia with images, August 2026 snapshot, Kiwix format and local question answering |
| `research` | 6.165 | Archive of Whisper, Kokoro, PaddleOCR, layout and embedding models |
| `large` | 118.165 | Archive of Qwen 3.8 27B and Gemma 4 31B IT |
| `ergo` | 632.577 | Archive of Amazon Ergo MXFP4 and its optional draft model |

**My first pick for a 256 GB drive:** `reference plus wiki` uses about 134.61 GB. For a smaller drive try `reference plus` at 7.19 GB. Select `all` for the whole catalog. Leave room for filesystem overhead. FAT32 cannot store the large files.

**Run today.** The Mac shortcuts support local text chat and Wikipedia retrieval. Ask Wikipedia uses the article index, shows numbered passages and lets you read the article or ask a model to summarize. Try:

    Paris | Paris is the capital of which country?

Press S for the small model or A for the optional 9B model. Compare the reply to its cited passage. Search results can be unrelated, and models can invent answers. Ordinary chat has no access to the encyclopedia. To read Wikipedia without Python, include `reference` for Kiwix.

**Save for later.** The last three packs preserve the weights, selected documentation, source URLs and checksums. They require separate runtimes and appropriate hardware. For inference, available memory matters separately from disk size. A 16 GB Mac can store Ergo. Running it takes server-class hardware.

## Terminal

From the unzipped project folder, replace the example folder with one that already exists. The first command only shows sizes. The second asks before writing.

```sh
python3 -I build.py "/Volumes/My Drive" --packs reference plus wiki --plan
python3 -I build.py "/Volumes/My Drive" --packs reference plus wiki
python3 -I build.py "/Volumes/My Drive" --verify
```

- **Pause** with Control-C. Wait for the process to exit before ejecting. Resume with the same project version, destination and pack names. A host must still serve the pinned file and support byte ranges. If a partial transfer cannot resume, move only the affected .part file aside and retry.
- **Add a pack** by running the same version again. Previously completed packs stay selected. Existing downloads are rechecked. Generated guides and shortcuts are refreshed, so keep personal notes elsewhere.
- **Verify** reads all selected downloads and compares SHA-256 values with the project catalog. This can take hours. The drive also carries its own SHA256SUMS and library.json. A checksum detects changed bytes within the trust you place in this release.
- **Keep a second copy.** An interrupted build can leave partial files. Save the original builder ZIP separately. Do not rely on an external host keeping a file available forever.

## Sources and scope

This repository contains the builder, launchers and [download catalog](catalog.json). Files come directly from upstream hosts. Review the applicable licenses and usage policies before selecting packs or sharing a filled drive. The [MIT license](LICENSE) covers this project's original code. Downloaded models, software and articles have their own terms.

- [llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b13171), [small Qwen GGUF](https://huggingface.co/unsloth/Qwen3.5-0.8B-GGUF), [9B GGUF](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF)
- [Kiwix](https://kiwix.org/), [libzim](https://pypi.org/project/libzim/4.1.0/), [DevDocs](https://devdocs.io/), [Wikipedia contributors and licensing](https://en.wikipedia.org/wiki/Wikipedia:Copyrights)
- [Whisper](https://huggingface.co/ggerganov/whisper.cpp), [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), [PaddleOCR](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.8), [layout](https://huggingface.co/PaddlePaddle/PP-DocLayoutV4), [embeddings](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF)
- [Qwen 27B](https://huggingface.co/Qwen/Qwen3.8-27B), [Gemma 31B](https://huggingface.co/google/gemma-4-31B-it), [Ergo license](https://huggingface.co/Amazon-FMR/Ergo/blob/main/LICENSE.md), [Ergo draft](https://huggingface.co/Amazon-FMR/Ergo-dspark)

This first release targets Apple Silicon. Windows, Linux, Intel Macs, maps, the Gutenberg library, translation and dedicated speech or OCR launchers are outside v0.1. Downloading requires internet. Chat uses local files, and the launcher extracts verified runtime software into a temporary directory on each run.

## Contributing

Run `python3 -m unittest -v` for network-free tests. When proposing a new pack, include its public sources, terms, byte counts, SHA-256 values and an offline test someone else can repeat. Never commit weights, personal data or credentials.
