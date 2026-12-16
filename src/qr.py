"""QR code for the demo: the in-app "scan me" card, and a printable PNG/SVG for the poster.

Print for the poster (from the project root):
    .venv/bin/python src/qr.py https://votematch-eu.streamlit.app
→ poster/qr_demo.png (high resolution) and poster/qr_demo.svg (vector, best for printing)
"""
import io
import sys

import segno


def qr_svg(url, dark="#0A0F1E", light="#FFFFFF", scale=6):
    """SVG text of the QR code (error correction 'Q' so it still scans when printed small or dirty)."""
    buf = io.BytesIO()
    segno.make(url, error="q").save(buf, kind="svg", scale=scale, border=2, dark=dark, light=light, xmldecl=False,
                                     omitsize=True)  # viewBox only, so CSS can scale it without cropping
    return buf.getvalue().decode()


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "https://votematch-eu.streamlit.app"
    qr = segno.make(url, error="q")
    qr.save("poster/qr_demo.png", scale=30, border=2, dark="#0A0F1E")
    qr.save("poster/qr_demo.svg", scale=10, border=2, dark="#0A0F1E")
    print(f"QR for {url} → poster/qr_demo.png, poster/qr_demo.svg")
