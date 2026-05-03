# -*- coding: utf-8 -*-
"""
Created on Wed Apr 29 09:26:33 2026

@author: lequa
"""

import cv2

#1. Đọc ảnh
image_path = 'authentic-scene-young-person-undergoing-psychological-therapy.jpg'
img = cv2.imread(image_path)

if img is None:
    print("Lỗi: Không tìm thấy ảnh.")
else:
    # 2. Thu nhỏ ảnh gốc để cửa sổ không bị tràn màn hình (giống các bước trước)
    ratio = 600 / img.shape[1]
    dim = (600, int(img.shape[0] * ratio))
    img_resized = cv2.resize(img, dim, interpolation=cv2.INTER_AREA)

    # 3. Lấy thông số chiều cao (h) và chiều rộng (w) của ảnh
    h, w = img_resized.shape[:2]
    
    #4. Xác định tọa độ vùng cần cắt
    # Để vùng cắt nằm ở giữa và có diện tích bằng 1/4:
    # - Chiều cao vùng cắt: h/2. Bắt đầu từ h/4 đến 3h/4
    # - Chiều rộng vùng cắt: w/2. Bắt đầu từ w/4 đến 3w/4
    start_y = h // 4
    end_y = start_y + (h // 2)
    
    start_x = w // 4
    end_x = start_x + (w // 2)
    
    # 5. Cắt ảnh bằng Numpy Slicing
    # LƯU Ý: Trong Numpy, trục Y (chiều cao - số hàng) đứng trước trục X (chiều rộng - số cột)
    img_cropped = img_resized[start_y:end_y, start_x:end_x]
    
    # 6. Hiển thị ảnh trước và sau khi crop
    cv2.imshow('1. Anh Truoc Khi Crop', img_resized)
    cv2.imshow('2. Anh Sau Khi Crop (1/4 tu tam)', img_cropped)

    # 7. Dừng màn hình và chờ phím bất kỳ để đóng
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    
    
