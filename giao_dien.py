"""
giao_dien.py
============
Module chứa toàn bộ giao diện người dùng.
File này CHỈ xây dựng giao diện, KHÔNG chứa thuật toán xử lý ảnh.
Tất cả logic xử lý được ủy quyền cho main.py thông qua callback.
"""

import tkinter as tk
from tkinter import ttk

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class GiaoDien:
    """
    Lớp quản lý toàn bộ giao diện đồ họa của ứng dụng.
    Thiết kế theo mô hình View thuần túy — không xử lý ảnh.
    """

    def __init__(self, root, xu_ly_chon_anh, xu_ly_bien_doi, xu_ly_luu_anh):
        self.root = root
        self.xu_ly_chon_anh  = xu_ly_chon_anh
        self.xu_ly_bien_doi  = xu_ly_bien_doi
        self.xu_ly_luu_anh   = xu_ly_luu_anh

        # --- Thiết lập cửa sổ chính ---
        self.root.title("CÔNG CỤ BIẾN ĐỔI MỨC XÁM CƠ BẢN")
        self.root.geometry("1400x800")
        self.root.resizable(True, True)
        self.root.configure(bg="#f0f0f0")

        # --- Biến trạng thái giao diện ---
        self.ten_file_var    = tk.StringVar(value="Chưa chọn ảnh")
        self.thuat_toan_var  = tk.StringVar(value="Âm bản")

        # Slider đơn (Gamma, Phân ngưỡng)
        self.slider_val      = tk.DoubleVar(value=1.0)
        self.slider_label_var = tk.StringVar(value="")

        # Slider đôi — dùng cho Contrast Stretching & Gray-level Slicing
        self.slider_low_val  = tk.DoubleVar(value=50.0)
        self.slider_high_val = tk.DoubleVar(value=200.0)

        # Checkbox "Giữ nguyên nền" cho Gray-level Slicing
        self.giu_nen_var     = tk.BooleanVar(value=False)

        self._tao_control_panel()
        self._tao_khu_vuc_hien_thi()

    # =========================================================
    # PHẦN 1: CONTROL PANEL
    # =========================================================

    def _tao_control_panel(self):
        self.frame_control = tk.Frame(
            self.root, bg="#2c3e50", width=230, padx=12, pady=15
        )
        self.frame_control.pack(side=tk.LEFT, fill=tk.Y)
        self.frame_control.pack_propagate(False)

        # Tiêu đề
        tk.Label(
            self.frame_control, text="⚙ ĐIỀU KHIỂN",
            bg="#2c3e50", fg="#ecf0f1", font=("Arial", 12, "bold")
        ).pack(pady=(0, 15))

        # Nút chọn ảnh
        tk.Button(
            self.frame_control, text="📂  Chọn ảnh đầu vào",
            command=self.xu_ly_chon_anh,
            bg="#27ae60", fg="white", font=("Arial", 10, "bold"),
            relief=tk.FLAT, cursor="hand2", padx=8, pady=6
        ).pack(fill=tk.X, pady=(0, 6))

        # Nhãn tên file
        tk.Label(
            self.frame_control, textvariable=self.ten_file_var,
            bg="#34495e", fg="#bdc3c7", font=("Arial", 8),
            wraplength=200, justify=tk.CENTER, padx=4, pady=4
        ).pack(fill=tk.X, pady=(0, 14))

        # Nhãn chọn thuật toán
        tk.Label(
            self.frame_control, text="Chọn thuật toán:",
            bg="#2c3e50", fg="#ecf0f1", font=("Arial", 10)
        ).pack(anchor=tk.W, pady=(0, 4))

        # Combobox — 6 thuật toán
        self.combo_thuat_toan = ttk.Combobox(
            self.frame_control,
            textvariable=self.thuat_toan_var,
            values=[
                "Âm bản",
                "Log",
                "Gamma",
                "Phân ngưỡng",
                "Contrast Stretching",
                "Gray-level Slicing",
            ],
            state="readonly", font=("Arial", 10), width=20
        )
        self.combo_thuat_toan.pack(fill=tk.X, pady=(0, 8))
        self.combo_thuat_toan.bind("<<ComboboxSelected>>", self._khi_doi_thuat_toan)

        # ---- Khung giải thích tác dụng của thuật toán ----
        self.frame_giai_thich = tk.Frame(self.frame_control, bg="#34495e", relief=tk.GROOVE, bd=1)
        self.frame_giai_thich.pack(fill=tk.BOTH, expand=False, pady=(0, 14))

        tk.Label(
            self.frame_giai_thich, text="💡 Tác dụng:",
            bg="#34495e", fg="#f39c12", font=("Arial", 9, "bold")
        ).pack(anchor=tk.W, padx=6, pady=(4, 2))

        self.lbl_giai_thich = tk.Label(
            self.frame_giai_thich, text="",
            bg="#34495e", fg="#ecf0f1", font=("Arial", 8),
            wraplength=200, justify=tk.LEFT, padx=6
        )
        self.lbl_giai_thich.pack(anchor=tk.NW, fill=tk.BOTH, expand=True, pady=(0, 6))

        # ---- Frame slider ĐƠN (Gamma / Phân ngưỡng) ----
        self.frame_slider = tk.Frame(self.frame_control, bg="#2c3e50")
        tk.Label(
            self.frame_slider, textvariable=self.slider_label_var,
            bg="#2c3e50", fg="#f39c12", font=("Arial", 10, "bold")
        ).pack(anchor=tk.W, pady=(0, 2))
        self.slider = tk.Scale(
            self.frame_slider, variable=self.slider_val,
            orient=tk.HORIZONTAL, from_=0.1, to=5.0, resolution=0.1,
            length=200, bg="#2c3e50", fg="#ecf0f1",
            troughcolor="#7f8c8d", highlightthickness=0,
            command=self._khi_keo_slider
        )
        self.slider.pack(fill=tk.X)

        # ---- Frame slider ĐÔI (Contrast Stretching / Gray-level Slicing) ----
        self.frame_slider_doi = tk.Frame(self.frame_control, bg="#2c3e50")

        # Slider Low
        tk.Label(
            self.frame_slider_doi, text="Ngưỡng thấp (r_min / Low):",
            bg="#2c3e50", fg="#f39c12", font=("Arial", 9, "bold")
        ).pack(anchor=tk.W, pady=(0, 2))
        self.lbl_low = tk.Label(
            self.frame_slider_doi, text="50",
            bg="#2c3e50", fg="#ecf0f1", font=("Arial", 9)
        )
        self.lbl_low.pack(anchor=tk.E)
        self.slider_low = tk.Scale(
            self.frame_slider_doi, variable=self.slider_low_val,
            orient=tk.HORIZONTAL, from_=0, to=254, resolution=1,
            length=200, bg="#2c3e50", fg="#ecf0f1",
            troughcolor="#2980b9", highlightthickness=0,
            command=self._khi_keo_slider_doi
        )
        self.slider_low.pack(fill=tk.X)

        # Slider High
        tk.Label(
            self.frame_slider_doi, text="Ngưỡng cao (r_max / High):",
            bg="#2c3e50", fg="#f39c12", font=("Arial", 9, "bold")
        ).pack(anchor=tk.W, pady=(6, 2))
        self.lbl_high = tk.Label(
            self.frame_slider_doi, text="200",
            bg="#2c3e50", fg="#ecf0f1", font=("Arial", 9)
        )
        self.lbl_high.pack(anchor=tk.E)
        self.slider_high = tk.Scale(
            self.frame_slider_doi, variable=self.slider_high_val,
            orient=tk.HORIZONTAL, from_=1, to=255, resolution=1,
            length=200, bg="#2c3e50", fg="#ecf0f1",
            troughcolor="#e74c3c", highlightthickness=0,
            command=self._khi_keo_slider_doi
        )
        self.slider_high.pack(fill=tk.X)

        # Checkbox "Giữ nguyên nền" — chỉ hiện khi Gray-level Slicing
        self.frame_checkbox = tk.Frame(self.frame_control, bg="#2c3e50")
        self.chk_giu_nen = tk.Checkbutton(
            self.frame_checkbox,
            text="Giữ nguyên nền",
            variable=self.giu_nen_var,
            command=self.xu_ly_bien_doi,
            bg="#2c3e50", fg="#ecf0f1",
            selectcolor="#34495e",
            activebackground="#2c3e50",
            activeforeground="#ecf0f1",
            font=("Arial", 9)
        )
        self.chk_giu_nen.pack(anchor=tk.W, pady=(6, 0))

        # Đường kẻ phân cách
        tk.Frame(self.frame_control, bg="#7f8c8d", height=1).pack(fill=tk.X, pady=12)

        # Nút lưu ảnh
        tk.Button(
            self.frame_control, text="💾  Lưu ảnh kết quả",
            command=self.xu_ly_luu_anh,
            bg="#2980b9", fg="white", font=("Arial", 10, "bold"),
            relief=tk.FLAT, cursor="hand2", padx=8, pady=6
        ).pack(fill=tk.X)

        # Trạng thái ban đầu: ẩn hết slider
        self.an_slider()
        self.an_slider_doi()
        self.an_checkbox()

    # =========================================================
    # PHẦN 2: KHU VỰC HIỂN THỊ
    # =========================================================

    def _tao_khu_vuc_hien_thi(self):
        self.frame_hien_thi = tk.Frame(self.root, bg="#ecf0f1")
        self.frame_hien_thi.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6, pady=6)

        self.fig, self.axes = plt.subplots(2, 2, figsize=(12, 7))
        self.fig.patch.set_facecolor("#ecf0f1")
        self.fig.subplots_adjust(hspace=0.35, wspace=0.25)

        self.axes[0, 0].set_title("Original Image",       fontsize=11, fontweight='bold', color="#2c3e50")
        self.axes[0, 1].set_title("Processed Image",      fontsize=11, fontweight='bold', color="#2c3e50")
        self.axes[1, 0].set_title("Original Histogram",   fontsize=11, fontweight='bold', color="#2c3e50")
        self.axes[1, 1].set_title("Processed Histogram",  fontsize=11, fontweight='bold', color="#2c3e50")

        for ax in self.axes.ravel():
            ax.axis('off')
            ax.set_facecolor("#dfe6e9")

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.frame_hien_thi)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    # =========================================================
    # PHẦN 3: XỬ LÝ SỰ KIỆN
    # =========================================================

    def _khi_doi_thuat_toan(self, event=None):
        ten = self.thuat_toan_var.get()

        # Ẩn hết trước
        self.an_slider()
        self.an_slider_doi()
        self.an_checkbox()

        # Cập nhật giải thích tác dụng
        self._cap_nhat_giai_thich(ten)

        if ten == "Gamma":
            self.cap_nhat_slider(from_=0.1, to=5.0, resolution=0.1,
                                 gia_tri_mac_dinh=1.0, nhan="Gamma")
            self.hien_slider()

        elif ten == "Phân ngưỡng":
            self.cap_nhat_slider(from_=0, to=255, resolution=1,
                                 gia_tri_mac_dinh=128, nhan="Ngưỡng")
            self.hien_slider()

        elif ten == "Contrast Stretching":
            self.slider_low_val.set(50)
            self.slider_high_val.set(200)
            self.lbl_low.config(text="50")
            self.lbl_high.config(text="200")
            self.hien_slider_doi()

        elif ten == "Gray-level Slicing":
            self.slider_low_val.set(100)
            self.slider_high_val.set(180)
            self.lbl_low.config(text="100")
            self.lbl_high.config(text="180")
            self.hien_slider_doi()
            self.hien_checkbox()

        # Âm bản / Log: không slider nào

        self.xu_ly_bien_doi()

    def _khi_keo_slider(self, gia_tri):
        """Slider đơn — Gamma / Phân ngưỡng."""
        ten = self.thuat_toan_var.get()
        if ten == "Gamma":
            self.slider_label_var.set(f"Gamma: {float(gia_tri):.1f}")
        elif ten == "Phân ngưỡng":
            self.slider_label_var.set(f"Ngưỡng: {int(float(gia_tri))}")
        self.xu_ly_bien_doi()

    def _khi_keo_slider_doi(self, gia_tri=None):
        """Slider đôi — Contrast Stretching / Gray-level Slicing."""
        low  = int(self.slider_low_val.get())
        high = int(self.slider_high_val.get())

        # Đảm bảo low < high
        if low >= high:
            low = high - 1
            self.slider_low_val.set(low)

        self.lbl_low.config(text=str(low))
        self.lbl_high.config(text=str(high))
        self.xu_ly_bien_doi()

    # =========================================================
    # PHẦN 4: TIỆN ÍCH ẨN/HIỆN & LẤY GIÁ TRỊ
    # =========================================================

    def _cap_nhat_giai_thich(self, ten_thuat_toan):
        """Cập nhật text giải thích tác dụng của thuật toán được chọn."""
        cac_giai_thich = {
            "Âm bản": 
                "Đảo ngược cường độ sáng (s = 255 - r).\n"
                "Vùng sáng → tối, vùng tối → sáng.\n"
                "Làm nổi bật chi tiết trong vùng tối.",
            
            "Log": 
                "Nén dải động, làm sáng vùng tối.\n"
                "Kéo giãn các giá trị cường độ thấp.\n"
                "Thích hợp cho ảnh có dải động lớn.",
            
            "Gamma": 
                "Hiệu chỉnh độ sáng (Power-Law).\n"
                "γ < 1: Làm sáng (kéo giãn vùng tối)\n"
                "γ > 1: Làm tối (nén vùng sáng)",
            
            "Phân ngưỡng": 
                "Chuyển ảnh xám → ảnh nhị phân.\n"
                "Pixel > ngưỡng = 255 (trắng)\n"
                "Pixel ≤ ngưỡng = 0 (đen)",
            
            "Contrast Stretching": 
                "Kéo giãn độ tương phản.\n"
                "Nâng cao chi tiết trong dải [r_min, r_max].\n"
                "Làm ảnh bị kém tương phản rõ hơn.",
            
            "Gray-level Slicing": 
                "Làm nổi bật một dải mức xám cụ thể.\n"
                "Pixel trong [a, b] → trắng (255)\n"
                "Ngoài dải → đen hoặc giữ nguyên.",
        }
        
        text = cac_giai_thich.get(ten_thuat_toan, "")
        self.lbl_giai_thich.config(text=text)

    def hien_slider(self):
        self.frame_slider.pack(fill=tk.X, pady=(0, 8))

    def an_slider(self):
        self.frame_slider.pack_forget()

    def hien_slider_doi(self):
        self.frame_slider_doi.pack(fill=tk.X, pady=(0, 8))

    def an_slider_doi(self):
        self.frame_slider_doi.pack_forget()

    def hien_checkbox(self):
        self.frame_checkbox.pack(fill=tk.X)

    def an_checkbox(self):
        self.frame_checkbox.pack_forget()

    def cap_nhat_slider(self, from_, to, resolution, gia_tri_mac_dinh, nhan):
        self.slider.config(from_=from_, to=to, resolution=resolution)
        self.slider_val.set(gia_tri_mac_dinh)
        if nhan == "Gamma":
            self.slider_label_var.set(f"Gamma: {gia_tri_mac_dinh:.1f}")
        else:
            self.slider_label_var.set(f"Ngưỡng: {int(gia_tri_mac_dinh)}")

    def cap_nhat_ten_file(self, ten_file):
        self.ten_file_var.set(ten_file)

    def lay_thuat_toan(self):
        return self.thuat_toan_var.get()

    def lay_gia_tri_slider(self):
        return self.slider_val.get()

    def lay_gia_tri_slider_doi(self):
        """Trả về (low, high) của slider đôi dưới dạng int."""
        low  = int(self.slider_low_val.get())
        high = int(self.slider_high_val.get())
        if low >= high:
            high = low + 1
        return low, high

    def lay_giu_nen(self):
        """Trả về trạng thái checkbox Giữ nguyên nền."""
        return self.giu_nen_var.get()