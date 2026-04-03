import os
from reportlab.lib.pagesizes import mm
from reportlab.pdfgen import canvas
from reportlab.graphics.barcode import code128
from reportlab.lib.units import cm
import qrcode
from PIL import Image

# F4 Paper Size: 210mm x 330mm
F4 = (210 * mm, 330 * mm)

# Ticket Dimensions
TICKET_WIDTH = 1.0 * cm
TICKET_LENGTH = 25.0 * cm

# Layout constants
TICKETS_PER_SHEET = 15
MARGIN_X = (F4[0] - TICKET_LENGTH) / 2
MARGIN_Y = (F4[1] - (TICKETS_PER_SHEET * TICKET_WIDTH)) / 2

def generate_qr(data, filename):
    qr = qrcode.QRCode(version=1, box_size=10, border=1)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(filename)

def create_tickets_pdf(output_path, event_name, tickets_data):
    c = canvas.Canvas(output_path, pagesize=F4)
    
    for i, ticket in enumerate(tickets_data):
        if i > 0 and i % TICKETS_PER_SHEET == 0:
            c.showPage()
        
        y_offset = MARGIN_Y + (i % TICKETS_PER_SHEET) * TICKET_WIDTH
        x_offset = MARGIN_X
        
        c.setLineWidth(0.1)
        c.rect(x_offset, y_offset, TICKET_LENGTH, TICKET_WIDTH)
        
        c.setDash(1, 1)
        c.line(x_offset + 0.5*cm, y_offset, x_offset + 0.5*cm, y_offset + TICKET_WIDTH)
        c.line(x_offset + TICKET_LENGTH - 0.5*cm, y_offset, x_offset + TICKET_LENGTH - 0.5*cm, y_offset + TICKET_WIDTH)
        c.setDash()
        
        serial = ticket['serial']
        category = ticket['category']
        
        qr_file = f"qr_{serial}.png"
        generate_qr(ticket['qr_data'], qr_file)
        
        c.drawImage(qr_file, x_offset + 0.6*cm, y_offset + 0.1*cm, width=0.8*cm, height=0.8*cm)
        
        barcode = code128.Code128(serial, barHeight=0.5*cm, barWidth=0.5)
        barcode.drawOn(c, x_offset + 2 * cm, y_offset + 0.25 * cm)
        
        c.setFont("Helvetica-Bold", 6)
        c.drawString(x_offset + 8 * cm, y_offset + 0.35 * cm, f"{event_name} | {category}")
        c.setFont("Helvetica", 5)
        c.drawString(x_offset + 15 * cm, y_offset + 0.35 * cm, f"S/N: {serial}")
        
        if os.path.exists(qr_file):
            os.remove(qr_file)
            
    c.save()
    print(f"PDF generated: {output_path}")

if __name__ == "__main__":
    event = "Grand Music Festival 2026"
    tickets = [
        {"serial": f"TCK-2026-{1000+i}", "category": "VIP Gold", "qr_data": f"VALIDATE-{1000+i}"}
        for i in range(15)
    ]
    
    create_tickets_pdf("wristband_tickets.pdf", event, tickets)
