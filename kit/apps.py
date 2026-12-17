import os
import sys
import tempfile
import zipfile
from pathlib import Path

os.environ.update(
    HF_HUB_OFFLINE="1",
    TRANSFORMERS_OFFLINE="1",
    HF_HUB_DISABLE_TELEMETRY="1",
    PYTORCH_ENABLE_MPS_FALLBACK="1",
)
base = Path(__file__).resolve().parent


def translate(a, b, text):
    import ctranslate2
    import sentencepiece

    if a == b:
        return text
    if "en" not in (a, b):
        return translate("en", b, translate(a, "en", text))
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(base / "Languages" / f"{a}-{b}.argosmodel") as z:
            for name in z.namelist():
                if "/model/" in name or name.endswith(
                    ("sentencepiece.model", "bpe.model")
                ):
                    z.extract(name, tmp)
        folder = next(Path(tmp).glob("*/model")).parent
        tr = ctranslate2.Translator(
            str(folder / "model"), device="cpu", inter_threads=1, intra_threads=4
        )
        if (folder / "sentencepiece.model").exists():
            sp = sentencepiece.SentencePieceProcessor(
                model_file=str(folder / "sentencepiece.model")
            )
            src = sp.encode(text, out_type=str)
            decode = lambda x: "".join(x).replace("▁", " ").strip()
        else:
            from sacremoses import (
                MosesDetokenizer,
                MosesPunctNormalizer,
                MosesTokenizer,
            )
            from subword_nmt.apply_bpe import BPE

            with (folder / "bpe.model").open() as f:
                src = BPE(f).segment_tokens(
                    MosesTokenizer(lang=a).tokenize(
                        MosesPunctNormalizer(lang=a).normalize(text)
                    )
                )
            decode = lambda x: MosesDetokenizer(lang=b).detokenize(
                " ".join(x).replace("@@ ", "").split()
            )
        if len(src) > 250:
            sys.exit("Use a shorter passage.")
        return decode(
            tr.translate_batch([src], beam_size=4, max_decoding_length=400)[
                0
            ].hypotheses[0]
        )


def ocr(file):
    import torch
    from PIL import Image, ImageOps
    from transformers import AutoModelForImageTextToText, AutoProcessor

    torch.set_num_threads(4)
    path = base.parent / "Models/PaddlePaddle/PaddleOCR-VL-1.8"
    im = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
    im.thumbnail((1400, 1400))
    model = AutoModelForImageTextToText.from_pretrained(
        path, local_files_only=True, dtype=torch.float32
    ).eval()
    proc = AutoProcessor.from_pretrained(path, local_files_only=True)
    msgs = [
        dict(
            role="user",
            content=[dict(type="image", image=im), dict(type="text", text="OCR:")],
        )
    ]
    inputs = proc.apply_chat_template(
        msgs,
        add_generation_prompt=True,
        tokenize=True,
        return_dict=True,
        return_tensors="pt",
    )
    with torch.inference_mode():
        tokens = model.generate(**inputs, max_new_tokens=1024, do_sample=False)
    return proc.decode(
        tokens[0, inputs["input_ids"].shape[-1] :], skip_special_tokens=True
    )


def picture(prompt, path):
    import torch
    from diffusers import StableDiffusionXLPipeline

    pipe = StableDiffusionXLPipeline.from_pretrained(
        base / "SDXL-Turbo",
        local_files_only=True,
        variant="fp16",
        use_safetensors=True,
        torch_dtype=torch.float16,
        add_watermarker=False,
    )
    pipe.to("mps")
    pipe.enable_attention_slicing()
    pipe(
        prompt=prompt, num_inference_steps=1, guidance_scale=0.0, width=512, height=512
    ).images[0].save(path)


if __name__ == "__main__":
    task = sys.argv[1]
    if task == "Translate":
        print("en English   es Spanish   de German   fr French   it Italian")
        a = input("From (two letters) > ").strip().lower()
        b = input("To (two letters) > ").strip().lower()
        if not {a, b} <= set("en es de fr it".split()):
            sys.exit("Use one of the listed codes.")
        while line := input("One short sentence or Return to quit > ").strip():
            print(translate(a, b, line))
    elif task == "OCR":
        text = ocr(sys.argv[2])
        print(text)
        if len(sys.argv) > 3:
            (Path(sys.argv[3]) / "Text.txt").write_text(text)
    elif task == "Picture":
        if not (
            base / "SDXL-Turbo/unet/diffusion_pytorch_model.fp16.safetensors"
        ).exists():
            sys.exit("Image download incomplete.")
        picture(
            input("Describe a picture in English > "), Path(sys.argv[2]) / "Picture.png"
        )
