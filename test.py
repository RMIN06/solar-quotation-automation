import io
import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader, PdfWriter

# ==========================================
#   CALIBRATION AREA - CHANGE NUMBERS HERE
# ==========================================
# Format: 'Field_Name': (X, Y)
# X = Left/Right position
# Y = Up/Down position (0 is bottom, 840 is top)

COORD_ONGRID = {
    # --- HEADER INFO ---
    'quote_no': (108, 340),      # Top Right: Quote No
    'date': (93, 319),           # Top Right: Date
    'valid': (105, 296),         # Top Right: Valid Till
    
    'client_name': (375, 648),   # Top Left: Client Name
    'client_contact': (375, 637),# Top Left: Phone
    'sys_type_header': (375, 625),# Top Left: System Type
    'sys_cap_big': (400, 577),   # Big Bold Header (e.g. 10KW)

    # --- TABLE ROWS ---
    # Row 1: Panels
    'panel_names': (246, 545),   # Description
    'panel_qty_col': (476, 545), # Qty Column (Right Aligned)

    # Row 2: Structure
    'struct_desc': (246, 497),   # Description
    'struct_qty': (476, 495),    # Qty Column

    # Row 3: Inverter
    'inv_desc': (280, 479),      # Description (Just the size, e.g. "10")
    'inv_qty': (476, 475),       # Qty Column

    # Row 8: Client's End / Complete Job
    'row8_status': (548, 345),   

    # --- FINANCIALS ---
    'grand_total_bottom': (546, 303), # Bottom Right Price
    'grand_total_mid': (410, 290),    # Middle Price
    'usd_price': (370, 279),          # USD Price
    'usd_rate': (490.5, 286.5),      # Exchange Rate

    # --- TERMS & CONDITIONS ---
    'delivery_weeks': (325, 111),    # "1 Week"
    'completion_weeks': (444, 111),  # "2 Weeks"

    # --- PAYMENT TERMS (%) ---
    'pay_advance': (256, 83),        # % Advance
    'pay_material': (256, 74),       # % on Material
    'pay_completion': (256, 66)      # % on Completion
}

# ==========================================
#   LOGIC (DO NOT TOUCH BELOW)
# ==========================================

class OnGridCalibration:
    def __init__(self, template_path="template_on_grid.pdf"):
        self.template_path = template_path
        self.coords = COORD_ONGRID
        
    def create_overlay(self, data):
        packet = io.BytesIO()
        can = canvas.Canvas(packet, pagesize=A4)
        
        # --- DRAW DIAGNOSTIC GRID ---
        can.setStrokeColorRGB(1, 0, 0) # Red
        can.setFillColorRGB(1, 0, 0)
        can.setFont("Helvetica", 6)
        # Vertical Lines
        for x in range(0, 600, 50):
            can.line(x, 0, x, 850)
            can.drawString(x+2, 830, str(x))
        # Horizontal Lines
        for y in range(0, 850, 20): # More frequent lines for Y
            can.line(0, y, 600, y)
            can.drawString(5, y+2, str(y))

        # --- DRAW DATA ---
        can.setFillColorRGB(0, 0, 0) # Back to Black
        
        # Header
        can.setFont("Helvetica", 10)
        can.drawString(*self.coords['quote_no'], data['quote_no'])   
        can.drawString(*self.coords['date'], data['quote_date'])   
        can.drawString(*self.coords['valid'], data['valid_till'])   

        can.setFont("Helvetica-Bold", 8)
        can.drawString(*self.coords['client_name'], data['client_name'])       
        can.setFont("Helvetica", 8)
        can.drawString(*self.coords['client_contact'], data['client_contact'])    
        can.drawString(*self.coords['sys_type_header'], data['system_type'])       

        can.setFont("Helvetica-Bold", 14)
        can.drawString(*self.coords['sys_cap_big'], data['system_cap']) 

        # Table
        can.setFont("Helvetica", 8)
        can.drawString(*self.coords['panel_names'], data['panel_brands'])
        can.drawRightString(*self.coords['panel_qty_col'], data['panel_qty']) 
        
        can.drawString(*self.coords['struct_desc'], data['struct_type'])
        can.drawRightString(*self.coords['struct_qty'], data['panel_qty']) 
        
        can.drawString(*self.coords['inv_desc'], data['inverter_kw'])
        can.drawRightString(*self.coords['inv_qty'], data['inverter_qty'])

        # Row 8
        can.setFont("Helvetica-Bold", 8)
        can.drawRightString(*self.coords['row8_status'], data['row8_val'])

        # Prices
        can.setFont("Helvetica-Bold", 9)
        can.drawRightString(*self.coords['grand_total_bottom'], data['total_price'])
        can.drawRightString(*self.coords['grand_total_mid'], data['total_price'])

        can.setFont("Helvetica-Bold", 8)
        can.drawString(*self.coords['usd_price'], "$ 5,312.00") # Dummy Calc
        
        can.setFont("Helvetica", 7.5)
        can.drawString(*self.coords['usd_rate'], data['usd_rate'])

        # Terms
        can.setFont("Helvetica", 6)
        can.drawString(*self.coords['delivery_weeks'], data['time_delivery'])
        can.drawString(*self.coords['completion_weeks'], data['time_completion'])
        
        can.drawString(*self.coords['pay_advance'], f"{data['pay_adv']}")
        can.drawString(*self.coords['pay_material'], f"{data['pay_mat']}")
        can.drawString(*self.coords['pay_completion'], f"{data['pay_comp']}")

        can.save()
        packet.seek(0)
        return PdfReader(packet)

    def generate(self):
        # TEST DATA
        test_data = {
            'quote_no': "TEST-001",
            'quote_date': "01-01-2024",
            'valid_till': "05-01-2024",
            'client_name': "MR. TEST CLIENT",
            'client_contact': "0300-0000000",
            'system_type': "On-Grid / Roof Structure",
            'system_cap': "10KW ON-GRID",
            'panel_brands': "Jinko / Longi (TEST)",
            'panel_qty': "18",
            'struct_type': "H-Beam Structure (TEST)",
            'inverter_kw': "10",
            'inverter_qty': "01",
            'row8_val': "Client's End",
            'total_price': "1,500,000",
            'usd_rate': "282.00",
            'time_delivery': "1",
            'time_completion': "2",
            'pay_adv': "80",
            'pay_mat': "10",
            'pay_comp': "10"
        }

        if not os.path.exists(self.template_path):
            print(f"ERROR: {self.template_path} not found!")
            return

        template_pdf = PdfReader(open(self.template_path, "rb"))
        overlay_pdf = self.create_overlay(test_data)
        output = PdfWriter()
        page = template_pdf.pages[0]
        page.merge_page(overlay_pdf.pages[0])
        output.add_page(page)
        
        with open("Calibration_Test.pdf", "wb") as f:
            output.write(f)
        
        print("Success! Open 'Calibration_Test.pdf' to check alignment.")

if __name__ == "__main__":
    agent = OnGridCalibration()
    agent.generate()