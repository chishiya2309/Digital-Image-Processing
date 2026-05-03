# -*- coding: utf-8 -*-
"""
Created on Wed Apr 29 09:20:36 2026

@author: lequa
"""

import cv2
image_path = 'authentic-scene-young-person-undergoing-psychological-therapy.jpg'
img = cv2.imread(image_path)

if img is None:
    print("Lỗi: Không tìm thấy ảnh.")
else:
    # 2. Thu nhỏ ảnh cho vừa màn hình để dễ quan sát hiệu ứng
    ratio = 600 / img.shape[1]
    dim = (600, int(img.shape[0] * ratio))
    img_resized = cv2.resize(img, dim, interpolation=cv2.INTER_AREA)
    
    #3. Lấy thông số chiều cao (h), chiều rộng (w) và xác định tâm của bức ảnh
    h, w = img_resized.shape[:2]
    center = (w // 2, h // 2)
    
    # 4. Vòng lặp xoay ảnh 100 lần
    # range(1, 101) sẽ chạy từ 1 đến 100
    for i in range(1, 101):
        # Mỗi lần tăng thêm 10 độ
        angle = i * 10
        
        # Tạo ma trận xoay (Tâm xoay, Góc xoay, Tỷ lệ thu phóng)
        # Ở đây tỷ lệ là 1.0 (giữ nguyên kích thước ảnh)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        
        # Áp dụng phép xoay lên ảnh
        rotated_img = cv2.warpAffine(img_resized, M, (w, h))
        
        # 5. Hiển thị ảnh đã xoay trên CÙNG MỘT cửa sổ
        cv2.imshow('Hieu ung xoay anh', rotated_img)
        
        # 6. Tạm dừng 0.1 giây (100 mili-giây)
        # Hàm waitKey ở đây vừa có tác dụng tạo độ trễ, vừa giúp OpenCV kịp vẽ lại ảnh lên cửa sổ
        key = cv2.waitKey(100)
        
        # (Tùy chọn thêm) Nếu nhấn phím ESC (mã ASCII là 27) thì thoát vòng lặp sớm
        if key == 27:
            break
        
    # Sau khi quay xong 100 lần, giữ nguyên kết quả cuối cùng trên màn hình
    print("Đã hoàn tất 100 lần xoay!")
    cv2.waitKey(0)
    
    # Dọn dẹp bộ nhớ
    cv2.destroyAllWindows()