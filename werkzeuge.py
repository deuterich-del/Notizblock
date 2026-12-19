import tkinter as tk
from tkinter import messagebox
import datetime
import os
import webbrowser
import urllib.parse
from PIL import Image, ImageDraw

def open_drawing_window(parent, save_dir, on_attach_callback):
    draw_win = tk.Toplevel(parent)
    draw_win.title("Skizze zeichnen")
    draw_win.geometry("520x480")

    width, height = 500, 400
    canvas = tk.Canvas(draw_win, bg="white", width=width, height=height, cursor="pencil")
    canvas.pack(fill="both", expand=True, padx=10, pady=10)

    # PIL-Bild im Hintergrund für echte PNG-Speicherung
    pil_img = Image.new("RGB", (width, height), "white")
    pil_draw = ImageDraw.Draw(pil_img)

    state = {"last_x": None, "last_y": None}

    def start_draw(event):
        state["last_x"], state["last_y"] = event.x, event.y

    def draw(event):
        lx, ly = state["last_x"], state["last_y"]
        if lx is not None and ly is not None:
            canvas.create_line(lx, ly, event.x, event.y, width=3, fill="black", capstyle=tk.ROUND)
            pil_draw.line([lx, ly, event.x, event.y], fill="black", width=3)
            state["last_x"], state["last_y"] = event.x, event.y

    def reset_draw(event):
        state["last_x"], state["last_y"] = None, None

    def clear_canvas():
        canvas.delete("all")
        pil_draw.rectangle([0, 0, width, height], fill="white")

    canvas.bind("<Button-1>", start_draw)
    canvas.bind("<B1-Motion>", draw)
    canvas.bind("<ButtonRelease-1>", reset_draw)

    btn_frame = tk.Frame(draw_win, pady=8)
    btn_frame.pack(fill="x", padx=10)

    def attach_drawing():
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        png_path = os.path.join(save_dir, f"skizze_{ts}.png")
        pil_img.save(png_path)
        on_attach_callback(png_path)
        draw_win.destroy()

    tk.Button(btn_frame, text="Löschen", command=clear_canvas).pack(side="left")
    tk.Button(
        btn_frame, text="Zur Notiz hinzufügen", bg="#27ae60", fg="white",
        font=("Sans", 10, "bold"), command=attach_drawing
    ).pack(side="right")


def open_calculator_window(parent, target_text_widget):
    calc_win = tk.Toplevel(parent)
    calc_win.title("Taschenrechner")
    calc_win.geometry("280x360")
    calc_win.resizable(False, False)

    expr_var = tk.StringVar()
    entry = tk.Entry(calc_win, textvariable=expr_var, font=("Sans", 18), justify="right", bd=5)
    entry.pack(fill="x", padx=10, pady=10)

    def on_btn(char):
        if char == "=":
            try:
                allowed = set("0123456789+-*/.() ")
                expr = expr_var.get().replace(",", ".")
                if all(c in allowed for c in expr):
                    expr_var.set(str(eval(expr)))
                else:
                    expr_var.set("Fehler")
            except Exception:
                expr_var.set("Fehler")
        elif char == "C":
            expr_var.set("")
        elif char == "Einfügen":
            target_text_widget.insert(tk.INSERT, f" {expr_var.get()} ")
            calc_win.destroy()
        else:
            expr_var.set(expr_var.get() + char)

    buttons = [
        ["7", "8", "9", "/"],
        ["4", "5", "6", "*"],
        ["1", "2", "3", "-"],
        ["C", "0", "=", "+"]
    ]

    grid_frame = tk.Frame(calc_win)
    grid_frame.pack(expand=True, fill="both", padx=10)

    for r, row in enumerate(buttons):
        for c, val in enumerate(row):
            tk.Button(
                grid_frame, text=val, font=("Sans", 14, "bold"),
                command=lambda v=val: on_btn(v)
            ).grid(row=r, column=c, sticky="nsew", padx=2, pady=2)

    for i in range(4):
        grid_frame.grid_rowconfigure(i, weight=1)
        grid_frame.grid_columnconfigure(i, weight=1)

    tk.Button(
        calc_win, text="Ergebnis in Notiz einfügen", bg="#3498db", fg="white",
        font=("Sans", 10, "bold"), command=lambda: on_btn("Einfügen")
    ).pack(fill="x", padx=10, pady=8)


def open_share_popup(parent, title, content):
    popup = tk.Toplevel(parent)
    popup.title("Notiz teilen")
    popup.geometry("320x220")

    def copy_clip():
        parent.clipboard_clear()
        parent.clipboard_append(f"{title}\n\n{content}")
        messagebox.showinfo("Kopiert", "Notiz wurde in die Zwischenablage kopiert!")
        popup.destroy()

    def send_mail():
        subj = urllib.parse.quote(title)
        body = urllib.parse.quote(content)
        webbrowser.open(f"mailto:?subject={subj}&body={body}")
        popup.destroy()

    tk.Label(popup, text="Wie möchtest du teilen?", font=("Sans", 12, "bold"), pady=12).pack()
    tk.Button(popup, text="In Zwischenablage kopieren", width=28, pady=5, command=copy_clip).pack(pady=5)
    tk.Button(popup, text="Per E-Mail-Programm senden", width=28, pady=5, command=send_mail).pack(pady=5)
    tk.Button(popup, text="Abbrechen", width=28, command=popup.destroy).pack(pady=10)


def recognize_speech():
    try:
        import speech_recognition as sr
        r = sr.Recognizer()
        with sr.Microphone() as source:
            messagebox.showinfo("Spracheingabe", "Klicke OK und sprich jetzt (ca. 5 Sek.)...")
            audio = r.listen(source, timeout=5)
            return r.recognize_google(audio, language="de-DE")
    except ImportError:
        messagebox.showwarning(
            "Sprachpaket fehlt",
            "Für Spracheingabe bitte im Terminal installieren:\npip install SpeechRecognition pyaudio"
        )
        return None
    except Exception as e:
        messagebox.showerror("Sprachfehler", f"Sprache nicht erkannt:\n{e}")
        return None
