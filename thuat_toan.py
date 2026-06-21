"""
thuat_toan.py
=============
Module chứa các thuật toán biến đổi mức xám.
File này KHÔNG chứa bất kỳ thành phần giao diện nào.
Chỉ xử lý ảnh thuần túy.
"""

import cv2
import numpy as np


def bien_doi_am_ban(img):
    """
    ╔════════════════════════════════════════════════════════════════════════╗
    ║  BIẾN ĐỔI ÂM BẢN (Negative/Inverse Transformation)                   ║
    ╚════════════════════════════════════════════════════════════════════════╝
    
    📐 CÔNG THỨC: s = 255 - r
        • r: giá trị pixel gốc (0-255)
        • s: giá trị pixel kết quả (0-255)
    
    🎯 TÁC DỤNG:
        • Đảo ngược cường độ sáng của toàn bộ ảnh
        • Vùng sáng thành tối, vùng tối thành sáng
        • Tạo hiệu ứng "ảnh âm bản" như phim ảnh
    
    💡 ỨNG DỤNG:
        • Làm nổi bật chi tiết trong vùng tối
        • Kiểm tra độ chính xác của ảnh
        • Phân tích y tế (X-ray, MRI)
        • Tạo hiệu ứng nghệ thuật
    
    📊 VÍ DỤ:
        • Pixel gốc 0 (đen) → 255 (trắng)
        • Pixel gốc 128 (xám) → 127 (xám)
        • Pixel gốc 255 (trắng) → 0 (đen)
    
    Parameters:
        img (numpy.ndarray): Ảnh xám đầu vào (uint8, 0-255)
    
    Returns:
        numpy.ndarray: Ảnh âm bản (uint8, 0-255)
    """
    result = 255 - img
    return result.astype(np.uint8)


def bien_doi_log(img):
    """
    ╔════════════════════════════════════════════════════════════════════════╗
    ║  BIẾN ĐỔI LOGARITHM (Log Transformation)                              ║
    ╚════════════════════════════════════════════════════════════════════════╝
    
    📐 CÔNG THỨC:
        • c = 255 / log(1 + max(r))
        • s = c * log(1 + r)
    
    🎯 TÁC DỤNG:
        • Nén dải động (dynamic range compression)
        • Kéo giãn các giá trị cường độ thấp (làm sáng vùng tối)
        • Nén các giá trị cường độ cao (làm tối vùng sáng)
        • Giảm độ tương phản giữa sáng và tối
    
    💡 ỨNG DỤNG:
        • Xử lý Fourier spectrum (phổ tần số)
        • Làm nổi bật chi tiết trong vùng tối
        • Ảnh có dải động rất lớn (ví dụ: ảnh y tế)
        • Hiệu chỉnh ảnh bị phơi sáng quá mức
    
    📊 ĐẶC ĐIỂM:
        • Pixel nhỏ được kéo giãn hơn pixel lớn
        • Phù hợp cho ảnh có histogram tập trung ở một bên
    
    Parameters:
        img (numpy.ndarray): Ảnh xám đầu vào (uint8, 0-255)
    
    Returns:
        numpy.ndarray: Ảnh sau biến đổi log (uint8, 0-255)
    """
    img_float = img.astype(np.float64)
    max_val = np.max(img_float)
    if max_val == 0:
        return img.copy()
    
    c = 255.0 / np.log(1 + max_val)
    result = c * np.log(1 + img_float)
    result = np.clip(result, 0, 255)
    
    return result.astype(np.uint8)


def bien_doi_gamma(img, gamma_val):
    """
    ╔════════════════════════════════════════════════════════════════════════╗
    ║  BIẾN ĐỔI GAMMA (Power-Law/Gamma Correction)                          ║
    ╚════════════════════════════════════════════════════════════════════════╝
    
    📐 CÔNG THỨC:
        • r_norm = img / 255.0     (chuẩn hóa về [0, 1])
        • s_norm = r_norm ^ γ       (áp dụng lũy thừa)
        • s = s_norm * 255          (chuyển về [0, 255])
    
    🎯 TÁC DỤNG (phụ thuộc vào giá trị γ):
        • γ = 1.0: Không thay đổi
        • γ < 1.0: Làm sáng ảnh (gamma expansion)
          - Kéo giãn vùng tối, nén vùng sáng
          - Thích hợp cho ảnh quá tối
        • γ > 1.0: Làm tối ảnh (gamma compression)
          - Nén vùng tối, kéo giãn vùng sáng
          - Thích hợp cho ảnh quá sáng
    
    💡 ỨNG DỤNG:
        • Hiệu chỉnh gamma màn hình (gamma correction)
        • Điều chỉnh độ sáng từng dãi pixel
        • Xử lý ảnh quá tối hoặc quá sáng
        • Chuẩn hóa cường độ sáng trong chụp ảnh
    
    📊 VÍ DỤ:
        • γ = 0.5: Bình phương căn (làm sáng)
        • γ = 2.0: Bình phương (làm tối)
        • γ = 1.5: Trung bình (điều chỉnh cân bằng)
    
    Parameters:
        img (numpy.ndarray): Ảnh xám đầu vào (uint8, 0-255)
        gamma_val (float): Giá trị gamma (0.1 đến 5.0)
    
    Returns:
        numpy.ndarray: Ảnh sau biến đổi gamma (uint8, 0-255)
    """
    r_norm = img.astype(np.float64) / 255.0
    s_norm = np.power(r_norm, gamma_val)
    result = s_norm * 255.0
    return result.astype(np.uint8)


def bien_doi_phan_nguong(img, thresh_val):
    """
    ╔════════════════════════════════════════════════════════════════════════╗
    ║  BIẾN ĐỔI PHÂN NGƯỠNG (Thresholding Transformation)                   ║
    ╚════════════════════════════════════════════════════════════════════════╝
    
    📐 CÔNG THỨC (Thresholding nhị phân):
        • Nếu r > threshold: s = 255 (trắng)
        • Nếu r ≤ threshold: s = 0   (đen)
    
    🎯 TÁC DỤNG:
        • Chuyển ảnh xám thành ảnh nhị phân (đen-trắng)
        • Loại bỏ nuances màu, chỉ giữ lại hai tones
        • Tạo ranh giới rõ ràng giữa vật thể và nền
    
    💡 ỨNG DỤNG:
        • Phân đoạn ảnh (image segmentation)
        • Tách vật thể khỏi nền (object-background separation)
        • Nhận dạng văn bản (OCR - Optical Character Recognition)
        • Xử lý ảnh nhị phân trong công nghiệp
    
    📊 ĐẶC ĐIỂM:
        • Đơn giản nhưng hiệu quả với ảnh có contrast cao
        • Cần chọn ngưỡng phù hợp để tránh mất mát thông tin
        • Cửa sổ đơn phân, hoạt động tốt với ảnh có hình thù rõ ràng
    
    Parameters:
        img (numpy.ndarray): Ảnh xám đầu vào (uint8, 0-255)
        thresh_val (int): Ngưỡng phân tách (0 đến 255)
    
    Returns:
        numpy.ndarray: Ảnh nhị phân (uint8, giá trị 0 hoặc 255)
    """
    _, result = cv2.threshold(
        img,
        thresh_val,
        255,
        cv2.THRESH_BINARY
    )
    return result


def bien_doi_contrast_stretching(img, r_min, r_max):
    """
    ╔════════════════════════════════════════════════════════════════════════╗
    ║  BIẾN ĐỔI KÉOA GIÃN ĐỘ TƯƠNG PHẢN (Contrast Stretching)               ║
    ╚════════════════════════════════════════════════════════════════════════╝
    
    📐 CÔNG THỨC:
        • s = ((r - r_min) / (r_max - r_min)) * 255
        • Chuyển dải [r_min, r_max] thành [0, 255]
    
    🎯 TÁC DỤNG:
        • Kéo giãn phạm vi cường độ của ảnh
        • Tăng độ tương phản (contrast enhancement)
        • Làm ảnh sáng và tối hơn, chi tiết rõ hơn
        • Tận dụng toàn bộ dải 0-255
    
    💡 ỨNG DỤNG:
        • Cải thiện ảnh bị kém tương phản (low contrast image)
        • Xử lý ảnh chụp trong điều kiện ánh sáng kém
        • Tăng cường chi tiết trong ảnh nông nổi vùng
        • Chuẩn bị ảnh cho các quá trình xử lý tiếp theo
    
    📊 ĐẶC ĐIỂM:
        • Giữ thứ tự tương đối của các giá trị pixel
        • Rất hiệu quả cho ảnh có histogram hẹp
        • Không làm mất mát thông tin, chỉ kéo giãn
    
    💬 GHI CHÚ:
        • r_min = 50, r_max = 200: Chỉ sử dụng 150/256 dải gốc
        • Những pixel < 50 thành 0 (đen), > 200 thành 255 (trắng)
    
    Parameters:
        img (numpy.ndarray): Ảnh xám đầu vào (uint8, 0-255)
        r_min (int): Giá trị cường độ tối thiểu của dải gốc (0 đến 255)
        r_max (int): Giá trị cường độ tối đa của dải gốc (r_min đến 255)
    
    Returns:
        numpy.ndarray: Ảnh sau kéo giãn tương phản (uint8, 0-255)
    """
    if r_min >= r_max:
        r_max = r_min + 1
    
    img_float = img.astype(np.float64)
    result = ((img_float - r_min) / (r_max - r_min)) * 255.0
    result = np.clip(result, 0, 255)
    
    return result.astype(np.uint8)


def bien_doi_gray_level_slicing(img, a, b, giu_nen=False):
    """
    ╔════════════════════════════════════════════════════════════════════════╗
    ║  BIẾN ĐỔI CẮT LÁT MỨC XÁM (Gray-level Slicing)                        ║
    ╚════════════════════════════════════════════════════════════════════════╝
    
    📐 CÔNG THỨC:
        Dùng mặt nạ logic để chọn vùng [a, b]:
        • Nếu a ≤ r ≤ b: s = 255 (hoặc giữ r nếu giu_nen=True)
        • Ngoài dải:
          - giu_nen = False: s = 0 (đen)
          - giu_nen = True: s = r (giữ nguyên)
    
    🎯 TÁC DỤNG:
        • Làm nổi bật một dải mức xám cụ thể trong ảnh
        • Tách riêng các vùng có cường độ trong khoảng [a, b]
        • Loại bỏ hoặc giữ lại nền tùy theo chọn
    
    💡 ỨNG DỤNG:
        • Phân tích y tế: tách riêng mô bệnh, mô khỏe mạnh
        • Ứng dụng công nghiệp: phát hiện lỗi, dị vật
        • Chọn lọc chi tiết ảnh: tách vùng quan trọng
        • Xử lý ảnh hàng không: tách đối tượng cụ thể
    
    📊 ĐẶC ĐIỂM:
        • Bảo toàn cấu trúc ảnh khi giu_nen=True
        • Tạo ảnh nhị phân hoặc bán nhị phân khi giu_nen=False
        • Rất hữu ích khi dải quan tâm khác với nền
    
    💬 VÍ DỤ:
        • a=100, b=180: Chỉ nổi bật vùng xám trung bình
        • giu_nen=True: Giữ nền gốc, bôi đỏ vùng quan tâm
        • giu_nen=False: Xóa nền, chỉ còn vùng quan tâm (trắng)
    
    Parameters:
        img (numpy.ndarray): Ảnh xám đầu vào (uint8, 0-255)
        a (int): Mức xám tối thiểu của dải (0 đến 255)
        b (int): Mức xám tối đa của dải (a đến 255)
        giu_nen (bool): 
            - False: Nền = đen, vùng [a,b] = trắng (mặc định)
            - True: Nền = giữ nguyên, vùng [a,b] = trắng
    
    Returns:
        numpy.ndarray: Ảnh sau cắt lát mức xám (uint8, 0-255)
    """
    if a >= b:
        b = a + 1
    
    mask = (img >= a) & (img <= b)
    result = np.zeros_like(img, dtype=np.uint8)
    
    if giu_nen:
        result = img.copy()
        result[mask] = 255
    else:
        result[mask] = 255
    
    return result