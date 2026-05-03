import os
from PIL import Image, ImageOps

def process_images():
    # Cấu hình thư mục và kích thước
    input_folder = 'input_images'
    output_png_folder = 'output_png'
    output_jpg_folder = 'output_jpg'
    target_size = (1200, 627)

    # Tạo thư mục đầu ra nếu chưa tồn tại
    os.makedirs(output_png_folder, exist_ok=True)
    os.makedirs(output_jpg_folder, exist_ok=True)

    # Kiểm tra xem thư mục input có tồn tại không
    if not os.path.exists(input_folder):
        print(f"Lỗi: Không tìm thấy thư mục '{input_folder}'. Vui lòng tạo và cho ảnh vào đó.")
        return

    # Lặp qua tất cả các file trong thư mục input
    valid_extensions = ('.jpg', '.jpeg', '.png', '.webp')
    
    count = 0
    for filename in os.listdir(input_folder):
        if filename.lower().endswith(valid_extensions):
            input_path = os.path.join(input_folder, filename)
            
            # Tách tên file và đuôi file
            name_without_ext = os.path.splitext(filename)[0]
            
            try:
                with Image.open(input_path) as img:
                    # Chuyển đổi sang hệ màu RGB nếu ảnh có nền trong suốt (RGBA) hoặc hệ màu khác
                    # Điều này rất quan trọng để có thể lưu dưới định dạng JPG
                    if img.mode in ("RGBA", "P"):
                        img = img.convert("RGB")
                    
                    # ImageOps.fit giúp tự động scale và crop phần trung tâm ảnh 
                    # để vừa đúng kích thước 1200x627 mà không làm méo hình
                    resized_img = ImageOps.fit(img, target_size, Image.Resampling.LANCZOS)
                    
                    # Đường dẫn lưu file
                    png_path = os.path.join(output_png_folder, f"{name_without_ext}.png")
                    jpg_path = os.path.join(output_jpg_folder, f"{name_without_ext}.jpg")
                    
                    # Lưu ảnh định dạng PNG
                    resized_img.save(png_path, 'PNG')
                    
                    # Lưu ảnh định dạng JPG (chất lượng 95 để giữ độ nét tốt)
                    resized_img.save(jpg_path, 'JPEG', quality=95)
                    
                    print(f"Đã xử lý thành công: {filename}")
                    count += 1
            except Exception as e:
                print(f"Có lỗi khi xử lý file {filename}: {e}")

    print(f"\nHoàn tất! Đã xử lý và lưu thành công {count} bức ảnh vào 2 định dạng.")

if __name__ == "__main__":
    process_images()