import tkinter as tk
from tkinter import ttk, messagebox
import io
import os
import sys
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader, PdfWriter

# ==========================================
#   1. FINAL COORDINATES
# ==========================================
COORD_ONGRID = {
    # --- HEADER INFO ---
    'quote_no': (108, 340),      
    'date': (93, 319),           
    'valid': (105, 296),         
    
    'client_name': (375, 648),   
    'client_contact': (375, 637),
    'sys_type_header': (375, 625),
    'sys_cap_big': (400, 577),   

    # --- TABLE ROWS ---
    # Row 1: Panels
    'panel_names': (246, 550),   # Brand Name (Moved up slightly)
    'panel_calc': (246, 538),    # NEW: The Calculation Line (18 * 580 = 10440)
    'panel_qty_col': (476, 545), # Qty Column

    # Row 2: Structure
    'struct_desc': (246, 497),   
    'struct_qty': (476, 495),    

    # Row 3: Inverter
    'inv_desc': (280, 479),      
    'inv_qty': (476, 475),       

    # Row 8 Status
    'row8_status': (548, 345),   

    # --- FINANCIALS ---
    'grand_total_bottom': (546, 303), 
    'grand_total_mid': (410, 290),    
    'usd_price': (370, 279),          
    'usd_rate': (490.5, 286.5),      

    # --- TERMS & CONDITIONS ---
    'delivery_weeks': (325, 111),    
    'completion_weeks': (444, 111),  

    # --- PAYMENT TERMS (%) ---
    'pay_advance': (256, 83),        
    'pay_material': (256, 74),       
    'pay_completion': (256, 66)      
}

# ==========================================
#   2. PDF GENERATION LOGIC
# ==========================================
class OnGridQuoteAgent:
    def __init__(self, template_path="template_on_grid.pdf"):
        self.template_path = template_path
        self.coords = COORD_ONGRID
        
    def create_overlay(self, data):
        packet = io.BytesIO()
        can = canvas.Canvas(packet, pagesize=A4)
        
        # --- HEADER DATA ---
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

        # --- TABLE DATA ---
        can.setFont("Helvetica", 8)
        
        # 1. Panels (Brands)
        can.drawString(*self.coords['panel_names'], data['panel_brands'])
        
        # 1. Panels (Calculation Line) - NEW
        # Format: "580W x 18 Panels = 10440 Watts"
        try:
            total_watts = int(data['panel_watt']) * int(data['panel_qty'])
            calc_text = f"{data['panel_watt']}W x {data['panel_qty']} Panels = {total_watts} Watts"
        except ValueError:
            calc_text = "" # Safety if user types text instead of numbers
            
        can.drawString(*self.coords['panel_calc'], calc_text)
        
        # Qty Column
        can.drawRightString(*self.coords['panel_qty_col'], data['panel_qty']) 
        
        # 2. Structure
        can.drawString(*self.coords['struct_desc'], data['struct_type'])
        can.drawRightString(*self.coords['struct_qty'], data['panel_qty']) 
        
        # 3. Inverter
        can.drawString(*self.coords['inv_desc'], data['inverter_kw'])
        can.drawRightString(*self.coords['inv_qty'], data['inverter_qty'])

        # 8. Row 8 Status
        can.setFont("Helvetica-Bold", 8)
        can.drawRightString(*self.coords['row8_status'], data['row8_val'])

        # --- PRICES ---
        try:
            total_price = int(data['total_price'].replace(",", ""))
            usd_rate = float(data['usd_rate'])
        except:
            total_price = 0
            usd_rate = 1.0

        can.setFont("Helvetica-Bold", 9)
        can.drawRightString(*self.coords['grand_total_bottom'], f"{total_price:,}")
        can.drawRightString(*self.coords['grand_total_mid'], f"{total_price:,}")

        can.setFont("Helvetica-Bold", 8)
        usd_val = round(total_price / usd_rate, 2)
        can.drawString(*self.coords['usd_price'], f"$ {usd_val:,.2f}")
        
        can.setFont("Helvetica", 7.5)
        can.drawString(*self.coords['usd_rate'], str(usd_rate))

        # --- TERMS & CONDITIONS ---
        can.setFont("Helvetica", 6)
        can.drawString(*self.coords['delivery_weeks'], data['time_delivery'])
        can.drawString(*self.coords['completion_weeks'], data['time_completion'])
        
        can.drawString(*self.coords['pay_advance'], f"{data['pay_adv']}")
        can.drawString(*self.coords['pay_material'], f"{data['pay_mat']}")
        can.drawString(*self.coords['pay_completion'], f"{data['pay_comp']}")

        can.save()
        packet.seek(0)
        return PdfReader(packet)

    def generate(self, user_data):
        if getattr(sys, 'frozen', False):
            base_path = os.path.dirname(sys.executable)
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))
            
        full_template_path = os.path.join(base_path, self.template_path)

        if not os.path.exists(full_template_path):
            messagebox.showerror("Error", f"Template Missing!\nPlease put '{self.template_path}' in the same folder.")
            return

        try:
            template_pdf = PdfReader(open(full_template_path, "rb"))
            overlay_pdf = self.create_overlay(user_data)
            output = PdfWriter()
            page = template_pdf.pages[0]
            page.merge_page(overlay_pdf.pages[0])
            output.add_page(page)
            
            out_name = f"Quote_{user_data['client_name'].replace(' ', '_')}_OnGrid.pdf"
            output_filename = os.path.join(base_path, out_name)
            
            with open(output_filename, "wb") as f:
                output.write(f)
            
            messagebox.showinfo("Success", f"On-Grid Quote Generated!\nSaved: {out_name}")
            
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred:\n{e}")

# ==========================================
#   3. GUI APPLICATION
# ==========================================
class OnGridApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sleek Solar: ON-GRID Manager")
        self.root.geometry("550x850")
        self.root.configure(bg="#F4F6F9")
        
        self.entries = {}
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Card.TFrame", background="white", relief="flat")
        
        self.setup_ui()

    def setup_ui(self):
        # Header Bar
        header = tk.Frame(self.root, bg="#006400", height=70)
        header.pack(fill=tk.X)
        tk.Label(header, text="ON-GRID QUOTATION", font=("Segoe UI", 18, "bold"), bg="#006400", fg="white").pack(pady=20)

        # Scrollable Area
        canvas = tk.Canvas(self.root, bg="#F4F6F9", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg="#F4F6F9")

        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw", width=530)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")

        # --- FORM SECTIONS ---
        
        # 1. Project Info
        self.create_card(scroll_frame, "Project Details", [
            ("Quote No:", "quote_no", "240101001"),
            ("Date:", "quote_date", ""),
            ("Valid Till:", "valid_till", "")
        ])

        # 2. Client Info
        self.create_card(scroll_frame, "Client Info", [
            ("Client Name:", "client_name", ""),
            ("Phone Number:", "client_contact", "")
        ])

        # 3. System Specs
        self.create_card(scroll_frame, "System Specifications", [
            ("Header (e.g. 10KW ON-GRID):", "system_cap", "10KW ON-GRID"),
            ("System Type (Small Text):", "system_type", "On-Grid / Roof Structure")
        ])

        # 4. Hardware
        hw_card = self.create_base_card(scroll_frame, "Hardware Setup")
        
        self.add_entry(hw_card, "Panel Brands:", "panel_brands", "Jinko/Longi/Canadian (Tier 1)", 1)
        self.add_entry(hw_card, "Panel Wattage:", "panel_watt", "580", 2)  # NEW INPUT
        self.add_entry(hw_card, "Panel Quantity:", "panel_qty", "18", 3)
        
        # Structure Dropdown
        tk.Label(hw_card, text="Structure Type:", bg="white").grid(row=4, column=0, sticky="w", pady=5)
        self.struct_var = tk.StringVar(value="Steel Frame Structure – 14/16 Gauge made of GI Sheet")
        struct_options = [
            "H-Beam Structure",
            "Steel Frame Structure – 14/16 Gauge made of GI Sheet"
        ]
        struct_combo = ttk.Combobox(hw_card, textvariable=self.struct_var, width=35, state="readonly", values=struct_options)
        struct_combo.grid(row=4, column=1, sticky="e", padx=10)
        
        # Inverter Input
        self.add_entry(hw_card, "Inverter Size (e.g. 10):", "inverter_kw", "10", 5)
        self.add_entry(hw_card, "Inverter Qty:", "inverter_qty", "01", 6)

        # Row 8 Toggle
        tk.Label(hw_card, text="AC Wire/Civil Work:", bg="white").grid(row=7, column=0, sticky="w", pady=5)
        self.row8_var = tk.StringVar(value="Client's End")
        row8_combo = ttk.Combobox(hw_card, textvariable=self.row8_var, width=28, state="readonly",
                                  values=["Client's End", "Complete Job"])
        row8_combo.grid(row=7, column=1, sticky="e", padx=10)

        # 5. Financials
        self.create_card(scroll_frame, "Financials", [
            ("Total Price (PKR):", "total_price", ""),
            ("USD Rate:", "usd_rate", "282.35")
        ])

        # 6. Terms & Payment
        pay_card = self.create_base_card(scroll_frame, "Terms & Payment")
        
        self.add_entry(pay_card, "Delivery Time (Weeks):", "time_delivery", "1", 1)
        self.add_entry(pay_card, "Completion Time (Weeks):", "time_completion", "1", 2)
        
        tk.Label(pay_card, text="PAYMENT BREAKDOWN (%)", bg="white", font=("Segoe UI", 9, "bold")).grid(row=3, column=0, columnspan=2, pady=(10,5))
        self.add_entry(pay_card, "% Advance:", "pay_adv", "100", 4)
        self.add_entry(pay_card, "% on Material:", "pay_mat", "0", 5)
        self.add_entry(pay_card, "% on Completion:", "pay_comp", "0", 6)

        btn = tk.Button(scroll_frame, text="GENERATE PDF", bg="#FF6D00", fg="white", font=("Segoe UI", 12, "bold"),
                        padx=30, pady=10, relief="flat", command=self.generate)
        btn.pack(pady=30)

    def create_base_card(self, parent, title):
        card = tk.Frame(parent, bg="white", padx=15, pady=15)
        card.pack(fill=tk.X, pady=5, padx=5)
        tk.Label(card, text=title.upper(), font=("Segoe UI", 11, "bold"), bg="white", fg="#006400").grid(row=0, sticky="w", pady=(0,10))
        return card

    def create_card(self, parent, title, fields):
        card = self.create_base_card(parent, title)
        r = 1
        for label, key, default in fields:
            self.add_entry(card, label, key, default, r)
            r += 1

    def add_entry(self, parent, label, key, default, row):
        tk.Label(parent, text=label, bg="white").grid(row=row, column=0, sticky="w", pady=5)
        entry = ttk.Entry(parent, width=30)
        entry.grid(row=row, column=1, sticky="e", padx=10)
        if default: entry.insert(0, default)
        self.entries[key] = entry

    def generate(self):
        data = {}
        for key, entry in self.entries.items():
            data[key] = entry.get()
        
        data['struct_type'] = self.struct_var.get()
        data['row8_val'] = self.row8_var.get()

        if not data['client_name'] or not data['total_price']:
            messagebox.showwarning("Error", "Missing Name or Price!")
            return

        agent = OnGridQuoteAgent()
        agent.generate(data)

if __name__ == "__main__":
    root = tk.Tk()
    app = OnGridApp(root)
    root.mainloop()