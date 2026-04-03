"""
extractor.py
Extracts text and images from Inspection + Thermal PDFs using PyMuPDF.
"""
import fitz  # PyMuPDF
import base64
import io
from PIL import Image as PILImage


def extract_from_pdf(pdf_bytes: bytes, doc_type: str) -> dict:
    """
    Extract text and images from a PDF.
    Returns:
        {
            "doc_type": str,
            "pages": [ { "page_num": int, "text": str, "images": [ {"index":int, "b64":str, "caption":str} ] } ],
            "full_text": str,
            "all_images": [ {"page":int, "index":int, "b64":str} ]
        }
    """
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    result = {
        "doc_type": doc_type,
        "pages": [],
        "full_text": "",
        "all_images": []
    }

    image_counter = 0
    full_text_parts = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text("text").strip()
        full_text_parts.append(f"[Page {page_num+1}]\n{text}")

        page_images = []
        image_list = page.get_images(full=True)

        for img_idx, img_ref in enumerate(image_list):
            try:
                xref = img_ref[0]
                base_image = doc.extract_image(xref)
                img_bytes = base_image["image"]
                img_ext = base_image["ext"]

                # Convert to JPEG for consistency + size
                pil_img = PILImage.open(io.BytesIO(img_bytes)).convert("RGB")

                # Skip tiny images (icons, bullets)
                if pil_img.width < 80 or pil_img.height < 80:
                    continue

                buf = io.BytesIO()
                pil_img.save(buf, "JPEG", quality=85)
                b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

                entry = {
                    "index": image_counter,
                    "page": page_num + 1,
                    "b64": b64,
                    "width": pil_img.width,
                    "height": pil_img.height,
                }
                page_images.append(entry)
                result["all_images"].append(entry)
                image_counter += 1

            except Exception:
                continue

        result["pages"].append({
            "page_num": page_num + 1,
            "text": text,
            "images": page_images
        })

    result["full_text"] = "\n\n".join(full_text_parts)
    doc.close()
    return result


def prepare_claude_content(inspection: dict, thermal: dict) -> list:
    """
    Build the content array for Claude API call.
    Interleaves text + images from both documents.
    """
    content = []

    content.append({
        "type": "text",
        "text": (
            "You are an expert building inspector and report writer. "
            "I am providing you with two documents:\n"
            "1. A VISUAL INSPECTION REPORT\n"
            "2. A THERMAL IMAGING REPORT\n\n"
            "Both documents are about the same property. "
            "Below you will find the full text and all images from both documents.\n\n"
            "=== VISUAL INSPECTION REPORT TEXT ===\n"
            + inspection["full_text"]
        )
    })

    # Inspection images
    if inspection["all_images"]:
        content.append({"type": "text", "text": "\n=== VISUAL INSPECTION IMAGES ==="})
        for img in inspection["all_images"]:
            content.append({"type": "text", "text": f"[Inspection Image {img['index']+1} — Page {img['page']}]"})
            content.append({
                "type": "image",
                "source": {"type": "base64", "media_type": "image/jpeg", "data": img["b64"]}
            })

    # Thermal text
    content.append({
        "type": "text",
        "text": "\n=== THERMAL IMAGING REPORT TEXT ===\n" + thermal["full_text"]
    })

    # Thermal images
    if thermal["all_images"]:
        content.append({"type": "text", "text": "\n=== THERMAL IMAGES ==="})
        for img in thermal["all_images"]:
            content.append({"type": "text", "text": f"[Thermal Image {img['index']+1} — Page {img['page']}]"})
            content.append({
                "type": "image",
                "source": {"type": "base64", "media_type": "image/jpeg", "data": img["b64"]}
            })

    return content
