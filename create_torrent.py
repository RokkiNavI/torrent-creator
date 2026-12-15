import customtkinter as ctk
from tkinter import filedialog, messagebox
from pathlib import Path
import socket
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from PIL import Image, ImageEnhance
import pywinstyles
from torf import Torrent


FONT = "Segoe UI"
KEY = "#000001"
SHARE_PORT = 8765


def fnt(size=13, bold=False):
    return ctk.CTkFont(family=FONT, size=size, weight="bold" if bold else "normal")


def hide_corners(widget):
    try:
        widget.configure(bg_color=KEY)
    except Exception:
        pass

    def apply():
        for target in (widget, getattr(widget, "_canvas", None)):
            if target is None:
                continue
            try:
                pywinstyles.set_opacity(target, value=1, color=KEY)
            except Exception:
                pass

    widget.after(150, apply)


def lan_ip():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        sock.close()


THEMES = {
    "Liquid Glass": {"bg": "#101218", "card": "#1a1d27", "accent": "#5b8def", "accent_hover": "#4a7de0", "text": "#f4f7fb", "dim": "#aeb6c2", "success": "#4ade80", "error": "#f87171", "btn": "#2a3142", "btn_hover": "#364056"},
    "Midnight": {"bg": "#0c0c14", "card": "#161622", "accent": "#8b5cf6", "accent_hover": "#7c3aed", "text": "#f4f7fb", "dim": "#aeb6c2", "success": "#34d399", "error": "#f87171", "btn": "#262636", "btn_hover": "#34344a"},
    "Ocean": {"bg": "#0c1418", "card": "#152028", "accent": "#22d3ee", "accent_hover": "#06b6d4", "text": "#e0f2fe", "dim": "#9fb4c4", "success": "#2dd4bf", "error": "#fb7185", "btn": "#1c3040", "btn_hover": "#27485c"},
    "Ember": {"bg": "#140f0c", "card": "#241810", "accent": "#f97316", "accent_hover": "#ea580c", "text": "#fef3c7", "dim": "#d6b89c", "success": "#4ade80", "error": "#f87171", "btn": "#3a261c", "btn_hover": "#4e3426"},
    "Graphite": {"bg": "#111111", "card": "#1c1c1c", "accent": "#d4d4d4", "accent_hover": "#a3a3a3", "text": "#f5f5f5", "dim": "#b5b5b5", "success": "#4ade80", "error": "#f87171", "btn": "#2a2a2a", "btn_hover": "#3a3a3a"},
}


class SettingsWindow(ctk.CTkToplevel):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.title("Настройки")
        self.geometry("440x520")
        self.resizable(False, False)
        self.transient(app)
        self.grab_set()
        c = app.colors
        self.configure(fg_color=c["bg"])

        ctk.CTkLabel(self, text="Настройки", font=fnt(20, True), text_color=c["text"]).pack(pady=(18, 12))
        box = ctk.CTkFrame(self, fg_color=c["card"], corner_radius=20)
        box.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        ctk.CTkLabel(box, text="Тема", font=fnt(13, True), text_color=c["dim"]).pack(anchor="w", padx=18, pady=(16, 4))
        self.theme_menu = ctk.CTkOptionMenu(
            box, values=list(THEMES), command=app.change_theme,
            width=200, height=36, corner_radius=16, font=fnt(13),
            fg_color=c["btn"], button_color=c["accent"], button_hover_color=c["accent_hover"],
            dropdown_fg_color=c["card"], text_color=c["text"],
        )
        self.theme_menu.set(app.current_theme)
        self.theme_menu.pack(anchor="w", padx=18, pady=(0, 10))

        ctk.CTkLabel(box, text="Комментарий", font=fnt(13, True), text_color=c["dim"]).pack(anchor="w", padx=18)
        self.comment = ctk.CTkEntry(box, height=36, corner_radius=16, font=fnt(13), fg_color=c["bg"], border_width=0, text_color=c["text"])
        self.comment.pack(fill="x", padx=18, pady=(4, 10))
        if app.comment_value:
            self.comment.insert(0, app.comment_value)

        ctk.CTkLabel(box, text="Трекеры", font=fnt(13, True), text_color=c["dim"]).pack(anchor="w", padx=18)
        self.trackers = ctk.CTkTextbox(box, height=110, corner_radius=16, font=fnt(12), fg_color=c["bg"], border_width=0, text_color=c["text"])
        self.trackers.pack(fill="x", padx=18, pady=(4, 10))
        self.trackers.insert("1.0", app.trackers_value)

        self.private = ctk.BooleanVar(value=app.private_value)
        ctk.CTkCheckBox(box, text="Приватный торрент", variable=self.private, font=fnt(13), text_color=c["text"], fg_color=c["accent"], hover_color=c["accent_hover"]).pack(anchor="w", padx=18, pady=(0, 12))

        row = ctk.CTkFrame(box, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=(0, 16))
        ctk.CTkButton(row, text="Свой фон", width=130, height=36, corner_radius=16, font=fnt(13), fg_color=c["accent"], hover_color=c["accent_hover"], command=app.set_background).pack(side="left", padx=(0, 8))
        ctk.CTkButton(row, text="Убрать фон", width=130, height=36, corner_radius=16, font=fnt(13), fg_color=c["btn"], hover_color=c["btn_hover"], text_color=c["text"], command=app.clear_background).pack(side="left")

        ctk.CTkButton(self, text="Сохранить", height=42, corner_radius=18, font=fnt(14, True), fg_color=c["accent"], hover_color=c["accent_hover"], command=self._save).pack(fill="x", padx=20, pady=(0, 16))

    def _save(self):
        self.app.comment_value = self.comment.get().strip()
        self.app.trackers_value = self.trackers.get("1.0", "end").strip()
        self.app.private_value = self.private.get()
        self.destroy()


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Torrent Creator")
        self.geometry("640x560")
        self.minsize(560, 520)

        self.current_theme = "Liquid Glass"
        self.colors = THEMES[self.current_theme]
        self.mode = "Торрент"
        self.source_path = None
        self.comment_value = ""
        self.trackers_value = (
            "udp://tracker.opentrackr.org:1337/announce\n"
            "udp://open.stealth.si:80/announce\n"
            "udp://tracker.torrent.eu.org:451/announce"
        )
        self.private_value = False
        self.bg_image_path = None
        self.bg_photo = None
        self.bg_label = None
        self.httpd = None
        self.share_dir = None

        ctk.set_appearance_mode("dark")
        self.configure(fg_color=self.colors["bg"])
        try:
            pywinstyles.apply_style(self, "acrylic")
        except Exception:
            pass

        self._build()
        self._paint()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build(self):
        c = self.colors

        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=24, pady=(18, 8))
        self.title_label = ctk.CTkLabel(top, text="Torrent Creator", font=fnt(22, True), text_color=c["text"], fg_color="transparent", bg_color=KEY)
        self.title_label.pack(side="left")
        hide_corners(self.title_label)

        self.btn_settings = ctk.CTkButton(top, text="Настройки", width=120, height=36, corner_radius=18, font=fnt(13), bg_color=KEY, command=self.open_settings)
        self.btn_settings.pack(side="right")
        hide_corners(self.btn_settings)

        self.mode_switch = ctk.CTkSegmentedButton(
            self, values=["Торрент", "Общая папка"], command=self._set_mode,
            height=36, corner_radius=18, font=fnt(13),
        )
        self.mode_switch.set("Торрент")
        self.mode_switch.pack(fill="x", padx=24, pady=(0, 8))

        self.card = ctk.CTkFrame(self, corner_radius=24, fg_color=c["card"], bg_color=KEY)
        self.card.pack(fill="x", padx=24, pady=8)
        hide_corners(self.card)

        self.path_label = ctk.CTkLabel(self.card, text="Файл или папка не выбраны", font=fnt(14), wraplength=540, justify="left")
        self.path_label.pack(fill="x", padx=18, pady=(18, 12))

        row = ctk.CTkFrame(self.card, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=(0, 18))
        self.btn_file = ctk.CTkButton(row, text="Файл", width=110, height=40, corner_radius=20, font=fnt(13), bg_color=c["card"], command=self.select_file)
        self.btn_file.pack(side="left", padx=(0, 8))
        self.btn_folder = ctk.CTkButton(row, text="Папка", width=110, height=40, corner_radius=20, font=fnt(13), bg_color=c["card"], command=self.select_folder)
        self.btn_folder.pack(side="left", padx=(0, 8))
        self.btn_clear = ctk.CTkButton(row, text="Очистить", width=110, height=40, corner_radius=20, font=fnt(13), bg_color=c["card"], command=self.clear_source)
        self.btn_clear.pack(side="left")

        self.create_btn = ctk.CTkButton(self, text="Создать торрент", height=50, corner_radius=25, font=fnt(16, True), bg_color=KEY, command=self.start_action)
        self.create_btn.pack(fill="x", padx=24, pady=(14, 8))
        hide_corners(self.create_btn)

        self.progress = ctk.CTkProgressBar(self, height=8, corner_radius=4, bg_color=KEY)
        self.progress.pack(fill="x", padx=24, pady=(2, 4))
        self.progress.set(0)
        hide_corners(self.progress)

        self.status = ctk.CTkLabel(self, text="Готов", font=fnt(13), fg_color="transparent", bg_color=KEY)
        self.status.pack(pady=(2, 8))
        hide_corners(self.status)

        self.result = ctk.CTkTextbox(self, height=110, corner_radius=20, font=fnt(12), border_width=0, bg_color=KEY)
        self.result.pack(fill="both", expand=True, padx=24, pady=(0, 18))
        self.result.insert("1.0", "Здесь появится путь к .torrent и magnet")
        self.result.configure(state="disabled")
        hide_corners(self.result)

    def _set_result(self, text):
        self.result.configure(state="normal")
        self.result.delete("1.0", "end")
        self.result.insert("1.0", text)
        self.result.configure(state="disabled")

    def _set_mode(self, value):
        if value == self.mode:
            return
        if self.httpd:
            self.stop_share()
        self.mode = value
        if value == "Торрент":
            self.create_btn.configure(text="Создать торрент")
            self._set_result("Здесь появится путь к .torrent и magnet")
            self.status.configure(text="Готов", text_color=self.colors["dim"])
        else:
            self.create_btn.configure(text="Открыть папку в сети")
            self._set_result("Выбери папку. Остальные в той же Wi-Fi откроют ссылку в браузере.")
            self.status.configure(text="Папка не раздаётся", text_color=self.colors["dim"])
        self.progress.set(0)

    def _paint(self):
        c = self.colors
        if not self.bg_image_path:
            self.configure(fg_color=c["bg"])
        self.title_label.configure(text_color=c["text"])
        self.card.configure(fg_color=c["card"])
        self.path_label.configure(text_color=c["text"])
        self.mode_switch.configure(
            fg_color=c["card"], selected_color=c["accent"],
            selected_hover_color=c["accent_hover"], unselected_color=c["btn"],
            unselected_hover_color=c["btn_hover"], text_color=c["text"],
        )
        for btn in (self.btn_file, self.btn_folder, self.btn_clear):
            btn.configure(fg_color=c["btn"], hover_color=c["btn_hover"], text_color=c["text"], bg_color=c["card"])
        self.btn_settings.configure(fg_color=c["btn"], hover_color=c["btn_hover"], text_color=c["text"])
        self.create_btn.configure(fg_color=c["accent"], hover_color=c["accent_hover"], text_color="#ffffff")
        self.progress.configure(progress_color=c["accent"], fg_color=c["bg"])
        self.result.configure(fg_color=c["card"], text_color=c["text"])

    def change_theme(self, name):
        if name not in THEMES:
            return
        self.current_theme = name
        self.colors = THEMES[name]
        self._paint()

    def open_settings(self):
        SettingsWindow(self)

    def set_background(self):
        path = filedialog.askopenfilename(title="Фон", filetypes=[("Изображения", "*.png *.jpg *.jpeg *.webp *.bmp")])
        if not path:
            return
        self.bg_image_path = path
        self._update_bg()

    def clear_background(self):
        self.bg_image_path = None
        if self.bg_label:
            self.bg_label.destroy()
            self.bg_label = None
        self.bg_photo = None
        self.configure(fg_color=self.colors["bg"])

    def _update_bg(self):
        try:
            img = Image.open(self.bg_image_path).convert("RGB")
            w, h = max(self.winfo_width(), 640), max(self.winfo_height(), 560)
            ratio = img.width / img.height
            if w / h > ratio:
                nw, nh = w, int(w / ratio)
            else:
                nh, nw = h, int(h * ratio)
            img = img.resize((max(nw, 1), max(nh, 1)), Image.Resampling.LANCZOS)
            left, top = max((nw - w) // 2, 0), max((nh - h) // 2, 0)
            img = img.crop((left, top, left + w, top + h))
            img = ImageEnhance.Brightness(img).enhance(0.45)
            self.bg_photo = ctk.CTkImage(light_image=img, dark_image=img, size=(w, h))
            if self.bg_label is None:
                self.bg_label = ctk.CTkLabel(self, text="", image=self.bg_photo)
                self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
                self.bg_label.lower()
            else:
                self.bg_label.configure(image=self.bg_photo)
        except Exception as e:
            messagebox.showerror("Фон", str(e))
            self.bg_image_path = None

    def select_file(self):
        path = filedialog.askopenfilename(title="Файл")
        if path:
            self.source_path = Path(path)
            self.path_label.configure(text=str(self.source_path))

    def select_folder(self):
        path = filedialog.askdirectory(title="Папка")
        if path:
            self.source_path = Path(path)
            self.path_label.configure(text=str(self.source_path))

    def clear_source(self):
        if self.httpd:
            self.stop_share()
        self.source_path = None
        self.path_label.configure(text="Файл или папка не выбраны")
        self.progress.set(0)
        self.status.configure(text="Готов", text_color=self.colors["dim"])

    def start_action(self):
        if self.mode == "Общая папка":
            if self.httpd:
                self.stop_share()
            else:
                self.start_share()
        else:
            self.start_create()

    def start_share(self):
        if not self.source_path or not self.source_path.is_dir():
            messagebox.showwarning("Внимание", "Для общей папки выбери именно папку")
            return
        folder = self.source_path.resolve()

        def handler(*args, **kwargs):
            return SimpleHTTPRequestHandler(*args, directory=str(folder), **kwargs)

        try:
            httpd = ThreadingHTTPServer(("0.0.0.0", SHARE_PORT), handler)
        except OSError as e:
            messagebox.showerror("Порт занят", f"Не удалось открыть порт {SHARE_PORT}\n{e}")
            return

        self.httpd = httpd
        self.share_dir = folder
        threading.Thread(target=httpd.serve_forever, daemon=True).start()

        link = f"http://{lan_ip()}:{SHARE_PORT}"
        self.progress.set(1)
        self.status.configure(text="Папка открыта в сети", text_color=self.colors["success"])
        self.create_btn.configure(text="Остановить раздачу")
        self._set_result(f"{folder}\n\nОткрой на других компьютерах в этой же сети:\n{link}\n\nНа этом компьютере: http://127.0.0.1:{SHARE_PORT}")

    def stop_share(self):
        httpd = self.httpd
        self.httpd = None
        self.share_dir = None
        if httpd:
            threading.Thread(target=httpd.shutdown, daemon=True).start()
        self.progress.set(0)
        self.status.configure(text="Раздача остановлена", text_color=self.colors["dim"])
        if self.mode == "Общая папка":
            self.create_btn.configure(text="Открыть папку в сети")

    def start_create(self):
        if not self.source_path or not self.source_path.exists():
            messagebox.showwarning("Внимание", "Сначала выберите файл или папку")
            return
        self.create_btn.configure(state="disabled", text="Создаю...")
        self.progress.set(0)
        self.status.configure(text="Хеширование...")
        threading.Thread(target=self._create, daemon=True).start()

    def _create(self):
        try:
            trackers = [t.strip() for t in self.trackers_value.splitlines() if t.strip()]
            torrent = Torrent(
                path=str(self.source_path),
                trackers=trackers or None,
                comment=self.comment_value or None,
                private=self.private_value,
            )

            def progress(_, __, done, total):
                pct = done / total if total else 0
                self.after(0, lambda: self.progress.set(pct))
                self.after(0, lambda: self.status.configure(text=f"{pct * 100:.0f}%"))

            torrent.generate(callback=progress)
            out = self.source_path.with_suffix(".torrent") if self.source_path.is_file() else self.source_path.parent / f"{self.source_path.name}.torrent"
            torrent.write(str(out))
            magnet = torrent.magnet()

            def finish():
                self.progress.set(1)
                self.status.configure(text="Готово", text_color=self.colors["success"])
                self.create_btn.configure(state="normal", text="Создать торрент")
                self._set_result(f"{out}\n\n{magnet}")

            self.after(0, finish)
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Ошибка", str(e)))
            self.after(0, lambda: self.create_btn.configure(state="normal", text="Создать торрент"))
            self.after(0, lambda: self.status.configure(text="Ошибка", text_color=self.colors["error"]))

    def _on_close(self):
        if self.httpd:
            try:
                self.httpd.shutdown()
            except Exception:
                pass
        self.destroy()


if __name__ == "__main__":
    App().mainloop()
