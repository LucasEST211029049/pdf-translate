# main.py
import tkinter as tk
from core.gui import PDFTranslatorApp

if __name__ == "__main__":
    root = tk.Tk()
    app = PDFTranslatorApp(root)
    root.mainloop()