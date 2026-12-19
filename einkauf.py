import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import os
from daten import save_prices, estimate_price
from werkzeuge import recognize_speech


def build_shopping_screen(app):
    app.clear_window()
    app.geometry("740x660")
    app.shopping_items = []

    # 1. Obere Zeile: Zurück, Icon, Einkaufszettel, Datum & Uhr
    top_bar = tk.Frame(app, bg="#27ae60", pady=8, padx=12)
    top_bar.pack(fill="x")

    tk.Button(
        top_bar, text="Zurück", bg="#219a52", fg="white", relief="flat",
        command=app.show_start_screen
    ).pack(side="left", padx=(0, 10))

    if app.icon_small:
        tk.Label(top_bar, image=app.icon_small, bg="#27ae60").pack(side="left", padx=5)

    tk.Label(
        top_bar, text="Einkaufszettel", font=("Sans", 14, "bold"), fg="white", bg="#27ae60"
    ).pack(side="left", padx=5)

    lbl_time = tk.Label(top_bar, font=("Sans", 10), fg="white", bg="#27ae60")
    lbl_time.pack(side="right")
    app.start_clock(lbl_time)

    # 2. Linie: Eingabefeld + Button Manuell + Button Spracheingabe
    input_bar = tk.Frame(app, bg="#f4f6f8", pady=10, padx=15)
    input_bar.pack(fill="x")

    item_entry = tk.Entry(input_bar, font=("Sans", 12))
    item_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

    # 3. Arbeitsfeld: Durchnummerierte Liste mit ca. Preis & Lösch-Zeichen
    list_container = tk.Frame(app, bg="white", bd=1, relief="solid")
    list_container.pack(fill="both", expand=True, padx=15, pady=5)

    canvas = tk.Canvas(list_container, bg="white", highlightthickness=0)
    scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
    items_frame = tk.Frame(canvas, bg="white")

    items_frame.bind(
        "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    canvas.create_window((0, 0), window=items_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # 4. Unten: Gesamtpreis ca.
    total_bar = tk.Frame(app, bg="#eafaf1", pady=10, padx=15)
    total_bar.pack(fill="x", padx=15, pady=(5, 0))

    lbl_total_price = tk.Label(
        total_bar, text="Gesamtpreis ca.: 0,00 €", font=("Sans", 14, "bold"),
        fg="#1e8449", bg="#eafaf1"
    )
    lbl_total_price.pack(side="right")

    def render_list():
        for widget in items_frame.winfo_children():
            widget.destroy()

        total = 0.0
        for idx, item in enumerate(app.shopping_items):
            row = tk.Frame(items_frame, bg="white", pady=6, padx=10)
            row.pack(fill="x", expand=True)

            tk.Label(
                row, text=f"{idx + 1}.  {item['name']}", font=("Sans", 12),
                bg="white", anchor="w", width=35
            ).pack(side="left")

            price_str = f"ca. {item['price']:.2f} €".replace(".", ",")
            tk.Label(
                row, text=price_str, font=("Sans", 11, "bold"),
                fg="#555", bg="white", width=12, anchor="e"
            ).pack(side="left", padx=10)

            tk.Button(
                row, text="X", font=("Sans", 10, "bold"), bg="#ffebee", fg="#c0392b",
                relief="flat", cursor="hand2",
                command=lambda i=idx: delete_item(i)
            ).pack(side="right")

            total += item["price"]

        lbl_total_price.config(text=f"Gesamtpreis ca.: {total:.2f} €".replace(".", ","))

    def add_item(text=None):
        raw = text if text else item_entry.get().strip()
        if not raw:
            return
        price = estimate_price(raw, app.prices)
        app.shopping_items.append({"name": raw, "price": price})
        if not text:
            item_entry.delete(0, tk.END)
        render_list()

    def delete_item(index):
        if 0 <= index < len(app.shopping_items):
            app.shopping_items.pop(index)
            render_list()

    def voice_add():
        spoken = recognize_speech()
        if spoken:
            add_item(spoken)

    item_entry.bind("<Return>", lambda e: add_item())

    tk.Button(
        input_bar, text="Manuell", font=("Sans", 10, "bold"), bg="#27ae60", fg="white",
        relief="flat", padx=10, pady=4, command=add_item
    ).pack(side="left", padx=3)

    tk.Button(
        input_bar, text="Spracheingabe", font=("Sans", 10, "bold"), bg="#e67e22", fg="white",
        relief="flat", padx=10, pady=4, command=voice_add
    ).pack(side="left", padx=3)

    # 5. Darunter: Speichern, Pfad anzeigen, Button Updaten, Button Preisupdate
    bottom_bar = tk.Frame(app, bg="#e1e6eb", pady=10, padx=15)
    bottom_bar.pack(fill="x", side="bottom")

    btn_row = tk.Frame(bottom_bar, bg="#e1e6eb")
    btn_row.pack(fill="x")

    lbl_shop_path = tk.Label(
        bottom_bar, text=f"Pfad: {app.current_save_path}", font=("Sans", 9),
        bg="#e1e6eb", fg="#333", anchor="w"
    )

    def save_list():
        ts = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M")
        filepath = os.path.join(app.current_save_path, f"Einkaufszettel_{ts}.txt")
        total = sum(i["price"] for i in app.shopping_items)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"EINKAUFSZETTEL ({datetime.datetime.now().strftime('%d.%m.%Y %H:%M')})\n")
            f.write("=" * 45 + "\n")
            for idx, item in enumerate(app.shopping_items, 1):
                f.write(f"{idx}. {item['name']}  (ca. {item['price']:.2f} €)\n")
            f.write("-" * 45 + "\n")
            f.write(f"GESAMTPREIS CA.: {total:.2f} €\n")
        lbl_shop_path.config(text=f"Gespeichert: {filepath}")
        messagebox.showinfo("Gespeichert", f"Einkaufszettel gespeichert unter:\n{filepath}")

    def update_prices_dialog():
        if not app.shopping_items:
            messagebox.showinfo("Preisupdate", "Die Einkaufsliste ist noch leer!")
            return

        win = tk.Toplevel(app)
        win.title("Preise aktualisieren")
        win.geometry("420x400")

        tk.Label(
            win, text="Ca.-Preise anpassen (werden dauerhaft gemerkt):",
            font=("Sans", 10, "bold"), pady=10
        ).pack()

        entries = []
        for item in app.shopping_items:
            f = tk.Frame(win, pady=4, padx=15)
            f.pack(fill="x")
            tk.Label(f, text=item["name"], width=22, anchor="w").pack(side="left")
            e = tk.Entry(f, width=10)
            e.insert(0, f"{item['price']:.2f}".replace(".", ","))
            e.pack(side="right")
            entries.append((item, e))

        def apply():
            for item, entry in entries:
                try:
                    new_p = float(entry.get().replace(",", ".").replace("€", "").strip())
                    item["price"] = new_p
                    app.prices[item["name"].lower().strip()] = new_p
                except ValueError:
                    pass
            save_prices(app.prices)
            render_list()
            win.destroy()

        tk.Button(
            win, text="Preise übernehmen & merken", bg="#27ae60", fg="white",
            font=("Sans", 10, "bold"), pady=6, command=apply
        ).pack(pady=15)

    tk.Button(
        btn_row, text="Speichern", font=("Sans", 10, "bold"), bg="#27ae60", fg="white",
        relief="flat", padx=12, pady=5, command=save_list
    ).pack(side="left", padx=(0, 6))

    tk.Button(
        btn_row, text="Updaten", font=("Sans", 10, "bold"), bg="#3498db", fg="white",
        relief="flat", padx=12, pady=5, command=render_list
    ).pack(side="left", padx=6)

    tk.Button(
        btn_row, text="Preisupdate", font=("Sans", 10, "bold"), bg="#f39c12", fg="white",
        relief="flat", padx=12, pady=5, command=update_prices_dialog
    ).pack(side="left", padx=6)

    lbl_shop_path.pack(fill="x", pady=(6, 0))
