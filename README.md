# 1TB Drive  -  Local Intelligence 

**Turn a spare drive into a portable offline library.** Ask a local AI a question, check its answer against Wikipedia, or look up a Python function with Wi-Fi off.

[**Download the Mac builder**](https://github.com/pabloiocom/1tb-of-humanity/releases/download/v0.2.0/1tb-of-humanity-mac.zip) · [Release and checksums](https://github.com/pabloiocom/1tb-of-humanity/releases/tag/v0.2.0)

## Choose your edition

| Type | Edition | Download | What you get |
|---|---|---:|---|
| **1** | **Pocket** | 7.19 GB | Qwen 0.8B and 9B chat, Kiwix and 12 coding manuals |
| **2** | **Essential** | 134.61 GB | Pocket plus English Wikipedia with images, search and answers with source passages |
| **3** | **Complete** | ≈922.36 GB | Essential plus the full model archive, speech, images, OCR, translation, books, seven maps and recovery tools |

**For a spare 1 TB drive, choose 3.** Start with at least 940 GB free. The first book search offers to build a separate index and needs 17 GB of working space. At a sustained 150 Mbps, downloading Complete takes at least 14 hours before disk checks and server slowdowns. You can pause and resume.

The ZIP contains a small builder. It fetches the files you select directly to your drive. The three sizes apply to new libraries. Adding an edition keeps your existing packs.

## Build your first library

1. Unzip the builder. Use a Mac with an M-series chip, macOS 14 or newer and native [Python 3.11 or newer](https://www.python.org/downloads/macos/).
2. Review the scripts, then open **Build.command** in Finder. Choose an existing folder on your Mac or an external drive. Use a trusted writable APFS volume for best results. The builder creates a folder called **Humanity**. It never partitions or formats a drive.
3. Type **1**, **2** or **3** and press Return. Return alone selects Pocket. Check the destination, required space and terms below. Type **YES** to download. Wait for the file checks to finish.
4. Open **Humanity → START HERE.html** for the searchable index and **READ ME FIRST.txt** for offline help. Double-click **Light chat.command**, wait for the prompt, then ask a question. Type `/exit` to close it.
5. Open the Kiwix disk image in **Tools**, copy Kiwix to Applications and open a **Code** file. Try the Python manual. Switch off Wi-Fi and repeat both tests.

These are unsigned scripts. If macOS blocks a file, keep your security settings in place. Review the source and use the Terminal instructions below if you trust it. Install and test the tools on every Mac you plan to use before losing internet access.

## Inside Complete

Open **Offline extras.command**. Choose **8** once to install the saved packages locally for translation, OCR and image generation. These features need native Python 3.12 from python.org and about 3 GB on the Mac. Complete saves a Python installer and 62 wheels for offline setup. Try each tool before going offline.

- **Translate** between English, French, German, Italian and Spanish. Other pairs pass through English.
- **Read a photo** with PaddleOCR or **make a picture** with SDXL Turbo. Image generation is experimental and can put heavy memory pressure on a 16 GB Mac.
- **Browse maps** of Austria, France, Germany, Italy, Portugal, Spain and Switzerland with the saved Java viewer.
- **Search books** by title, number or author. The catalog works immediately. Prepare the Project Gutenberg plain texts once for offline reading. Allow several hours.
- **Transcribe audio.command** saves text and subtitles with Whisper. **Read text aloud.command** uses installed Mac voices.
- **Recover on another Mac** with the guide and saved installer. The included Windows and Ubuntu x64 llama.cpp runtimes are for manual setup. Finder shortcuts run on Apple Silicon only.

[Offline instructions](kit/Guide.txt) · [Download inventory](catalog.json)

## Custom packs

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
| `extras` | ≈30.836 | Tools and data described above. Also selects research and reference. |

Select `all` for Complete. For a minimal 592 MB library enter `reference`. Avoid FAT32 because it cannot store large files.

**Run today.** The Mac shortcuts support local text chat and Wikipedia retrieval. Ask Wikipedia uses the article index, shows numbered passages and lets you read the article or ask a model to summarize. Try:

    Paris | Paris is the capital of which country?

Press S for the small model or A for the optional 9B model. Compare the reply to its cited passage. Search results can be unrelated, and models can invent answers. Ordinary chat has no access to the encyclopedia. To read Wikipedia without Python, include `reference` for Kiwix.

**Save for later.** The research, large and ergo packs preserve the weights, selected documentation, source URLs and checksums. They require separate runtimes and appropriate hardware. For inference, available memory matters separately from disk size. A 16 GB Mac can store Ergo. Running it takes server-class hardware.

## Terminal

From the unzipped project folder, replace the example folder with one that already exists. Use `pocket`, `essential` or `complete`. The first command only shows sizes. The second asks before writing.

```sh
python3 -I build.py "/Volumes/My Drive" --edition complete --plan
python3 -I build.py "/Volumes/My Drive" --edition complete
python3 -I build.py "/Volumes/My Drive" --verify
```

- **Pause** with Control-C. Wait for the process to exit before ejecting. Resume with the same project version, destination and pack names. A host must still serve the pinned file and support byte ranges. If a partial transfer cannot resume, move only the affected .part file aside and retry.
- **Add a pack** by running the same version again. Previously completed packs stay selected. Existing downloads are rechecked. Generated guides and shortcuts are refreshed, so keep personal notes elsewhere.
- **Verify** reads all selected downloads and compares SHA-256 values with the project catalog for 358 pinned files. The seven maps and two book feeds change over time. Their sizes are estimates. The builder checks their structure and records a local SHA-256 on first download. Later checks detect changes to that copy. Those nine initial hashes have no independent publisher verification. This can take hours. The drive also carries its own SHA256SUMS and library.json. A checksum detects changed bytes within the trust you place in this release.
- **Keep a second copy.** An interrupted build can leave partial files. Save the original builder ZIP separately. Do not rely on an external host keeping a file available forever.

## Sources and scope

This repository contains the builder, launchers and [download catalog](catalog.json). Files come directly from upstream hosts. Review the applicable licenses and usage policies before selecting packs or sharing a filled drive. The [MIT license](LICENSE) covers this project's original code. Downloaded models, software and articles have their own terms.

- [llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b13171), [small Qwen GGUF](https://huggingface.co/unsloth/Qwen3.5-0.8B-GGUF), [9B GGUF](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF)
- [Kiwix](https://kiwix.org/), [libzim](https://pypi.org/project/libzim/4.1.0/), [DevDocs](https://devdocs.io/), [Wikipedia contributors and licensing](https://en.wikipedia.org/wiki/Wikipedia:Copyrights)
- [Whisper](https://huggingface.co/ggerganov/whisper.cpp), [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), [PaddleOCR](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.8), [layout](https://huggingface.co/PaddlePaddle/PP-DocLayoutV4), [embeddings](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF)
- [Qwen 27B](https://huggingface.co/Qwen/Qwen3.8-27B), [Gemma 31B](https://huggingface.co/google/gemma-4-31B-it), [Ergo license](https://huggingface.co/Amazon-FMR/Ergo/blob/main/LICENSE.md), [Ergo draft](https://huggingface.co/Amazon-FMR/Ergo-dspark)

- [SDXL Turbo and license](https://huggingface.co/stabilityai/sdxl-turbo), [Argos Translate](https://github.com/argosopentech/argospm-index), [Project Gutenberg terms](https://www.gutenberg.org/policy/license.html)
- [Mapsforge](https://download.mapsforge.org/), [OpenStreetMap contributors, ODbL](https://www.openstreetmap.org/copyright), [Temurin](https://adoptium.net/), [Python](https://www.python.org/), [PyPI](https://pypi.org/)
- The release includes an Apple Silicon CPU build of [whisper.cpp v1.9.6](https://github.com/ggml-org/whisper.cpp/releases/tag/v1.9.6) with its [license](kit/LICENSE-whisper.cpp.txt) and [build recipe](kit/build-speech.sh).

## Privacy and troubleshooting

The builder reads its catalog and the managed Humanity folder. It downloads over HTTPS and has no upload or telemetry step. Download servers see the requested URLs and your IP address. Keep recordings, photos, outputs and private documents outside any folder you share. Verification checks the listed downloads only. It will not detect unrelated files someone added to the drive. Share the builder link instead of handing out a used disk.

If a map or book feed changes mid-download, move only its unfinished `.part` and matching `.version` aside, then resume. If an upstream file disappears, keep your partial library. Check the release page for updates. Only use software from a source and drive you trust.

## Contributing

Run `python3 -m unittest -v` for network-free tests. When proposing a new pack, include its public sources, terms, byte counts, SHA-256 values and an offline test someone else can repeat. Never commit weights, personal data or credentials.
