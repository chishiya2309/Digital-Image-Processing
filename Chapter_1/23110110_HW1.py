# Author: [23110110 - Lê Quang Hưng]
# Mô tả: Ứng dụng Tkinter để hiển thị ảnh từ thư mục 'output_jpg' và thực hiện các tác vụ xử lý ảnh cơ bản với OpenCV.
import os
import cv2
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk

class HW2App:
    def __init__(self, root):
        self.root = root
        self.root.title("23110110 - HW1: Xử lý ảnh với OpenCV và Tkinter")
        self.root.geometry("850x600")

        # Thư mục ảnh đầu vào
        self.folder_path = "output_jpg"
        self.image_paths = []
        self.current_image_path = None

        self.setup_ui()
        self.load_images_to_gallery()

    def setup_ui(self):
        # Frame Menu (Bên trái)
        self.frame_menu = tk.Frame(self.root, width=250, bg='#f0f0f0', padx=10, pady=10)
        self.frame_menu.pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(self.frame_menu, text="Menu bài tập", font=("Arial", 14, "bold"), bg='#f0f0f0').pack(pady=10)

        # Các nút bấm cho Task
        btn_config = {'width': 25, 'pady': 5, 'bg': '#e0e0e0'}
        tk.Button(self.frame_menu, text="1. Đọc tập ảnh (Task 1)", command=self.task1, **btn_config).pack(pady=5)
        tk.Button(self.frame_menu, text="2. Tách lớp RGB (Task 2)", command=self.task2, **btn_config).pack(pady=5)
        tk.Button(self.frame_menu, text="3. Chuyển sang Grey (Task 3)", command=self.task3, **btn_config).pack(pady=5)
        tk.Button(self.frame_menu, text="4. Hiệu ứng xoay (Task 4)", command=self.task4, **btn_config).pack(pady=5)
        tk.Button(self.frame_menu, text="5. Cắt tâm ảnh 1/4 (Task 5)", command=self.task5, **btn_config).pack(pady=5)
        
        tk.Label(self.frame_menu, text="* Hướng dẫn:\n1. Click vào icon ảnh bên phải để chọn.\n2. Chọn chức năng mong muốn trên Menu để chạy Task.\n3. Bấm phím bất kỳ để đóng ảnh OpenCV.", 
                 fg="blue", bg='#f0f0f0', justify=tk.LEFT).pack(pady=30)

        # Trạng thái ảnh đang chọn
        self.lbl_status = tk.Label(self.frame_menu, text="Chưa chọn ảnh nào", fg="red", bg='#f0f0f0')
        self.lbl_status.pack(side=tk.BOTTOM, pady=10)

        # Frame Gallery (Bên phải)
        self.frame_gallery = tk.Frame(self.root, bg='white')
        self.frame_gallery.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    def load_images_to_gallery(self):
        """Quét folder và hiển thị ảnh dưới dạng icon (thumbnail)"""
        if not os.path.exists(self.folder_path):
            tk.Label(self.frame_gallery, text=f"Lỗi: Không tìm thấy thư mục '{self.folder_path}'", fg="red", bg="white").pack(pady=20)
            return
        
        # Lấy danh sách file ảnh
        valid_exts = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.gif', '.webp')
        self.image_paths = [os.path.join(self.folder_path, f) for f in os.listdir(self.folder_path) if f.lower().endswith(valid_exts)]

        if not self.image_paths:
            tk.Label(self.frame_gallery, text="Thư mục trống. Hãy tạo ảnh trước!", bg="white").pack(pady=20)
            return

        # Mảng lưu trữ ảnh để Tkinter không bị Garbage Collector xóa mất
        self.thumbnail_images = []
        
        row, col = 0, 0
        max_cols = 3 # Số cột icon hiển thị

        for path in self.image_paths:
            try:
                # Dùng PIL để tạo Thumbnail
                img_pil = Image.open(path)
                img_pil.thumbnail((160, 160)) # Resize thành icon nhỏ
                img_tk = ImageTk.PhotoImage(img_pil)
                self.thumbnail_images.append(img_tk)

                # Tạo nút bấm (chứa icon)
                # Dùng lambda p=path để truyền đúng đường dẫn khi click
                btn = tk.Button(self.frame_gallery, image=img_tk, bd=2, relief=tk.RAISED,
                                command=lambda p=path: self.on_thumbnail_click(p))
                btn.grid(row=row, column=col, padx=10, pady=10)

                col += 1
                if col >= max_cols:
                    col = 0
                    row += 1
            except Exception as e:
                print(f"Bỏ qua file {path}: {e}")

    def on_thumbnail_click(self, path):
        self.current_image_path = path
        filename = os.path.basename(path)
        self.lbl_status.config(text=f"Đang chọn: {filename}", fg="green")
        
        img = cv2.imread(path)
        cv2.imshow("Preview - Nhan phim bat ky de dong", img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    def get_selected_image(self):
        """Hàm phụ trợ lấy ảnh đang chọn"""
        if not self.current_image_path:
            messagebox.showwarning("Nhắc nhở", "Vui lòng click vào một bức ảnh bên phải trước!")
            return None
        return cv2.imread(self.current_image_path)

    # ================= CÁC TASK CỦA HW2 =================

    def task1(self):
        """Đọc và hiển thị tập ảnh (Tối đa 3 ảnh để tránh treo máy)"""
        if not self.image_paths: return
        
        # Lấy tối đa 3 ảnh đầu tiên trong thư mục
        subset = self.image_paths[:3]
        for i, path in enumerate(subset):
            img = cv2.imread(path)
            cv2.imshow(f"Task 1 - Image {i+1}", img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    def task2(self):
        img = self.get_selected_image()
        if img is None: return
        
        b, g, r = cv2.split(img)
        cv2.imshow("Task 2 - Original", img)
        cv2.imshow("Task 2 - Red", r)
        cv2.imshow("Task 2 - Green", g)
        cv2.imshow("Task 2 - Blue", b)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    def task3(self):
        img = self.get_selected_image()
        if img is None: return
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        cv2.imshow("Task 3 - Original", img)
        cv2.imshow("Task 3 - Grayscale", gray)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    def task4(self):
        img = self.get_selected_image()
        if img is None: return
        
        h, w = img.shape[:2]
        center = (w // 2, h // 2)
        angle = 0
        window_name = "Task 4 - Rotating (Nhan Esc de thoat)"
        
        cv2.namedWindow(window_name)
        
        for _ in range(100):
            # Kiểm tra trước khi imshow — tránh tạo lại cửa sổ
            if cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1:
                break
            
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            rotated = cv2.warpAffine(img, M, (w, h))
            cv2.imshow(window_name, rotated)
            
            if cv2.waitKey(100) & 0xFF == 27:
                break
                
            angle -= 5
            
        cv2.destroyAllWindows()

    def task5(self):
        img = self.get_selected_image()
        if img is None: return
        
        h, w = img.shape[:2]
        new_w, new_h = w // 2, h // 2
        start_x, start_y = (w - new_w) // 2, (h - new_h) // 2
        
        cropped = img[start_y:start_y+new_h, start_x:start_x+new_w]
        
        cv2.imshow("Task 5 - Original", img)
        cv2.imshow("Task 5 - Cropped 1/4", cropped)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

if __name__ == "__main__":
    root = tk.Tk()
    app = HW2App(root)
    root.mainloop()