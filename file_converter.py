import customtkinter as ctk
from tkinter import filedialog
import os
import pandas as pd
from PIL import Image
from docx import Document
from fpdf import FPDF

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


def convert_image(input_file, output_format):
    try:
        img = Image.open(input_file)
        name = os.path.splitext(input_file)[0]
        output_file = f"{name}.{output_format.lower()}"
        
        # Preserve transparency for PNG/WebP if possible
        if output_format.lower() in ["jpg", "jpeg"]:
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
        
        img.save(output_file)
        return output_file
    except Exception as e:
        return f"Error: {str(e)}"


def csv_to_excel(file):
    try:
        df = pd.read_csv(file)
        output = os.path.splitext(file)[0] + ".xlsx"
        df.to_excel(output, index=False)
        return output
    except Exception as e:
        return f"Error: {str(e)}"


def excel_to_csv(file):
    try:
        df = pd.read_excel(file)
        output = os.path.splitext(file)[0] + ".csv"
        df.to_csv(output, index=False)
        return output
    except Exception as e:
        return f"Error: {str(e)}"


def docx_to_pdf(file):
    try:
        doc = Document(file)
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)

        for para in doc.paragraphs:
            # Use multi_cell to handle long lines and prevent overflow
            pdf.multi_cell(0, 10, txt=para.text.encode('latin-1', 'replace').decode('latin-1'))

        output = file.rsplit(".", 1)[0] + ".pdf"
        pdf.output(output)
        return output
    except Exception as e:
        return f"Error: {str(e)}"


def txt_to_pdf(file):
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)

        with open(file, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                pdf.multi_cell(0, 10, txt=line.encode('latin-1', 'replace').decode('latin-1'))

        output = file.rsplit(".", 1)[0] + ".pdf"
        pdf.output(output)
        return output
    except Exception as e:
        return f"Error: {str(e)}"


def convert_file(file, output_format):
    if not output_format:
        return "Error: No output format specified"
        
    ext = os.path.splitext(file)[1].lower()
    output_format = output_format.lower()

    if ext in [".png", ".jpg", ".jpeg", ".bmp", ".webp"]:
        return convert_image(file, output_format)

    if ext == ".csv" and output_format == "xlsx":
        return csv_to_excel(file)
        
    if ext in [".xlsx", ".xls"] and output_format == "csv":
        return excel_to_csv(file)

    if ext == ".docx" and output_format == "pdf":
        return docx_to_pdf(file)

    if ext == ".txt" and output_format == "pdf":
        return txt_to_pdf(file)

    return f"Unsupported conversion: {ext} to {output_format}"


class App(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Premium Offline File Converter")
        self.geometry("600x450")
        self.configure(padx=20, pady=20)

        self.filepath = None
        self.conversion_map = {
            ".png": ["jpg", "bmp", "webp"],
            ".jpg": ["png", "bmp", "webp"],
            ".jpeg": ["png", "bmp", "webp"],
            ".bmp": ["jpg", "png", "webp"],
            ".webp": ["jpg", "png", "bmp"],
            ".csv": ["xlsx"],
            ".xlsx": ["csv"],
            ".xls": ["csv"],
            ".docx": ["pdf"],
            ".txt": ["pdf"]
        }

        # Header
        self.header = ctk.CTkLabel(self, text="File Converter", font=("Helvetica", 28, "bold"))
        self.header.pack(pady=(10, 20))

        # Selection Frame
        self.selection_frame = ctk.CTkFrame(self)
        self.selection_frame.pack(fill="x", pady=10)

        self.select_btn = ctk.CTkButton(self.selection_frame, text="Select File", command=self.select_file, height=40)
        self.select_btn.pack(side="left", padx=10, pady=10)

        self.file_label = ctk.CTkLabel(self.selection_frame, text="No file selected", font=("Arial", 12))
        self.file_label.pack(side="left", padx=10)

        # Format Selection
        self.format_label = ctk.CTkLabel(self, text="Select Output Format:", font=("Arial", 14))
        self.format_label.pack(pady=(20, 5))

        self.format_menu = ctk.CTkOptionMenu(self, values=["Select a file first"])
        self.format_menu.pack(pady=10, width=200)

        # Convert Button
        self.convert_btn = ctk.CTkButton(self, text="Convert Now", command=self.convert, 
                                          height=50, font=("Helvetica", 16, "bold"),
                                          fg_color="#2ecc71", hover_color="#27ae60")
        self.convert_btn.pack(pady=(30, 10))

        # Status
        self.status_label = ctk.CTkLabel(self, text="", font=("Arial", 12))
        self.status_label.pack(pady=10)

    def select_file(self):
        self.filepath = filedialog.askopenfilename()
        if self.filepath:
            filename = os.path.basename(self.filepath)
            self.file_label.configure(text=filename)
            
            ext = os.path.splitext(self.filepath)[1].lower()
            if ext in self.conversion_map:
                formats = self.conversion_map[ext]
                self.format_menu.configure(values=formats)
                self.format_menu.set(formats[0])
                self.status_label.configure(text=f"Detected {ext} file.", text_color="white")
            else:
                self.format_menu.configure(values=["Unsupported"])
                self.format_menu.set("Unsupported")
                self.status_label.configure(text="Unsupported file type", text_color="#e74c3c")

    def convert(self):
        if not self.filepath:
            self.status_label.configure(text="Error: Please select a file", text_color="#e74c3c")
            return

        output_format = self.format_menu.get()
        if output_format in ["Select a file first", "Unsupported"]:
            self.status_label.configure(text="Error: Invalid output format", text_color="#e74c3c")
            return

        self.status_label.configure(text="Converting...", text_color="#f1c40f")
        self.update_idletasks()

        result = convert_file(self.filepath, output_format)

        if "Error" in result:
            self.status_label.configure(text=result, text_color="#e74c3c")
        else:
            self.status_label.configure(text=f"Success! Saved to {os.path.basename(result)}", text_color="#2ecc71")


if __name__ == "__main__":
    app = App()
    app.mainloop()