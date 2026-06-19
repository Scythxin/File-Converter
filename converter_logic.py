import os
import pandas as pd
from PIL import Image
from docx import Document
from fpdf import FPDF
import json

try:
    from pdf2docx import Converter
except ImportError:
    pass # Handle gracefully if not installed yet

def convert_image(input_file, output_file):
    try:
        img = Image.open(input_file)
        
        output_format = os.path.splitext(output_file)[1][1:].lower()
        
        # Preserve transparency for PNG/WebP if possible
        if output_format in ["jpg", "jpeg"]:
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
        
        img.save(output_file)
        return output_file
    except Exception as e:
        return f"Error: {str(e)}"

def csv_to_excel(input_file, output_file):
    try:
        df = pd.read_csv(input_file)
        df.to_excel(output_file, index=False)
        return output_file
    except Exception as e:
        return f"Error: {str(e)}"

def excel_to_csv(input_file, output_file):
    try:
        df = pd.read_excel(input_file)
        df.to_csv(output_file, index=False)
        return output_file
    except Exception as e:
        return f"Error: {str(e)}"

def json_to_csv(input_file, output_file):
    try:
        df = pd.read_json(input_file)
        df.to_csv(output_file, index=False)
        return output_file
    except ValueError:
        # If read_json fails, it might be nested, try normalization
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            df = pd.json_normalize(data)
            df.to_csv(output_file, index=False)
            return output_file
        except Exception as e:
            return f"Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

def json_to_excel(input_file, output_file):
    try:
        df = pd.read_json(input_file)
        df.to_excel(output_file, index=False)
        return output_file
    except ValueError:
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            df = pd.json_normalize(data)
            df.to_excel(output_file, index=False)
            return output_file
        except Exception as e:
            return f"Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

def docx_to_pdf(input_file, output_file):
    try:
        doc = Document(input_file)
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)

        for para in doc.paragraphs:
            # Use multi_cell to handle long lines and prevent overflow
            pdf.multi_cell(0, 10, txt=para.text.encode('latin-1', 'replace').decode('latin-1'))

        pdf.output(output_file)
        return output_file
    except Exception as e:
        return f"Error: {str(e)}"

def txt_to_pdf(input_file, output_file):
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)

        with open(input_file, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                pdf.multi_cell(0, 10, txt=line.encode('latin-1', 'replace').decode('latin-1'))

        pdf.output(output_file)
        return output_file
    except Exception as e:
        return f"Error: {str(e)}"

def pdf_to_docx_conv(input_file, output_file):
    try:
        cv = Converter(input_file)
        cv.convert(output_file, start=0, end=None)
        cv.close()
        return output_file
    except Exception as e:
        return f"Error: {str(e)}"

def convert_file(input_file, output_file):
    if not output_file:
        return "Error: No output file specified"
        
    ext_in = os.path.splitext(input_file)[1].lower()
    ext_out = os.path.splitext(output_file)[1].lower()

    # Image Conversions
    if ext_in in [".png", ".jpg", ".jpeg", ".bmp", ".webp"] and ext_out in [".png", ".jpg", ".jpeg", ".bmp", ".webp"]:
        return convert_image(input_file, output_file)

    # Data Conversions
    if ext_in == ".csv" and ext_out in [".xlsx", ".xls"]:
        return csv_to_excel(input_file, output_file)
        
    if ext_in in [".xlsx", ".xls"] and ext_out == ".csv":
        return excel_to_csv(input_file, output_file)
        
    if ext_in == ".json" and ext_out == ".csv":
        return json_to_csv(input_file, output_file)

    if ext_in == ".json" and ext_out in [".xlsx", ".xls"]:
        return json_to_excel(input_file, output_file)

    # Document Conversions
    if ext_in == ".docx" and ext_out == ".pdf":
        return docx_to_pdf(input_file, output_file)

    if ext_in == ".txt" and ext_out == ".pdf":
        return txt_to_pdf(input_file, output_file)
        
    if ext_in == ".pdf" and ext_out == ".docx":
        return pdf_to_docx_conv(input_file, output_file)

    return f"Error: Unsupported conversion from {ext_in} to {ext_out}"
