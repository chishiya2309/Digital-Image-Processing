import tkinter as tk
from tkinter import filedialog, ttk
import threading
import os
import cv2
from PIL import Image, ImageTk
import math

# Các đuôi file ảnh phổ biến để lọc khi quét thư mục
IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.tif', '.webp', '.ico'}

THUMBNAIL_SIZE = 90
THUMB_PAD = 6
COLS = 4

BG_DARK     = "#1a1d23"
BG_PANEL    = "#22262f"
BG_CARD     = "#2a2f3a"
ACCENT      = "#4f8ef7"
ACCENT2     = "#7c5cbf"
TEXT_MAIN   = "#e8eaf0"
TEXT_SUB    = "#8a90a0"
BORDER      = "#353a47"
HOVER_BG    = "#343a4a"
SELECTED_BG = "#2d3f6b"


class ImageBrowser(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("23110110 - Show Images with OpenCV and Tkinter")
        self.configure(bg=BG_DARK)
        self.geometry("900x620")
        self.minsize(700, 480)

        self.image_paths = []   # Danh sách đường dẫn ảnh tìm được
        self.thumbnails = []          # keep PhotoImage refs
        self.thumb_labels = []  # Các widget cell thumbnail
        self.selected_idx = None # Index thumbnail đang chọn
        self.current_display = None   # PhotoImage ảnh lớn đang hiển thị

        self._build_ui()
        self._show_placeholder("Chọn một thư mục để bắt đầu")

    # ── UI construction ─────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Left sidebar ──────────────────────────────────────────────────
        sidebar = tk.Frame(self, bg=BG_PANEL, width=160)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)

        logo_frame = tk.Frame(sidebar, bg=BG_PANEL)
        logo_frame.pack(fill=tk.X, padx=14, pady=(20, 8))

        tk.Label(logo_frame, text="🖼", font=("Segoe UI Emoji", 28),
                 bg=BG_PANEL, fg=ACCENT).pack()
        tk.Label(logo_frame, text="Image\nBrowser", font=("Georgia", 13, "bold"),
                 bg=BG_PANEL, fg=TEXT_MAIN, justify="center").pack()

        tk.Frame(sidebar, bg=BORDER, height=1).pack(fill=tk.X, padx=10, pady=16)

        # Folder path display
        self.folder_var = tk.StringVar(value="Chưa chọn thư mục")
        tk.Label(sidebar, text="THƯ MỤC HIỆN TẠI", font=("Segoe UI", 7, "bold"),
                 bg=BG_PANEL, fg=TEXT_SUB).pack(padx=12, anchor="w")
        self.folder_label = tk.Label(sidebar, textvariable=self.folder_var,
                                     font=("Segoe UI", 8), bg=BG_PANEL, fg=TEXT_SUB,
                                     wraplength=136, justify="left")
        self.folder_label.pack(padx=12, pady=(2, 12), anchor="w")

        self.count_label = tk.Label(sidebar, text="", font=("Segoe UI", 8),
                                    bg=BG_PANEL, fg=ACCENT)
        self.count_label.pack(padx=12, anchor="w")

        tk.Frame(sidebar, bg=BORDER, height=1).pack(fill=tk.X, padx=10, pady=14)

        # Buttons
        self._make_button(sidebar, "Chọn Folder", self._pick_folder,
                          bg=ACCENT, fg="white").pack(padx=12, pady=4, fill=tk.X)
        self._make_button(sidebar, "Đóng", self.destroy,
                          bg="#c0392b", fg="white").pack(padx=12, pady=4, fill=tk.X)

        # ── Right area ────────────────────────────────────────────────────
        right = tk.Frame(self, bg=BG_DARK)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Top: chỗ xem ảnh lớn
        self.viewer_frame = tk.Frame(right, bg=BG_DARK)
        self.viewer_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(12, 6))

        self.viewer_canvas = tk.Canvas(self.viewer_frame, bg=BG_PANEL,
                                       highlightthickness=0)
        self.viewer_canvas.pack(fill=tk.BOTH, expand=True)
        self.viewer_canvas.bind("<Configure>", self._on_viewer_resize)

        # Bottom: thumbnail strip with scrollbar
        strip_outer = tk.Frame(right, bg=BG_DARK)
        strip_outer.pack(fill=tk.X, padx=12, pady=(0, 10))

        tk.Frame(strip_outer, bg=BORDER, height=1).pack(fill=tk.X)

        # Scrollable thumbnail area
        thumb_container = tk.Frame(strip_outer, bg=BG_DARK)
        thumb_container.pack(fill=tk.X, pady=6)

        self.thumb_canvas = tk.Canvas(thumb_container, bg=BG_DARK,
                                      highlightthickness=0, height=THUMBNAIL_SIZE + 32)
        self.thumb_scrollbar = ttk.Scrollbar(thumb_container, orient=tk.HORIZONTAL,
                                             command=self.thumb_canvas.xview)
        self.thumb_canvas.configure(xscrollcommand=self.thumb_scrollbar.set)

        self.thumb_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.thumb_canvas.pack(side=tk.TOP, fill=tk.X)

        self.thumb_inner = tk.Frame(self.thumb_canvas, bg=BG_DARK)
        self.thumb_canvas_window = self.thumb_canvas.create_window(
            (0, 0), window=self.thumb_inner, anchor="nw")
        self.thumb_inner.bind("<Configure>", self._on_thumb_configure)
        self.thumb_canvas.bind("<MouseWheel>", self._on_mousewheel)

    def _make_button(self, parent, text, command, bg=BG_CARD, fg=TEXT_MAIN):
        btn = tk.Button(parent, text=text, command=command,
                        font=("Segoe UI", 9, "bold"),
                        bg=bg, fg=fg, activebackground=HOVER_BG,
                        activeforeground=TEXT_MAIN,
                        relief=tk.FLAT, bd=0, cursor="hand2",
                        padx=10, pady=8)
        return btn

    # ── Placeholder ──────────────────────────────────────────────────────

    def _show_placeholder(self, message="Không có ảnh trong thư mục này"):
        self.viewer_canvas.delete("all")
        self.current_display = None
    
        self.update_idletasks()   # ép tkinter render layout trước
    
        w = self.viewer_canvas.winfo_width()
        h = self.viewer_canvas.winfo_height()
    
        if w < 50:
            w = 500
        if h < 50:
            h = 300
    
        cx, cy = w // 2, h // 2

        # Camera icon (drawn with canvas)
        r = 50
        # body
        self.viewer_canvas.create_rectangle(cx - r, cy - r // 2 + 6,
                                             cx + r, cy + r // 2 + 6,
                                             outline=TEXT_SUB, width=3,
                                             fill="", dash=(6, 3))
        # lens circle
        self.viewer_canvas.create_oval(cx - 22, cy - 16, cx + 22, cy + 28,
                                       outline=TEXT_SUB, width=2, fill="")
        # cross in lens
        self.viewer_canvas.create_line(cx - 14, cy + 6, cx + 14, cy + 6,
                                       fill="#c0392b", width=3)
        self.viewer_canvas.create_line(cx, cy - 8, cx, cy + 20,
                                       fill="#c0392b", width=3)
        # text
        self.viewer_canvas.create_text(cx, cy + r + 22,
                                       text="NO IMAGE", fill=TEXT_MAIN,
                                       font=("Georgia", 18, "bold"))
        self.viewer_canvas.create_text(cx, cy + r + 50,
                                       text="AVAILABLE", fill=TEXT_MAIN,
                                       font=("Georgia", 18, "bold"))
        self.viewer_canvas.create_text(cx, cy + r + 78,
                                       text=message, fill=TEXT_SUB,
                                       font=("Segoe UI", 10))

    # ── Folder picking & scanning ─────────────────────────────────────────

    def _pick_folder(self):
        folder = filedialog.askdirectory(title="Chọn thư mục ảnh")
        if not folder:
            return
        short = folder if len(folder) <= 28 else "…" + folder[-25:]
        self.folder_var.set(short)
        self._clear_thumbnails()
        self._show_placeholder("Đang quét thư mục…")
        threading.Thread(target=self._scan_folder, args=(folder,), daemon=True).start()

    def _scan_folder(self, folder):
        paths = []
        for root, _, files in os.walk(folder):
            for f in sorted(files):
                if os.path.splitext(f)[1].lower() in IMAGE_EXTENSIONS:
                    paths.append(os.path.join(root, f))
        self.after(0, lambda: self._on_scan_done(paths))

    def _on_scan_done(self, paths):
        self.image_paths = paths
        if not paths:
            self.count_label.config(text="0 ảnh tìm thấy")
            self._show_placeholder("Không có ảnh trong thư mục này")
            return
        self.count_label.config(text=f"{len(paths)} ảnh tìm thấy")
        self._show_placeholder("Nhấn vào ảnh bên dưới để xem")
        self._build_thumbnails()

    # ── Thumbnail strip ───────────────────────────────────────────────────

    def _clear_thumbnails(self):
        for w in self.thumb_inner.winfo_children():
            w.destroy()
        self.thumbnails.clear()
        self.thumb_labels.clear()
        self.selected_idx = None

    def _build_thumbnails(self):
        self._clear_thumbnails()
        for idx, path in enumerate(self.image_paths):
            self._add_thumbnail(idx, path)

    def _add_thumbnail(self, idx, path):
        try:
            img = cv2.imread(path)
            if img is None:
                raise ValueError("Cannot read")
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            h, w = img.shape[:2]
            scale = THUMBNAIL_SIZE / max(h, w)
            nh, nw = int(h * scale), int(w * scale)
            img = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA)
            pil = Image.fromarray(img)
        except Exception:
            pil = Image.new("RGB", (THUMBNAIL_SIZE, THUMBNAIL_SIZE), "#2a2f3a")

        # Pad to square
        thumb = Image.new("RGB", (THUMBNAIL_SIZE, THUMBNAIL_SIZE), BG_CARD)
        paste_x = (THUMBNAIL_SIZE - pil.width) // 2
        paste_y = (THUMBNAIL_SIZE - pil.height) // 2
        # Convert hex to RGB for paste background
        bg_rgb = tuple(int(BG_CARD[i:i+2], 16) for i in (1, 3, 5))
        thumb = Image.new("RGB", (THUMBNAIL_SIZE, THUMBNAIL_SIZE), bg_rgb)
        thumb.paste(pil, (paste_x, paste_y))

        photo = ImageTk.PhotoImage(thumb)
        self.thumbnails.append(photo)

        cell = tk.Frame(self.thumb_inner, bg=BG_CARD,
                        width=THUMBNAIL_SIZE + THUMB_PAD * 2,
                        height=THUMBNAIL_SIZE + THUMB_PAD * 2 + 18)
        cell.pack(side=tk.LEFT, padx=4, pady=4)
        cell.pack_propagate(False)

        lbl = tk.Label(cell, image=photo, bg=BG_CARD, cursor="hand2")
        lbl.pack(pady=(THUMB_PAD, 2))

        # filename under thumb
        fname = os.path.basename(path)
        if len(fname) > 12:
            fname = fname[:10] + "…"
        tk.Label(cell, text=fname, font=("Segoe UI", 7), bg=BG_CARD,
                 fg=TEXT_SUB).pack()

        lbl.bind("<Button-1>", lambda e, i=idx, c=cell: self._select(i, c))
        cell.bind("<Button-1>", lambda e, i=idx, c=cell: self._select(i, c))
        lbl.bind("<Enter>", lambda e, c=cell: self._hover(c, True))
        lbl.bind("<Leave>", lambda e, c=cell, i=idx: self._hover(c, False, i))

        self.thumb_labels.append(cell)

    def _hover(self, cell, enter, idx=None):
        if idx is not None and idx == self.selected_idx:
            return
        cell.config(bg=HOVER_BG if enter else BG_CARD)
        for child in cell.winfo_children():
            child.config(bg=HOVER_BG if enter else BG_CARD)

    def _select(self, idx, cell):
        # Deselect previous
        if self.selected_idx is not None and self.selected_idx != idx:
            prev = self.thumb_labels[self.selected_idx]
            prev.config(bg=BG_CARD)
            for ch in prev.winfo_children():
                ch.config(bg=BG_CARD)

        self.selected_idx = idx
        cell.config(bg=SELECTED_BG)
        for ch in cell.winfo_children():
            ch.config(bg=SELECTED_BG)

        self._display_image(self.image_paths[idx])

    def _on_thumb_configure(self, event):
        self.thumb_canvas.configure(scrollregion=self.thumb_canvas.bbox("all"))

    def _on_mousewheel(self, event):
        self.thumb_canvas.xview_scroll(int(-1 * (event.delta / 120)), "units")

    # ── Main image display ────────────────────────────────────────────────

    def _display_image(self, path):
        try:
            img = cv2.imread(path)
            if img is None:
                raise ValueError("Cannot read")
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        except Exception:
            self._show_placeholder(f"Không thể đọc: {os.path.basename(path)}")
            return

        self._raw_image = img          # keep for resize
        self._render_image()

    def _render_image(self):
        if not hasattr(self, '_raw_image') or self._raw_image is None:
            return
        img = self._raw_image
        h, w = img.shape[:2]
        cw = self.viewer_canvas.winfo_width() or 500
        ch = self.viewer_canvas.winfo_height() or 300
        scale = min(cw / w, ch / h, 1.0)
        nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
        resized = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA)
        pil = Image.fromarray(resized)
        self.current_display = ImageTk.PhotoImage(pil)

        self.viewer_canvas.delete("all")
        # subtle vignette background
        self.viewer_canvas.create_rectangle(0, 0, cw, ch, fill=BG_PANEL, outline="")
        x, y = cw // 2, ch // 2
        # drop shadow
        self.viewer_canvas.create_rectangle(x - nw // 2 + 4, y - nh // 2 + 4,
                                             x + nw // 2 + 4, y + nh // 2 + 4,
                                             fill="#0a0c10", outline="")
        self.viewer_canvas.create_image(x, y, image=self.current_display)

    def _on_viewer_resize(self, event):
        if self.current_display is not None or hasattr(self, '_raw_image'):
            self.after(50, self._render_image)


# ── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = ImageBrowser()
    app.mainloop()