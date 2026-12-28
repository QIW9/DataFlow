"""Loopback-only CPU inference for local synthetic test fixtures. No cloud keys."""

import base64
from io import BytesIO
import os
from pathlib import Path
import sys
import time

from flask import Flask, jsonify, request
import torch
from werkzeug.serving import make_server

assets = Path(os.environ["DF_ASSETS"])
app = Flask(__name__)
torch.set_num_threads(4)


@app.get("/health")
def health():
    return {"ok": True}


def text_endpoint():
    from sentence_transformers import SentenceTransformer
    from transformers import AutoTokenizer, AutoModelForCausalLM

    tokenizer = AutoTokenizer.from_pretrained(assets / "qwen", local_files_only=True)
    generator = AutoModelForCausalLM.from_pretrained(
        assets / "qwen", local_files_only=True, dtype=torch.float32,
    ).eval()
    encoder = SentenceTransformer(str(assets / "minilm"), device="cpu", local_files_only=True)

    @app.post("/v1/chat/completions")
    def chat():
        body = request.get_json()
        tokens = tokenizer.apply_chat_template(
            body["messages"], add_generation_prompt=True, return_tensors="pt", return_dict=True,
        )
        with torch.inference_mode():
            output = generator.generate(
                **tokens, do_sample=False, max_new_tokens=min(body.get("max_tokens", 32), 64),
                pad_token_id=tokenizer.eos_token_id,
            )
        text = tokenizer.decode(output[0, tokens["input_ids"].shape[1]:], skip_special_tokens=True)
        return reply(body, text)

    @app.post("/v1/embeddings")
    def embed():
        body = request.get_json()
        words = body["input"]
        if isinstance(words, str):
            words = [words]
        with torch.inference_mode():
            vectors = encoder.encode(words, show_progress_bar=False).tolist()
        return jsonify(
            model=body["model"], object="list",
            data=[dict(index=i, object="embedding", embedding=v) for i, v in enumerate(vectors)],
        )


def vision_endpoint():
    from PIL import Image
    from transformers import AutoModelForImageTextToText, AutoProcessor

    processor = AutoProcessor.from_pretrained(assets / "vlm", local_files_only=True)
    processor.image_processor.size = {"longest_edge": 512}
    processor.image_processor.do_image_splitting = False
    model = AutoModelForImageTextToText.from_pretrained(
        assets / "vlm", dtype=torch.float32, local_files_only=True,
    ).eval()

    @app.post("/v1/chat/completions")
    def vision():
        body = request.get_json()
        images, parts = [], []
        for item in body["messages"][-1]["content"]:
            if item["type"] == "image_url":
                data = base64.b64decode(item["image_url"]["url"].split(",", 1)[1])
                images.append(Image.open(BytesIO(data)).convert("RGB"))
                parts.append(dict(type="image"))
            else:
                parts.append(dict(type="text", text=item["text"]))
        prompt = processor.apply_chat_template(
            [dict(role="user", content=parts)], add_generation_prompt=True, tokenize=False,
        )
        inputs = processor(text=prompt, images=images, return_tensors="pt")
        with torch.inference_mode():
            output = model.generate(**inputs, max_new_tokens=15, do_sample=False)
        text = processor.batch_decode(
            output[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True,
        )[0]
        return reply(body, text)


def reply(body, text):
    return jsonify(
        id="local-response", model=body["model"], created=int(time.time()), object="chat.completion",
        choices=[dict(index=0, message=dict(role="assistant", content=text), finish_reason="stop")],
    )


if __name__ == "__main__":
    mode, ready = sys.argv[1:]
    {"text": text_endpoint, "vision": vision_endpoint}[mode]()
    server = make_server("127.0.0.1", 0, app)
    Path(ready).write_text(f"http://127.0.0.1:{server.server_port}", encoding="utf-8")
    server.serve_forever()
