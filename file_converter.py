import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import threading
from converter_logic import convert_file

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Premium Offline File Converter")
        self.geometry("650x550")
        self.configure(padx=20, pady=20)

        self.filepaths = []
        self.output_dir = ""
        
        self.conversion_map = {
            ".png": ["jpg", "bmp", "webp"],
            ".jpg": ["png", "bmp", "webp"],
            ".jpeg": ["png", "bmp", "webp"],
            ".bmp": ["jpg", "png", "webp"],
            ".webp": ["jpg", "png", "bmp"],
            ".csv": ["xlsx"],
            ".xlsx": ["csv"],
            ".xls": ["csv"],
            ".json": ["csv", "xlsx"],
            ".docx": ["pdf"],
            ".txt": ["pdf"],
            ".pdf": ["docx"]
        }

        # Header
        self.header = ctk.CTkLabel(self, text="File Converter", font=("Helvetica", 28, "bold"))
        self.header.pack(pady=(10, 20))

        # Selection Frame
        self.selection_frame = ctk.CTkFrame(self)
        self.selection_frame.pack(fill="x", pady=10)

        self.select_btn = ctk.CTkButton(self.selection_frame, text="Select File(s)", command=self.select_files, height=40)
        self.select_btn.pack(side="left", padx=10, pady=10)

        self.file_label = ctk.CTkLabel(self.selection_frame, text="No file selected", font=("Arial", 12), wraplength=400)
        self.file_label.pack(side="left", padx=10)

        # Output Directory Frame
        self.out_dir_frame = ctk.CTkFrame(self)
        self.out_dir_frame.pack(fill="x", pady=10)
        
        self.out_dir_btn = ctk.CTkButton(self.out_dir_frame, text="Output Folder", command=self.select_output_dir, height=40)
        self.out_dir_btn.pack(side="left", padx=10, pady=10)
        
        self.out_dir_label = ctk.CTkLabel(self.out_dir_frame, text="Default: Same as input", font=("Arial", 12), wraplength=400)
        self.out_dir_label.pack(side="left", padx=10)

        # Format Selection
        self.format_label = ctk.CTkLabel(self, text="Select Output Format:", font=("Arial", 14))
        self.format_label.pack(pady=(15, 5))

        self.format_menu = ctk.CTkOptionMenu(self, values=["Select a file first"])
        self.format_menu.pack(pady=5, width=200)

        # Progress bar
        self.progress = ctk.CTkProgressBar(self, width=400)
        self.progress.pack(pady=20)
        self.progress.set(0)

        # Convert Button
        self.convert_btn = ctk.CTkButton(self, text="Convert Now", command=self.start_conversion_thread, 
                                          height=50, font=("Helvetica", 16, "bold"),
                                          fg_color="#2ecc71", hover_color="#27ae60")
        self.convert_btn.pack(pady=(10, 10))

        # Status
        self.status_label = ctk.CTkLabel(self, text="", font=("Arial", 12))
        self.status_label.pack(pady=10)

    def select_files(self):
        files = filedialog.askopenfilenames()
        if files:
            # Check if all files have the same extension
            exts = {os.path.splitext(f)[1].lower() for f in files}
            if len(exts) > 1:
                messagebox.showerror("Error", "For batch conversion, please select files of the same type.")
                return
            
            self.filepaths = list(files)
            ext = list(exts)[0]
            
            if len(self.filepaths) == 1:
                self.file_label.configure(text=os.path.basename(self.filepaths[0]))
            else:
                self.file_label.configure(text=f"{len(self.filepaths)} files selected ({ext})")
            
            if ext in self.conversion_map:
                formats = self.conversion_map[ext]
                self.format_menu.configure(values=formats)
                self.format_menu.set(formats[0])
                self.status_label.configure(text=f"Ready to convert {len(self.filepaths)} file(s).", text_color="white")
            else:
                self.format_menu.configure(values=["Unsupported"])
                self.format_menu.set("Unsupported")
                self.status_label.configure(text=f"Unsupported file type: {ext}", text_color="#e74c3c")

    def select_output_dir(self):
        directory = filedialog.askdirectory()
        if directory:
            self.output_dir = directory
            self.out_dir_label.configure(text=self.output_dir)

    def start_conversion_thread(self):
        if not self.filepaths:
            self.status_label.configure(text="Error: Please select file(s)", text_color="#e74c3c")
            return

        output_format = self.format_menu.get()
        if output_format in ["Select a file first", "Unsupported"]:
            self.status_label.configure(text="Error: Invalid output format", text_color="#e74c3c")
            return

        self.convert_btn.configure(state="disabled")
        self.status_label.configure(text="Converting...", text_color="#f1c40f")
        self.progress.set(0)
        
        # Run conversion in a separate thread so UI doesn't freeze
        thread = threading.Thread(target=self.convert_process, args=(output_format,))
        thread.start()

    def convert_process(self, output_format):
        total_files = len(self.filepaths)
        success_count = 0
        errors = []

        for i, filepath in enumerate(self.filepaths):
            filename = os.path.basename(filepath)
            name, _ = os.path.splitext(filename)
            
            # Determine output path
            out_dir = self.output_dir if self.output_dir else os.path.dirname(filepath)
            out_file_name = f"{name}.{output_format}"
            out_filepath = os.path.join(out_dir, out_file_name)
            
            # Handle collision
            counter = 1
            base_name = name
            while os.path.exists(out_filepath):
                out_file_name = f"{base_name}_{counter}.{output_format}"
                out_filepath = os.path.join(out_dir, out_file_name)
                counter += 1

            result = convert_file(filepath, out_filepath)
            
            if "Error" in result:
                errors.append(f"{filename}: {result}")
            else:
                success_count += 1
                
            # Update progress
            progress_val = (i + 1) / total_files
            self.after(0, self.progress.set, progress_val)

        self.after(0, self.conversion_finished, success_count, total_files, errors)

    def conversion_finished(self, success_count, total_files, errors):
        self.convert_btn.configure(state="normal")
        if success_count == total_files:
            self.status_label.configure(text=f"Success! Converted {success_count} file(s).", text_color="#2ecc71")
        elif success_count > 0:
            self.status_label.configure(text=f"Partial success: {success_count}/{total_files} converted. Check errors.", text_color="#f39c12")
            messagebox.showwarning("Partial Success", "\n".join(errors))
        else:
            self.status_label.configure(text="Conversion failed.", text_color="#e74c3c")
            messagebox.showerror("Error", "\n".join(errors))

if __name__ == "__main__":
    app = App()
    app.mainloop()