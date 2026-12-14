"""
Hugging Face Spaces Entrypoint (Gradio SDK + FastAPI)
Serves the FastAPI backend (/api/scan, /health, /docs) alongside a Gradio test UI at /.
"""

import inspect
import io
import os

# Disable Gradio SSR before importing gradio so its Node server does not grab port 7860
os.environ["GRADIO_SSR_MODE"] = "false"

try:
    import spaces

    @spaces.GPU
    def _zerogpu_ready():
        return "ready"
except ImportError:
    spaces = None

import gradio as gr
import uvicorn

from main import app
from api.routes import _detect_input_type
from ml.text_classifier import classify_text
from services.url_analyzer import analyze_url
from services.email_parser import parse_email
from services.phone_analyzer import analyze_phone
from services.qr_decoder import decode_qr
from ocr.processor import extract_text_from_image


def _analyze_from_ui(text: str, image):
    """Run Sentinel AI analysis from the Gradio UI."""
    if image is not None:
        buf = io.BytesIO()
        image.save(buf, format="PNG")
        image_bytes = buf.getvalue()

        qr_result = decode_qr(image_bytes)
        if qr_result.get("data"):
            qr_data = qr_result["data"]
            res = analyze_url(qr_data) if qr_data.startswith(("http://", "https://", "www.")) else classify_text(qr_data)
            return {
                "source": "qr_code",
                "extracted": qr_data,
                "risk_score": res["risk_score"],
                "attack_type": res.get("attack_type"),
                "explanations": res.get("explanations", []),
            }

        ocr_res = extract_text_from_image(image_bytes)
        extracted = ocr_res.get("text", "")
        if not extracted:
            return {"source": "image_ocr", "error": ocr_res.get("error", "No text detected")}

        res = classify_text(extracted)
        return {
            "source": ocr_res.get("method", "ocr"),
            "ocr_confidence": ocr_res.get("confidence", 0),
            "extracted_text": extracted,
            "risk_score": res["risk_score"],
            "attack_type": res.get("attack_type"),
            "explanations": res.get("explanations", []),
        }

    if text and text.strip():
        cleaned = text.strip()
        detected = _detect_input_type(cleaned)
        if detected == "url":
            res = analyze_url(cleaned)
        elif detected == "email":
            res = parse_email(cleaned)
        elif detected == "phone":
            res = analyze_phone(cleaned)
        else:
            res = classify_text(cleaned)
        return {
            "detected_type": detected,
            "risk_score": res["risk_score"],
            "attack_type": res.get("attack_type"),
            "explanations": res.get("explanations", []),
        }

    return {"error": "Provide text or upload an image."}


with gr.Blocks(title="Sentinel AI API") as demo:
    gr.Markdown(
        "# 🛡️ Sentinel AI — Threat Detection API\n"
        "FastAPI endpoints are live at `/api/scan`, `/health`, and `/docs`."
    )
    with gr.Row():
        text_in = gr.Textbox(label="Text / URL / Email / Phone", lines=4, placeholder="Paste text, URL, email, or phone...")
        img_in = gr.Image(label="Screenshot / QR Image (optional)", type="pil")
    scan_btn = gr.Button("Analyze", variant="primary")
    output = gr.JSON(label="Analysis Result")
    scan_btn.click(fn=_analyze_from_ui, inputs=[text_in, img_in], outputs=output)

# Keep FastAPI's GET / returning 200 OK for HF readiness probes, and mount Gradio UI at /ui
mount_kwargs = {"path": "/ui"}
if "ssr_mode" in inspect.signature(gr.mount_gradio_app).parameters:
    mount_kwargs["ssr_mode"] = False
app = gr.mount_gradio_app(app, demo, **mount_kwargs)

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 7860)),
        proxy_headers=True,
        forwarded_allow_ips="*",
    )
