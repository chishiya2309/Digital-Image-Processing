import cv2
import numpy as np

#1. Đọc ảnh
image_path = 'authentic-scene-young-person-undergoing-psychological-therapy.jpg'
img = cv2.imread(image_path)

if img is None:
    print(f"Lỗi: Không thể tìm thấy hoặc mở ảnh tại '{image_path}'. Vui lòng kiểm tra lại đường dẫn!")
else:
    # 2. Thu nhỏ ảnh (để dễ dàng hiển thị 4 cửa sổ cùng lúc)
    # Ở đây thu nhỏ chiều ngang về 600 pixel, chiều cao tự động co theo tỷ lệ
    ratio = 600 / img.shape[1]
    dim = (600, int(img.shape[0] * ratio))
    img_resized = cv2.resize(img, dim, interpolation=cv2.INTER_AREA)
    
    #3. Tách 3 kênh màu (thứ tự trong openCV là B, G, R)
    b, g, r = cv2.split(img_resized)
    
    #4. Tạo một ma trận toàn số 0 có cùng kích thước với bức ảnh
    # Ma trận này dùng để lấp đầy các kênh màu bị thiếu khi hiển thị
    zeros = np.zeros(img_resized.shape[:2], dtype="uint8")
     
    #5. Gộp các kênh lại để hiển thị đúng màu (nếu không, ảnh tách ra sẽ chỉ có màu xám)
    # Lớp Đỏ (Red): Chỉ giữ kênh R, kênh B và G cho bằng 0
    img_red = cv2.merge([zeros, zeros, r])
    
    # Lớp Xanh lá (Green): Chỉ giữ kênh G, kênh B và R cho bằng 0
    img_green = cv2.merge([zeros, g, zeros])
    
    # Lớp Xanh dương (Blue): Chỉ giữ kênh B, kênh G và R cho bằng 0
    img_blue = cv2.merge([b, zeros, zeros])
    
    # Cờ cv2.COLOR_BGR2GRAY chỉ định việc chuyển từ BGR sang Grayscale
    img_gray = cv2.cvtColor(img_resized, cv2.COLOR_BGR2GRAY)
    
    # 6. Hiển thị các cửa sổ
    cv2.imshow('Anh Goc (BGR)', img_resized)
    cv2.imshow('Lop Mau Do (Red)', img_red)
    cv2.imshow('Lop Mau Xanh La (Green)', img_green)
    cv2.imshow('Lop Mau Xanh Duong (Blue)', img_blue)
    cv2.imshow('Anh Xam (Grayscale)', img_gray)

    # Dừng màn hình và chờ phím bất kỳ để đóng
    cv2.waitKey(0)
    cv2.destroyAllWindows()