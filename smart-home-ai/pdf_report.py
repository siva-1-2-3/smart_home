# pdf_report.py
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
import matplotlib.pyplot as plt
import io
from PIL import Image

def create_chart_image(ts, predicted_energy):
    # simple one-value chart for the PDF
    plt.figure(figsize=(4,2.5))
    plt.bar([0], [predicted_energy])
    plt.xticks([0], [ts])
    plt.ylabel("Predicted W")
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format='PNG')
    plt.close()
    buf.seek(0)
    return buf

def create_pdf_report(data, output_path="smart_home_report.pdf"):
    """
    data: dict with keys: ts, room, occupancy, temperature, light, time_period, actions, predicted_energy
    """
    c = canvas.Canvas(output_path, pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 16)
    c.drawString(2*cm, height - 2*cm, "Smart Home — Run Report")

    c.setFont("Helvetica", 11)
    y = height - 3*cm
    lines = [
        f"Timestamp (UTC): {data.get('ts')}",
        f"Room: {data.get('room')}",
        f"Occupancy: {data.get('occupancy')}",
        f"Temperature: {data.get('temperature')}",
        f"Light: {data.get('light')}",
        f"Time Period: {data.get('time_period')}",
        f"Predicted Energy (W): {data.get('predicted_energy')}",
        "",
        "Actions:"
    ]
    for line in lines:
        c.drawString(2*cm, y, line)
        y -= 12
    # actions (string)
    actions = str(data.get("actions"))
    for chunk in [actions[i:i+100] for i in range(0, len(actions), 100)]:
        c.drawString(2*cm, y, chunk)
        y -= 12

    # small chart
    imgbuf = create_chart_image(data.get('ts',''), float(data.get('predicted_energy',0)))
    img = Image.open(imgbuf)
    # place chart
    img_w, img_h = img.size
    # scale to reasonable size (max width 12cm)
    max_w = 12*cm
    ratio = max_w / img_w
    img.save("tmp_report_chart.png")
    c.drawImage("tmp_report_chart.png", 2*cm, y - 8*cm, width=max_w, preserveAspectRatio=True, mask='auto')

    c.showPage()
    c.save()
    return output_path
