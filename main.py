import tkinter as tk
from tkinter import filedialog, messagebox
import datetime
import os
from PIL import Image, ImageTk
from daten import ICON_PATH, SAVE_DIR, load_prices
from werkzeuge import open_drawing_window, open_calculator_window, open_share_popup, recognize_speech
from einkauf import build_shopping_screen

class NotizblockApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mein Notizblock")
        self.geometry("680x620")
        self.configure(bg="#f4f6f8")
        self.icon_large = None
        self.icon_small = None
        if os.path.exists(ICON_PATH):
            try:
                pil_icon = Image.open(ICON_PATH)
                self.iconphoto(True, ImageTk.PhotoImage(pil_icon.resize((64, 64), Image.LANCZOS)))
                self.icon_large = ImageTk.PhotoImage(pil_icon.resize((170, 170), Image.LANCZOS))
                self.icon_small = ImageTk.PhotoImage(pil_icon.resize((32, 32), Image.LANCZOS))
            except Exception as e:
                print("Icon Fehler:", e)
        self.prices = load_prices()
        self.current_save_path = SAVE_DIR
        self.attached_drawing = None
        self.drawing_preview_img = None
        self.show_start_screen()

    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def start_clock(self, label_widget):
        def update():
            if label_widget.winfo_exists():
                now = datetime.datetime.now().strftime("%d.%m.%Y  |  %H:%M:%S Uhr")
                label_widget.config(text=now)
                self.after(1000, update)
        update()

    def show_start_screen(self):
        self.clear_window()
        self.geometry("540x560")
        top_frame = tk.Frame(self, bg="#2c3e50", pady=14, padx=20)
        top_frame.pack(fill="x")
        tk.Label(top_frame, text="Mein Notizblock", font=("Sans", 20, "bold"), fg="white", bg="#2c3e50").pack()
        icon_frame = tk.Frame(self, bg="#f4f6f8", pady=20)
        icon_frame.pack(fill="x")
        if self.icon_large:
            tk.Label(icon_frame, image=self.icon_large, bg="#f4f6f8").pack()
        center_frame = tk.Frame(self, bg="#f4f6f8")
        center_frame.pack(expand=True, fill="both", padx=50, pady=(0, 30))
        tk.Button(center_frame, text="Notizen", font=("Sans", 16, "bold"), bg="#3498db", fg="white", relief="flat", height=2, cursor="hand2", command=self.show_notes_screen).pack(fill="x", pady=10)
        tk.Button(center_frame, text="Einkaufszettel", font=("Sans", 16, "bold"), bg="#27ae60", fg="white", relief="flat", height=2, cursor="hand2", command=self.show_shopping_screen).pack(fill="x", pady=10)

    def show_notes_screen(self):
        self.clear_window()
        self.geometry("760x680")
        self.attached_drawing = None
        self.drawing_preview_img = None

        top_bar = tk.Frame(self, bg="#3498db", pady=8, padx=12)
        top_bar.pack(fill="x")
        tk.Button(top_bar, text="Zurück", bg="#2980b9", fg="white", relief="flat", command=self.show_start_screen).pack(side="left", padx=(0, 10))
        if self.icon_small:
            tk.Label(top_bar, image=self.icon_small, bg="#3498db").pack(side="left", padx=5)
        tk.Label(top_bar, text="Notizen", font=("Sans", 14, "bold"), fg="white", bg="#3498db").pack(side="left", padx=5)
        lbl_time = tk.Label(top_bar, font=("Sans", 10), fg="white", bg="#3498db")
        lbl_time.pack(side="right")
        self.start_clock(lbl_time)

        title_bar = tk.Frame(self, bg="#f4f6f8", pady=10, padx=15)
        title_bar.pack(fill="x")
        tk.Label(title_bar, text="Überschrift:", font=("Sans", 11, "bold"), bg="#f4f6f8").pack(side="left")
        self.note_title_entry = tk.Entry(title_bar, font=("Sans", 12), width=20)
        self.note_title_entry.pack(side="left", padx=8, fill="x", expand=True)

        work_frame = tk.Frame(self, bg="#f4f6f8", padx=15)
        work_frame.pack(fill="both", expand=True)
        self.preview_box = tk.Frame(work_frame, bg="#f4f6f8")
        self.preview_box.pack(fill="x")
        self.lbl_drawing_preview = tk.Label(self.preview_box, bg="#f4f6f8")
        self.lbl_drawing_status = tk.Label(self.preview_box, text="", fg="#27ae60", bg="#f4f6f8", font=("Sans", 9, "bold"))
        self.note_text = tk.Text(work_frame, font=("Sans", 12), wrap="word", undo=True, bd=1, relief="solid")
        self.note_text.pack(fill="both", expand=True)

        def on_drawing_attached(png_path):
            self.attached_drawing = png_path
            try:
                prev = Image.open(png_path)
                prev.thumbnail((180, 120), Image.LANCZOS)
                self.drawing_preview_img = ImageTk.PhotoImage(prev)
                self.lbl_drawing_preview.config(image=self.drawing_preview_img, bd=1, relief="solid")
                self.lbl_drawing_preview.pack(side="left", pady=(0, 6))
            except Exception:
                pass
            self.lbl_drawing_status.config(text=f"  Zeichnung eingefügt: {os.path.basename(png_path)}")
            self.lbl_drawing_status.pack(side="left", padx=8)

        def insert_voice_note():
            spoken = recognize_speech()
            if spoken:
                self.note_text.insert(tk.INSERT, spoken + " ")

        tk.Button(title_bar, text="Zeichnen", font=("Sans", 9, "bold"), bg="#9b59b6", fg="white", relief="flat", padx=8, pady=4, command=lambda: open_drawing_window(self, self.current_save_path, on_drawing_attached)).pack(side="right", padx=3)
        tk.Button(title_bar, text="Spracheingabe", font=("Sans", 9, "bold"), bg="#e67e22", fg="white", relief="flat", padx=8, pady=4, command=insert_voice_note).pack(side="right", padx=3)
        tk.Button(title_bar, text="Manuell", font=("Sans", 9, "bold"), bg="#7f8c8d", fg="white", relief="flat", padx=8, pady=4, command=lambda: self.note_text.focus_set()).pack(side="right", padx=3)

        tools_bar = tk.Frame(self, bg="#f4f6f8", pady=10, padx=15)
        tools_bar.pack(fill="x")
        tk.Button(tools_bar, text="Taschenrechner", font=("Sans", 10, "bold"), bg="#34495e", fg="white", relief="flat", padx=12, pady=6, command=lambda: open_calculator_window(self, self.note_text)).pack(side="left", expand=True, fill="x", padx=4)
        tk.Button(tools_bar, text="Teilen", font=("Sans", 10, "bold"), bg="#16a085", fg="white", relief="flat", padx=12, pady=6, command=lambda: open_share_popup(self, self.note_title_entry.get().strip() or "Notiz", self.note_text.get("1.0", tk.END).strip())).pack(side="left", expand=True, fill="x", padx=4)

        save_bar = tk.Frame(self, bg="#e1e6eb", pady=10, padx=15)
        save_bar.pack(fill="x", side="bottom")
        tk.Button(save_bar, text="Speichern", font=("Sans", 11, "bold"), bg="#27ae60", fg="white", relief="flat", padx=15, pady=5, command=self.save_note).pack(side="left")
        self.lbl_note_path = tk.Label(save_bar, text=f"Pfad: {self.current_save_path}", font=("Sans", 9), bg="#e1e6eb", fg="#333", anchor="w")
        self.lbl_note_path.pack(side="left", padx=10, fill="x", expand=True)
        tk.Button(save_bar, text="Ordner ändern", font=("Sans", 9), command=lambda: self.change_save_folder(self.lbl_note_path)).pack(side="right")

    def save_note(self):
        title = self.note_title_entry.get().strip() or f"Notiz_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}"
        safe_title = "".join(c for c in title if c.isalnum() or c in (" ", "_", "-")).strip()
        filepath = os.path.join(self.current_save_path, f"{safe_title}.txt")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"Überschrift: {title}\nDatum: {datetime.datetime.now().strftime('%d.%m.%Y %H:%M')}\n")
            if self.attached_drawing:
                f.write(f"Zeichnung: {self.attached_drawing}\n")
            f.write("-" * 40 + "\n" + self.note_text.get("1.0", tk.END))
        self.lbl_note_path.config(text=f"Gespeichert: {filepath}")
        messagebox.showinfo("Gespeichert", f"Notiz erfolgreich gespeichert unter:\n{filepath}")

    def change_save_folder(self, label_widget):
        folder = filedialog.askdirectory(initialdir=self.current_save_path)
        if folder:
            self.current_save_path = folder
            label_widget.config(text=f"Pfad: {self.current_save_path}")

    def show_shopping_screen(self):
        build_shopping_screen(self)

if __name__ == "__main__":
    app = NotizblockApp()
    app.mainloop()
