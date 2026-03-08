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

    img = Image.open(input_file)

    name = os.path.splitext(input_file)[0]
    output_file = f"{name}.{output_format}"

    img.convert("RGB").save(output_file)

    return output_file


def csv_to_excel(file):

    df = pd.read_csv(file)

    output = os.path.splitext(file)[0] + ".xlsx"

    df.to_excel(output, index=False)

    return output


def docx_to_pdf(file):

    doc = Document(file)

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    for para in doc.paragraphs:
        pdf.multi_cell(0, 10, para.text)

    output = file.replace(".docx", ".pdf")

    pdf.output(output)

    return output


def txt_to_pdf(file):

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    with open(file, "r") as f:
        for line in f:
            pdf.cell(0, 10, line, ln=True)

    output = file.replace(".txt", ".pdf")

    pdf.output(output)

    return output


def convert_file(file, output_format):

    ext = os.path.splitext(file)[1].lower()

    if ext in [".png", ".jpg", ".jpeg", ".bmp"]:
        return convert_image(file, output_format)

    if ext == ".csv" and output_format == "xlsx":
        return csv_to_excel(file)

    if ext == ".docx" and output_format == "pdf":
        return docx_to_pdf(file)

    if ext == ".txt" and output_format == "pdf":
        return txt_to_pdf(file)

    return "Unsupported conversion"


class App(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Offline File Converter")
        self.geometry("500x350")

        self.filepath = None

        self.label = ctk.CTkLabel(self, text="Offline File Converter", font=("Arial", 20))
        self.label.pack(pady=20)

        self.select_btn = ctk.CTkButton(self, text="Select File", command=self.select_file)
        self.select_btn.pack(pady=10)

        self.file_label = ctk.CTkLabel(self, text="No file selected")
        self.file_label.pack(pady=5)

        self.format_entry = ctk.CTkEntry(self, placeholder_text="Output format (jpg, png, pdf, xlsx)")
        self.format_entry.pack(pady=10)

        self.convert_btn = ctk.CTkButton(self, text="Convert", command=self.convert)
        self.convert_btn.pack(pady=20)

        self.result_label = ctk.CTkLabel(self, text="")
        self.result_label.pack(pady=10)

    def select_file(self):

        self.filepath = filedialog.askopenfilename()

        if self.filepath:
            self.file_label.configure(text=os.path.basename(self.filepath))

    def convert(self):

        if not self.filepath:
            self.result_label.configure(text="Please select a file")
            return

        output_format = self.format_entry.get()

        result = convert_file(self.filepath, output_format)

        self.result_label.configure(text=f"Result: {result}")


app = App()
app.mainloop()