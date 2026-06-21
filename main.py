"""
main.py
=======
Controller điều phối toàn bộ chương trình.
Kết nối giao diện (giao_dien.py) với thuật toán (thuat_toan.py).

Luồng hoạt động:
    1. Người dùng chọn ảnh => load_image_event()
    2. Thuật toán/tham số thay đổi => update_ui_and_process()
    3. Xử lý ảnh => process_image()
    4. Cập nhật giao diện => render_plots()
    5. Lưu ảnh => save_image_event()
"""

import cv2
import tkinter as tk
from tkinter import filedialog
from tkinter import messagebox

import thuat_toan
from giao_dien import GiaoDien


class ImageProcessingApp:
    """
    Lớp Controller chính của ứng dụng.
    
    Quản lý:
    - Trạng thái ảnh (ảnh gốc, ảnh đã xử lý)
    - Điều phối giữa giao diện và thuật toán
    - Xử lý toàn bộ sự kiện người dùng
    """

    def __init__(self, root):
        """
        Khởi tạo ứng dụng.
        
        Parameters:
            root: Cửa sổ Tkinter gốc
        """
        self.root = root

        # --- Biến trạng thái ảnh ---
        self.img_original = None   # Ảnh gốc (numpy array, grayscale)
        self.img_processed = None  # Ảnh sau xử lý (numpy array)

        # --- Khởi tạo giao diện, truyền callback vào ---
        # Nút "Chọn ảnh" => luôn mở dialog chọn file mới
        # Đổi thuật toán / kéo slider => xử lý lại ảnh hiện tại
        # Nút "Lưu ảnh" => lưu ảnh kết quả
        self.ui = GiaoDien(
            root=self.root,
            xu_ly_chon_anh=self.load_image_event,
            xu_ly_bien_doi=self.update_ui_and_process,
            xu_ly_luu_anh=self.save_image_event
        )

    # =========================================================
    # 1. XỬ LÝ SỰ KIỆN CHÍNH TỪ GIAO DIỆN
    # =========================================================

    def load_image_event(self):
        """
        Mở hộp thoại chọn file ảnh.
        Đọc ảnh ở chế độ grayscale bằng OpenCV.
        Nếu thành công: lưu ảnh gốc và xử lý tiếp.
        """
        # Mở hộp thoại chọn file, lọc các định dạng ảnh phổ biến
        duong_dan = filedialog.askopenfilename(
            title="Chọn ảnh đầu vào",
            filetypes=[
                ("Tệp ảnh", "*.png *.jpg *.jpeg *.bmp *.tiff *.tif *.webp"),
                ("Tất cả tệp", "*.*")
            ]
        )

        # Người dùng bấm Cancel => không làm gì
        if not duong_dan:
            return

        # Đọc ảnh — dùng numpy để hỗ trợ đường dẫn có tiếng Việt/Unicode
        # cv2.imread() bị lỗi với đường dẫn Unicode trên Windows,
        # nên đọc file thành bytes trước, rồi decode bằng OpenCV
        try:
            with open(duong_dan, "rb") as f:
                file_bytes = f.read()
            import numpy as np
            arr = np.frombuffer(file_bytes, dtype=np.uint8)
            img = cv2.imdecode(arr, cv2.IMREAD_GRAYSCALE)
            # Đảm bảo ảnh luôn là 2D (H x W) — tức ảnh xám thực sự
            # Một số file ảnh dù đọc GRAYSCALE vẫn trả về 3 kênh
            # => Matplotlib sẽ bỏ qua cmap='gray' và hiển thị màu sai
            if img is not None and img.ndim == 3:
                img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        except Exception:
            img = None

        # Kiểm tra đọc thành công
        if img is None:
            messagebox.showerror(
                "Lỗi",
                "Không thể đọc file ảnh!\nVui lòng chọn file ảnh hợp lệ."
            )
            return

        # Lưu ảnh gốc vào biến trạng thái
        self.img_original = img

        # Cập nhật nhãn tên file trên giao diện
        # Chỉ lấy tên file, không lấy toàn bộ đường dẫn
        ten_file = duong_dan.split("/")[-1].split("\\")[-1]
        self.ui.cap_nhat_ten_file(ten_file)

        # Xử lý ảnh và cập nhật giao diện
        self.update_ui_and_process()

    # =========================================================
    # 2. CẬP NHẬT GIAO DIỆN VÀ CHUẨN BỊ XỬ LÝ
    # =========================================================

    def update_ui_and_process(self):
        """
        Cập nhật trạng thái hiển thị thanh trượt dựa trên thuật toán được chọn,
        sau đó gọi process_image() để xử lý ảnh.
        
        Quy tắc ẩn/hiện slider:
        - Gamma => hiện slider Gamma (0.1 – 5.0)
        - Phân ngưỡng => hiện slider Ngưỡng (0 – 255)
        - Âm bản / Log => ẩn slider
        """
        ten_thuat_toan = self.ui.lay_thuat_toan()

        if ten_thuat_toan == "Gamma":
            # Cấu hình slider cho Gamma
            self.ui.cap_nhat_slider(
                from_=0.1, to=5.0, resolution=0.1,
                gia_tri_mac_dinh=self.ui.lay_gia_tri_slider(),
                nhan="Gamma"
            )
            self.ui.hien_slider()

        elif ten_thuat_toan == "Phân ngưỡng":
            # Cấu hình slider cho Ngưỡng
            self.ui.cap_nhat_slider(
                from_=0, to=255, resolution=1,
                gia_tri_mac_dinh=self.ui.lay_gia_tri_slider(),
                nhan="Ngưỡng"
            )
            self.ui.hien_slider()

        else:
            # Âm bản và Log không cần tham số
            self.ui.an_slider()

        # Xử lý ảnh
        self.process_image()

    # =========================================================
    # 3. XỬ LÝ ẢNH (GỌI THUẬT TOÁN)
    # =========================================================

    def process_image(self):
        """
        🔄 XỬ LÝ ẢNH - Áp dụng thuật toán được chọn lên ảnh gốc
        
        Quy trình:
        1. Kiểm tra ảnh gốc có tồn tại chưa
        2. Lấy tên thuật toán và tham số từ giao diện
        3. Gọi hàm thuật toán tương ứng từ module thuat_toan.py
        4. Lưu kết quả vào self.img_processed
        5. Cập nhật 4 ô hiển thị (gọi render_plots)
        
        ⚠️ LƯU Ý:
            - Nếu chưa chọn ảnh: hiện cảnh báo yêu cầu chọn ảnh
            - Các tham số được lấy trực tiếp từ UI (sliders, checkboxes)
        
        Các thuật toán được hỗ trợ:
        ├─ Âm bản: Đảo ngược cường độ sáng
        ├─ Log: Nén dải động
        ├─ Gamma: Hiệu chỉnh độ sáng (kéo/nén vùng tối/sáng)
        ├─ Phân ngưỡng: Tách ảnh thành đen-trắng
        ├─ Contrast Stretching: Kéo giãn độ tương phản
        └─ Gray-level Slicing: Làm nổi bật một dải mức xám
        """
        # Kiểm tra đã có ảnh chưa
        if self.img_original is None:
            messagebox.showwarning(
                "Thông báo",
                "Vui lòng chọn ảnh đầu vào trước!"
            )
            return

        # Lấy thuật toán hiện tại từ giao diện
        ten_thuat_toan = self.ui.lay_thuat_toan()

        # --- Áp dụng thuật toán tương ứng ---
        if ten_thuat_toan == "Âm bản":
            # Không cần tham số
            self.img_processed = thuat_toan.bien_doi_am_ban(self.img_original)

        elif ten_thuat_toan == "Log":
            # Không cần tham số
            self.img_processed = thuat_toan.bien_doi_log(self.img_original)

        elif ten_thuat_toan == "Gamma":
            # Lấy giá trị gamma từ slider
            gamma_val = float(self.ui.lay_gia_tri_slider())
            self.img_processed = thuat_toan.bien_doi_gamma(self.img_original, gamma_val)

        elif ten_thuat_toan == "Phân ngưỡng":
            # Lấy giá trị ngưỡng từ slider (ép sang int)
            thresh_val = int(self.ui.lay_gia_tri_slider())
            self.img_processed = thuat_toan.bien_doi_phan_nguong(self.img_original, thresh_val)

        elif ten_thuat_toan == "Contrast Stretching":
            # Lấy giá trị r_min và r_max từ slider đôi
            r_min, r_max = self.ui.lay_gia_tri_slider_doi()
            self.img_processed = thuat_toan.bien_doi_contrast_stretching(
                self.img_original, r_min, r_max
            )

        elif ten_thuat_toan == "Gray-level Slicing":
            # Lấy giá trị a và b từ slider đôi
            a, b = self.ui.lay_gia_tri_slider_doi()
            # Lấy trạng thái checkbox "Giữ nguyên nền"
            giu_nen = self.ui.lay_giu_nen()
            self.img_processed = thuat_toan.bien_doi_gray_level_slicing(
                self.img_original, a, b, giu_nen
            )

        else:
            messagebox.showerror("Lỗi", f"Thuật toán không hợp lệ: {ten_thuat_toan}")
            return

        # Cập nhật 4 ô hiển thị trên giao diện
        self.render_plots()

    # =========================================================
    # 4. VẼ LẠI 4 Ô MATPLOTLIB
    # =========================================================

    def render_plots(self):
        """
        Xóa nội dung cũ và vẽ lại toàn bộ 4 ô hiển thị:
        
        [0,0] Ảnh gốc (grayscale)
        [0,1] Ảnh kết quả
        [1,0] Histogram ảnh gốc
        [1,1] Histogram ảnh kết quả
        
        Cập nhật canvas Tkinter để hiển thị lên màn hình.
        """
        axes = self.ui.axes
        canvas = self.ui.canvas

        # --- Xóa nội dung cũ của cả 4 ô ---
        for ax in axes.ravel():
            ax.clear()

        # --- Ô [0,0]: Ảnh gốc ---
        axes[0, 0].imshow(self.img_original, cmap='gray', vmin=0, vmax=255)
        axes[0, 0].set_title("Original Image", fontsize=11, fontweight='bold', color="#2c3e50")
        axes[0, 0].axis('off')  # Ẩn trục toạ độ

        # --- Ô [0,1]: Ảnh kết quả ---
        axes[0, 1].imshow(self.img_processed, cmap='gray', vmin=0, vmax=255)
        # Tên thuật toán hiện tại
        ten_thuat_toan = self.ui.lay_thuat_toan()
        axes[0, 1].set_title(
            f"Processed Image  [{ten_thuat_toan}]",
            fontsize=11, fontweight='bold', color="#27ae60"
        )
        axes[0, 1].axis('off')

        # --- Ô [1,0]: Histogram ảnh gốc ---
        axes[1, 0].hist(
            self.img_original.ravel(),  # Làm phẳng mảng 2D thành 1D
            bins=256,
            range=(0, 256),
            color="#3498db",
            alpha=0.8
        )
        axes[1, 0].set_title("Original Histogram", fontsize=11, fontweight='bold', color="#2c3e50")
        axes[1, 0].set_xlabel("Cường độ pixel (0–255)", fontsize=8)
        axes[1, 0].set_ylabel("Số lượng pixel", fontsize=8)
        axes[1, 0].set_xlim([0, 256])
        axes[1, 0].tick_params(labelsize=7)

        # --- Ô [1,1]: Histogram ảnh kết quả ---
        axes[1, 1].hist(
            self.img_processed.ravel(),
            bins=256,
            range=(0, 256),
            color="#27ae60",
            alpha=0.8
        )
        axes[1, 1].set_title("Processed Histogram", fontsize=11, fontweight='bold', color="#27ae60")
        axes[1, 1].set_xlabel("Cường độ pixel (0–255)", fontsize=8)
        axes[1, 1].set_ylabel("Số lượng pixel", fontsize=8)
        axes[1, 1].set_xlim([0, 256])
        axes[1, 1].tick_params(labelsize=7)

        # --- Cập nhật canvas để hiển thị ---
        canvas.draw()

    # =========================================================
    # 5. LƯU ẢNH KẾT QUẢ
    # =========================================================

    def save_image_event(self):
        """
        Mở hộp thoại lưu file và ghi ảnh kết quả ra đĩa bằng OpenCV.
        
        Nếu chưa xử lý ảnh: hiện cảnh báo.
        Nếu lưu thành công: thông báo thành công.
        Nếu lưu thất bại: thông báo lỗi.
        """
        # Kiểm tra đã có ảnh kết quả chưa
        if self.img_processed is None:
            messagebox.showwarning(
                "Thông báo",
                "Chưa có ảnh kết quả để lưu!\nVui lòng chọn ảnh và áp dụng thuật toán trước."
            )
            return

        # Mở hộp thoại lưu file
        duong_dan_luu = filedialog.asksaveasfilename(
            title="Lưu ảnh kết quả",
            defaultextension=".png",
            filetypes=[
                ("PNG", "*.png"),
                ("JPEG", "*.jpg"),
                ("JPEG", "*.jpeg"),
                ("Tất cả tệp", "*.*")
            ]
        )

        # Người dùng bấm Cancel => không làm gì
        if not duong_dan_luu:
            return

        # Lưu ảnh — dùng imencode + ghi bytes để hỗ trợ đường dẫn tiếng Việt/Unicode
        try:
            duoi_file = duong_dan_luu.lower().split(".")[-1]
            ext = "." + duoi_file if duoi_file in ("png", "jpg", "jpeg") else ".png"
            ket_qua, buffer = cv2.imencode(ext, self.img_processed)
            if ket_qua:
                with open(duong_dan_luu, "wb") as f:
                    f.write(buffer.tobytes())
        except Exception:
            ket_qua = False

        if ket_qua:
            messagebox.showinfo(
                "Thành công",
                f"Lưu ảnh thành công!\n{duong_dan_luu}"
            )
        else:
            messagebox.showerror(
                "Lỗi",
                "Lưu ảnh thất bại!\nVui lòng kiểm tra đường dẫn và quyền ghi file."
            )


# =========================================================
# KHỐI THỰC THI CHÍNH
# =========================================================

if __name__ == "__main__":
    # Tạo cửa sổ Tkinter gốc
    root = tk.Tk()
    
    # Khởi tạo ứng dụng (Controller)
    app = ImageProcessingApp(root)
    
    # Bắt đầu vòng lặp sự kiện Tkinter
    root.mainloop()