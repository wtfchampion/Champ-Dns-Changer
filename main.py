import sys
import os
import json
import subprocess
import ctypes
import time
import webbrowser

# تلاش برای وارد کردن psutil برای مانیتورینگ دقیق شبکه
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QComboBox, 
                             QLineEdit, QFrame, QMessageBox, QDialog, QCheckBox, 
                             QScrollArea, QGridLayout, QRadioButton, QButtonGroup, QSpinBox)
from PyQt5.QtCore import Qt, QTimer, QPointF, pyqtSignal, QThread, QRect, QPoint
from PyQt5.QtGui import (QFont, QCursor, QPainter, QPen, QColor, QPainterPath, 
                         QIcon, QLinearGradient, QBrush)

# ==========================================
# تنظیمات حالت پورتابل
# ================================
# ==========
PORTABLE_MODE = True 

# ==========================================
# دیکشنری زبان‌ها
# ==========================================
LANG = {
    "en": {
        "title": "Champ Dns POW",
        "category": "Select Category:",
        "adapter": "Select Network Adapter:",
        "dns": "Select DNS Server:",
        "test_btn": "Test DNS Servers",
        "monitor_btn": "Traffic Monitoring",
        "status_inactive": "Status: Inactive",
        "status_connecting": "Applying to adapter...",
        "status_active": "Active:",
        "status_disconnecting": "Resetting to DHCP...",
        "status_error": "Error applying DNS",
        "connect": "Connect",
        "disconnect": "Disconnect (Default)",
        "add_dns": "+ Add Custom DNS",
        "delete_dns": "Delete Selected",
        "settings": "⚙ Settings",
        "dev": "Developer ▾",
        "footer": "© Champion Studio",
        "add_title": "Add New DNS",
        "name_ph": "Name (e.g. MyDNS)",
        "dns1_ph": "Primary DNS (e.g. 8.8.8.8)",
        "dns2_ph": "Secondary DNS (Optional)",
        "cat_ph": "Select an existing one or Type a NEW Category!",
        "add_btn": "Add to List",
        "cancel": "Cancel",
        "test_title": "DNS Ping Test",
        "duration": "Duration (sec):",
        "start_test": "Start Test",
        "stop_test": "Stop Test",
        "monitor_title": "Live Network Traffic",
        "dl": "DL",
        "ul": "UL",
        "set_title": "Settings",
        "language": "Language:",
        "del_cat": "Delete Category:",
        "save": "Save",
        "err_admin": "Cannot change DNS. Ensure adapter is active.",
        "msg_added": "New DNS added successfully.",
        "msg_del_def": "Cannot delete default items.",
        "msg_sure": "Are you sure you want to delete",
        "sec": "sec",
        "ping": "Ping",
        "avg": "Avg",
        "global_avg": "Global Average Ping:",
        "view_mode": "View Mode:",
        "separate": "Separate Graphs",
        "combined": "Combined Graph",
        "admin_warn": "⚠️ Not running as Administrator! DNS changes will fail.",
        "zoom_hint": "Tip: Drag sliders on Bottom (Time) & Left (Ping) to zoom | Drag center to pan | Right-Click to reset"
    },
    "fa": {
        "title": "چمپ دی‌ان‌اس",
        "category": "انتخاب دسته‌بندی:",
        "adapter": "انتخاب آداپتور شبکه:",
        "dns": "انتخاب سرور DNS:",
        "test_btn": "تست پینگ دی‌ان‌اس‌ها",
        "monitor_btn": "مانیتورینگ ترافیک",
        "status_inactive": "وضعیت: غیرفعال",
        "status_connecting": "در حال اعمال تغییرات...",
        "status_active": "فعال:",
        "status_disconnecting": "در حال بازنشانی...",
        "status_error": "خطا در اعمال دی‌ان‌اس",
        "connect": "اتصال",
        "disconnect": "قطع اتصال (پیش‌فرض)",
        "add_dns": "+ افزودن دی‌ان‌اس",
        "delete_dns": "حذف مورد انتخاب شده",
        "settings": "⚙ تنظیمات",
        "dev": "سازنده ▾",
        "footer": "© چمپیون استودیو",
        "add_title": "افزودن دی‌ان‌اس جدید",
        "name_ph": "نام (مثلا: MyDNS)",
        "dns1_ph": "دی‌ان‌اس اولیه (مثلا: 8.8.8.8)",
        "dns2_ph": "دی‌ان‌اس ثانویه (اختیاری)",
        "cat_ph": "انتخاب کنید یا نام دسته‌بندی جدیدتان را تایپ کنید!",
        "add_btn": "افزودن به لیست",
        "cancel": "لغو",
        "test_title": "تست پایداری دی‌ان‌اس‌ها",
        "duration": "مدت زمان (ثانیه):",
        "start_test": "شروع تست",
        "stop_test": "توقف تست",
        "monitor_title": "ترافیک زنده شبکه",
        "dl": "دانلود",
        "ul": "آپلود",
        "set_title": "تنظیمات",
        "language": "زبان (Language):",
        "del_cat": "حذف دسته‌بندی:",
        "save": "ذخیره",
        "err_admin": "امکان تغییر وجود ندارد. بررسی کنید آداپتور فعال باشد.",
        "msg_added": "دی‌ان‌اس جدید با موفقیت اضافه شد.",
        "msg_del_def": "امکان حذف موارد پیش‌فرض وجود ندارد.",
        "msg_sure": "آیا از حذف اطمینان دارید:",
        "sec": "ثانیه",
        "ping": "پینگ",
        "avg": "میانگین",
        "global_avg": "میانگین کل پینگ‌ها:",
        "view_mode": "حالت نمایش:",
        "separate": "گراف‌های مجزا",
        "combined": "گراف ترکیبی (یکپارچه)",
        "admin_warn": "⚠️ برنامه با دسترسی Administrator اجرا نشده است! (تغییر DNS اعمال نخواهد شد)",
        "zoom_hint": "راهنما: دستگیره‌های پایین (زمان) و چپ (پینگ) را بکشید | وسط را بگیرید تا جابجا شوید | راست‌کلیک: ریست"
    }
}

# ==========================================
# تنظیمات رنگ و استایل مدرن
# ==========================================
NEON_GREEN = "#39FF14"
NEON_BLUE = "#00F0FF"
DARK_BG = "#1A1A1D"       
DARK_SEC = "#222226"      
BORDER_COLOR = "#333338"  

STYLESHEET = f"""
QMainWindow, QDialog {{
    background-color: {DARK_BG};
    color: #E2E2E9;
}}
QLabel {{
    color: #E2E2E9;
    font-family: "Segoe UI", Arial, sans-serif;
}}
QFrame#PanelFrame, QFrame#GraphContainer {{
    background-color: {DARK_SEC};
    border: 1px solid {BORDER_COLOR};
    border-radius: 8px;
}}
QComboBox, QLineEdit, QSpinBox {{
    background-color: {DARK_BG};
    color: #FFFFFF;
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
}}
QComboBox:hover, QLineEdit:focus, QSpinBox:focus {{
    border: 1px solid {NEON_GREEN};
}}
QComboBox::drop-down, QSpinBox::up-button, QSpinBox::down-button {{ border: none; }}
QComboBox QAbstractItemView {{
    background-color: {DARK_BG};
    color: #FFFFFF;
    selection-background-color: {NEON_GREEN};
    selection-color: #000000;
}}
QPushButton {{
    font-family: "Segoe UI", Arial, sans-serif;
    border-radius: 6px;
    font-size: 12px;
    font-weight: bold;
    padding: 8px;
}}
QPushButton#ToolBtn {{
    background-color: {DARK_SEC};
    color: #FFFFFF;
    border: 1px solid {BORDER_COLOR};
}}
QPushButton#ToolBtn:hover {{
    background-color: #2A2A2F;
    border: 1px solid {NEON_GREEN};
}}
QPushButton#ConnectBtn {{
    background-color: {NEON_GREEN};
    color: #000000;
}}
QPushButton#ConnectBtn:hover {{ background-color: #32CD32; }}
QPushButton#ConnectBtn:disabled {{ background-color: #333; color: #777; }}
QPushButton#DisconnectBtn {{
    background-color: #CF142B;
    color: #FFFFFF;
}}
QPushButton#DisconnectBtn:hover {{ background-color: #A00F21; }}
QPushButton#DisconnectBtn:disabled {{ background-color: #333; color: #777; }}
QPushButton#AddBtn {{
    background-color: transparent;
    color: {NEON_GREEN};
    border: 1px solid {NEON_GREEN};
}}
QPushButton#AddBtn:hover {{ background-color: rgba(57, 255, 20, 0.1); }}
QPushButton#DeleteBtn {{
    background-color: transparent;
    color: #FF5555;
    border: none;
}}
QPushButton#DeleteBtn:hover {{ color: #FF1111; text-decoration: underline; }}
QPushButton#TopBtn {{
    background-color: transparent;
    color: {NEON_GREEN};
}}
QPushButton#TopBtn:hover {{ color: #FFFFFF; }}
QMessageBox {{ background-color: {DARK_SEC}; }}
QMessageBox QLabel {{ color: #FFFFFF; }}
QMessageBox QPushButton {{
    background-color: {DARK_BG}; color: {NEON_GREEN}; border: 1px solid {NEON_GREEN}; min-width: 70px;
}}
QMessageBox QPushButton:hover {{ background-color: rgba(57, 255, 20, 0.1); }}
QCheckBox {{ color: white; }}
QCheckBox::indicator {{ width: 16px; height: 16px; background-color: {DARK_BG}; border: 1px solid {BORDER_COLOR}; border-radius: 3px; }}
QCheckBox::indicator:checked {{ background-color: {NEON_GREEN}; }}
QScrollBar:vertical {{ border: none; background: {DARK_BG}; width: 8px; }}
QScrollBar::handle:vertical {{ background: {BORDER_COLOR}; border-radius: 4px; }}
QScrollBar::handle:vertical:hover {{ background: {NEON_GREEN}; }}

QDialog {{
    background-color: {DARK_BG};
}}

QScrollArea {{
    background-color: transparent;
}}

QScrollArea QWidget {{
    background-color: transparent;
}}
"""

# ==========================================
# تابع بررسی ادمین بودن
# ==========================================
def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

# ==========================================
# دیالوگ‌ها
# ==========================================
class AddDnsDialog(QDialog):
    def __init__(self, categories, current_lang, parent=None):
        super().__init__(parent)
        self.setWindowIcon(QIcon("logo.ico"))
        self.setAttribute(Qt.WA_QuitOnClose, False)
        self.lang = current_lang
        self.texts = LANG[self.lang]
        self.setWindowTitle(self.texts["add_title"])
        self.setFixedSize(320, 280)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText(self.texts["name_ph"])
        self.dns1_input = QLineEdit()
        self.dns1_input.setPlaceholderText(self.texts["dns1_ph"])
        self.dns2_input = QLineEdit()
        self.dns2_input.setPlaceholderText(self.texts["dns2_ph"])
        
        self.cat_combo = QComboBox()
        self.cat_combo.setEditable(True)
        self.cat_combo.addItems(categories)
        self.cat_combo.setPlaceholderText(self.texts["cat_ph"])
        
        layout.addWidget(QLabel("Name:"))
        layout.addWidget(self.name_input)
        layout.addWidget(QLabel("DNS 1:"))
        layout.addWidget(self.dns1_input)
        layout.addWidget(QLabel("DNS 2:"))
        layout.addWidget(self.dns2_input)
        layout.addWidget(QLabel("Category:"))
        layout.addWidget(self.cat_combo)
        
        btn_layout = QHBoxLayout()
        add_btn = QPushButton(self.texts["add_btn"])
        add_btn.setObjectName("AddBtn")
        add_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton(self.texts["cancel"])
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(add_btn)
        layout.addLayout(btn_layout)

    def get_data(self):
        return {
            "name": self.name_input.text().strip(),
            "dns1": self.dns1_input.text().strip(),
            "dns2": self.dns2_input.text().strip(),
            "cat": self.cat_combo.currentText().strip() or "Default"
        }

class SettingsDialog(QDialog):
    def __init__(self, categories, current_lang, parent=None):
        super().__init__(parent)
        self.setWindowIcon(QIcon("logo.ico"))
        self.setAttribute(Qt.WA_QuitOnClose, False)
        self.lang = current_lang
        self.texts = LANG[self.lang]
        self.setWindowTitle(self.texts["set_title"])
        self.setFixedSize(300, 200)
        self.deleted_cat = None
        self.selected_lang = current_lang
        
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel(self.texts["language"]))
        self.lang_combo = QComboBox()
        self.lang_combo.addItem("English", "en")
        self.lang_combo.addItem("فارسی", "fa")
        self.lang_combo.setCurrentIndex(0 if current_lang == 'en' else 1)
        layout.addWidget(self.lang_combo)
        layout.addSpacing(10)
        layout.addWidget(QLabel(self.texts["del_cat"]))
        
        self.cat_combo = QComboBox()
        cats = [c for c in categories if c != "Default"]
        if cats:
            self.cat_combo.addItems(cats)
        else:
            self.cat_combo.addItem("No custom categories")
            self.cat_combo.setEnabled(False)
        
        del_btn = QPushButton("🗑")
        del_btn.setFixedSize(30, 30)
        del_btn.setStyleSheet("background-color: #CF142B; color: white;")
        del_btn.clicked.connect(self.do_delete)
        
        h_lay = QHBoxLayout()
        h_lay.addWidget(self.cat_combo)
        h_lay.addWidget(del_btn)
        layout.addLayout(h_lay)
        layout.addStretch()
        
        save_btn = QPushButton(self.texts["save"])
        save_btn.setObjectName("ConnectBtn")
        save_btn.clicked.connect(self.accept_settings)
        layout.addWidget(save_btn)

    def do_delete(self):
        if self.cat_combo.isEnabled():
            self.deleted_cat = self.cat_combo.currentText()
            self.cat_combo.removeItem(self.cat_combo.currentIndex())
            if self.cat_combo.count() == 0:
                self.cat_combo.setEnabled(False)

    def accept_settings(self):
        self.selected_lang = self.lang_combo.currentData()
        self.accept()

# ==========================================
# مانیتورینگ ترافیک
# ==========================================
class LiveSpeedGraph(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(200)
        self.max_points = 40
        self.dl_hist = [0.0] * self.max_points
        self.ul_hist = [0.0] * self.max_points
        self.cur_dl = "0 KB/s"
        self.cur_ul = "0 KB/s"
        self.lang_dict = LANG['en']

    def set_lang(self, lang_dict):
        self.lang_dict = lang_dict

    def add_data(self, dl, ul):
        self.dl_hist.pop(0); self.dl_hist.append(dl)
        self.ul_hist.pop(0); self.ul_hist.append(ul)
        self.cur_dl = self.format_speed(dl)
        self.cur_ul = self.format_speed(ul)
        self.update()

    def format_speed(self, bps):
        if bps >= 1024 * 1024: return f"{bps / (1024 * 1024):.1f} MB/s"
        elif bps >= 1024: return f"{bps / 1024:.1f} KB/s"
        else: return f"{bps:.0f} B/s"

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(DARK_SEC))
        painter.drawRoundedRect(0, 0, w, h, 8, 8)
        
        max_val = max(max(self.dl_hist), max(self.ul_hist), 1024)
        m_x, m_y = 10, 20
        cw, ch = w - m_x*2, h - m_y*2
        
        def get_pt(idx, val):
            return QPointF(m_x + (idx / (self.max_points - 1)) * cw, (h - m_y) - (val / max_val) * ch)

        dl_path = QPainterPath(get_pt(0, self.dl_hist[0]))
        for i in range(1, self.max_points): dl_path.lineTo(get_pt(i, self.dl_hist[i]))
        painter.setPen(QPen(QColor(NEON_GREEN), 2))
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(dl_path)

        ul_path = QPainterPath(get_pt(0, self.ul_hist[0]))
        for i in range(1, self.max_points): ul_path.lineTo(get_pt(i, self.ul_hist[i]))
        painter.setPen(QPen(QColor(NEON_BLUE), 2))
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(ul_path)

        painter.setPen(QColor("#FFF"))
        painter.setFont(QFont("Segoe UI", 9))
        painter.setBrush(QColor(NEON_GREEN))
        painter.drawEllipse(15, 10, 8, 8)
        painter.drawText(30, 19, f"{self.lang_dict['dl']}: {self.cur_dl}")
        
        painter.setBrush(QColor(NEON_BLUE))
        painter.drawEllipse(130, 10, 8, 8)
        painter.drawText(145, 19, f"{self.lang_dict['ul']}: {self.cur_ul}")

class TrafficMonitorDialog(QDialog):
    def __init__(self, main_app, current_lang, parent=None):
        super().__init__(parent)
        self.setWindowIcon(QIcon("logo.ico"))
        self.setAttribute(Qt.WA_QuitOnClose, False)
        self.main_app = main_app
        self.lang = current_lang
        self.texts = LANG[self.lang]
        self.setWindowTitle(self.texts["monitor_title"])
        self.setFixedSize(400, 250)
        
        layout = QVBoxLayout(self)
        self.speed_graph = LiveSpeedGraph()
        self.speed_graph.set_lang(self.texts)
        layout.addWidget(self.speed_graph)
        
        self.last_bytes_sent = 0
        self.last_bytes_recv = 0
        self.last_time = time.time()
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_traffic)
        self.timer.start(1000)

    def update_traffic(self):
        if not PSUTIL_AVAILABLE: return
        adp = self.main_app.combo_adp.currentData()
        if not adp: return
        
        try:
            stats = psutil.net_io_counters(pernic=True)
            if adp in stats:
                st = stats[adp]
                sent, recv = st.bytes_sent, st.bytes_recv
                now = time.time()
                el = now - self.last_time if now - self.last_time > 0 else 1.0
                
                if self.last_bytes_sent > 0:
                    dl = max(0, recv - self.last_bytes_recv) / el
                    ul = max(0, sent - self.last_bytes_sent) / el
                    self.speed_graph.add_data(dl, ul)
                    
                self.last_bytes_sent, self.last_bytes_recv = sent, recv
                self.last_time = now
        except: pass

# ==========================================
# کلاس پایه گراف‌های زوم‌دار و داینامیک
# ==========================================
class ZoomableGraphBase(QFrame):
    """کلاس پایه برای هندل کردن اسلایدرهای استایل ادیتور ویدیو"""
    def __init__(self, duration=10):
        super().__init__()
        self.setObjectName("GraphContainer")
        self.setMouseTracking(True)
        self.duration = duration
        
        # حاشیه‌ها
        self.m_x = 45
        self.m_y = 35 # فضای بیشتر برای اسلایدر پایین
        self.m_top = 25

        # متغیرهای اسلایدر (از 0.0 تا 1.0)
        self.x_start = 0.0
        self.x_end = 1.0
        self.y_start = 0.0 # پایین ترین نقطه (مقدار پینگ کم)
        self.y_end = 1.0   # بالاترین نقطه (مقدار پینگ زیاد)
        
        self.active_handle = None
        self.last_mouse_pos = None

    def get_slider_rects(self):
        w, h = self.width(), self.height()
        cw = w - self.m_x - 15
        ch = h - self.m_y - self.m_top

        # محدوده تایم‌لاین پایین (محور X)
        x_track = QRect(self.m_x, h - 15, cw, 6)
        x_body = QRect(self.m_x + int(self.x_start * cw), h - 15, max(1, int((self.x_end - self.x_start) * cw)), 6)
        hx_s = QRect(self.m_x + int(self.x_start * cw) - 6, h - 18, 12, 12)
        hx_e = QRect(self.m_x + int(self.x_end * cw) - 6, h - 18, 12, 12)

        # محدوده تایم‌لاین چپ (محور Y)
        y_track = QRect(8, self.m_top, 6, ch)
        y_body = QRect(8, self.m_top + int((1.0 - self.y_end) * ch), 6, max(1, int((self.y_end - self.y_start) * ch)))
        hy_e = QRect(5, self.m_top + int((1.0 - self.y_end) * ch) - 6, 12, 12)   # دستگیره بالا (Max Ping)
        hy_s = QRect(5, self.m_top + int((1.0 - self.y_start) * ch) - 6, 12, 12) # دستگیره پایین (Min Ping)

        return x_track, x_body, hx_s, hx_e, y_track, y_body, hy_s, hy_e

    def mousePressEvent(self, event):
        pos = event.pos()
        if event.button() == Qt.RightButton:
            # ریست کردن زوم
            self.x_start, self.x_end = 0.0, 1.0
            self.y_start, self.y_end = 0.0, 1.0
            self.update()
            return

        x_track, x_body, hx_s, hx_e, y_track, y_body, hy_s, hy_e = self.get_slider_rects()
        self.last_mouse_pos = pos

        # تشخیص کلیک روی کدوم دستگیره یا بدنه
        if hx_s.contains(pos): self.active_handle = 'xs'
        elif hx_e.contains(pos): self.active_handle = 'xe'
        elif x_body.contains(pos): self.active_handle = 'x_pan'
        elif hy_s.contains(pos): self.active_handle = 'ys'
        elif hy_e.contains(pos): self.active_handle = 'ye'
        elif y_body.contains(pos): self.active_handle = 'y_pan'
        else: self.active_handle = None

    def mouseMoveEvent(self, event):
        if not self.active_handle: return
        pos = event.pos()
        dx = pos.x() - self.last_mouse_pos.x()
        dy = pos.y() - self.last_mouse_pos.y()
        self.last_mouse_pos = pos

        w, h = self.width(), self.height()
        cw = max(1, w - self.m_x - 15)
        ch = max(1, h - self.m_y - self.m_top)

        dx_norm = dx / cw
        dy_norm = -dy / ch # محور Y معکوس است

        min_gap = 0.02

        if self.active_handle == 'xs':
            self.x_start = max(0.0, min(self.x_end - min_gap, self.x_start + dx_norm))
        elif self.active_handle == 'xe':
            self.x_end = min(1.0, max(self.x_start + min_gap, self.x_end + dx_norm))
        elif self.active_handle == 'x_pan':
            span = self.x_end - self.x_start
            if dx_norm > 0 and self.x_end + dx_norm <= 1.0:
                self.x_start += dx_norm
                self.x_end += dx_norm
            elif dx_norm < 0 and self.x_start + dx_norm >= 0.0:
                self.x_start += dx_norm
                self.x_end += dx_norm
                
        elif self.active_handle == 'ys':
            self.y_start = max(0.0, min(self.y_end - min_gap, self.y_start + dy_norm))
        elif self.active_handle == 'ye':
            self.y_end = min(1.0, max(self.y_start + min_gap, self.y_end + dy_norm))
        elif self.active_handle == 'y_pan':
            span = self.y_end - self.y_start
            if dy_norm > 0 and self.y_end + dy_norm <= 1.0:
                self.y_start += dy_norm
                self.y_end += dy_norm
            elif dy_norm < 0 and self.y_start + dy_norm >= 0.0:
                self.y_start += dy_norm
                self.y_end += dy_norm

        self.update()

    def mouseReleaseEvent(self, event):
        self.active_handle = None

    def draw_sliders(self, painter):
        x_track, x_body, hx_s, hx_e, y_track, y_body, hy_s, hy_e = self.get_slider_rects()
        
        # رسم Track ها
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#333333"))
        painter.drawRoundedRect(x_track, 3, 3)
        painter.drawRoundedRect(y_track, 3, 3)

        # رسم Body (بخش انتخاب شده)
        painter.setBrush(QColor(57, 255, 20, 80)) # نئون شفاف
        painter.drawRoundedRect(x_body, 3, 3)
        painter.drawRoundedRect(y_body, 3, 3)

        # رسم Handle ها
        painter.setBrush(QColor(NEON_GREEN))
        painter.drawRoundedRect(hx_s, 4, 4)
        painter.drawRoundedRect(hx_e, 4, 4)
        painter.setBrush(QColor(NEON_BLUE)) # رنگ متفاوت برای محور Y
        painter.drawRoundedRect(hy_s, 4, 4)
        painter.drawRoundedRect(hy_e, 4, 4)

    def get_raw_data_bounds(self):
        """مینیمم و ماکزیمم کل دیتا برای محاسبات زوم"""
        return 0, 10, 0, 100

    def get_view_bounds(self):
        """بازگرداندن محدوده‌ای که باید روی صفحه رسم شود بر اساس اسلایدرها"""
        r_t_min, r_t_max, r_p_min, r_p_max = self.get_raw_data_bounds()
        
        t_span = max(r_t_max - r_t_min, 0.001)
        p_span = max(r_p_max - r_p_min, 0.001)

        t_min = r_t_min + self.x_start * t_span
        t_max = r_t_min + self.x_end * t_span
        p_min = r_p_min + self.y_start * p_span
        p_max = r_p_min + self.y_end * p_span

        return t_min, t_max, p_min, p_max

# ==========================================
# تست پینگ (گراف‌ها)
# ==========================================
class PingWorker(QThread):
    result_signal = pyqtSignal(str, float, float)
    finished_signal = pyqtSignal()

    def __init__(self, dns_dict, duration):
        super().__init__()
        self.dns_dict = dns_dict
        self.duration = duration
        self.running = True
        self.start_time = None

    def run(self):
        self.start_time = time.time()
        while self.running and (time.time() - self.start_time) < self.duration:
            loop_start = time.time()
            for name, ip in self.dns_dict.items():
                if not self.running: break
                ping_val = self.do_ping(ip)
                elapsed_time = time.time() - self.start_time
                self.result_signal.emit(name, ping_val, elapsed_time)

            elapsed = time.time() - loop_start
            if elapsed < 1.0 and self.running:
                time.sleep(1.0 - elapsed)
        self.finished_signal.emit()

    def do_ping(self, ip):
        try:
            sinfo = subprocess.STARTUPINFO()
            sinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            output = subprocess.check_output(f"ping -n 1 -w 1000 {ip}", shell=True, text=True, startupinfo=sinfo)
            if "time=" in output:
                time_str = output.split("time=")[1].split("ms")[0]
                return float(time_str)
        except: pass
        return 1000.0

class SingleDnsGraph(ZoomableGraphBase):
    def __init__(self, name, ip, color, lang_dict, duration=10):
        super().__init__(duration)
        self.setMinimumHeight(180)
        self.name = name
        self.ip = ip
        self.color = color
        self.lang = lang_dict
        self.data = []  
        self.m_top = 60

    def add_data(self, ping, t):
        self.data.append((t, ping))
        min_allowed = max(0.0, t - self.duration)
        self.data = [(tt, pp) for (tt, pp) in self.data if tt >= min_allowed]
        self.update()

    def get_raw_data_bounds(self):
        if not self.data: return 0, self.duration, 0, 100
        pings = [p for (_, p) in self.data]
        times = [t for (t, _) in self.data]
        t_max = max(times)
        t_min = max(0.0, t_max - self.duration)
        
        valid_pings = [p for (t, p) in self.data if t >= t_min]
        if not valid_pings: valid_pings = [0]
        
        p_min = min(valid_pings)
        p_max = max(valid_pings)
        if p_max <= p_min: p_max = p_min + 10
        if p_min > 0: p_min = max(0, p_min - (p_max - p_min) * 0.1)
        p_max = p_max + (p_max - p_min) * 0.1
        
        return t_min, t_max, p_min, p_max

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        painter.setPen(QPen(QColor(BORDER_COLOR), 1))
        painter.setBrush(QColor(DARK_SEC))
        painter.drawRoundedRect(0, 0, w, h, 8, 8)

        # متن‌ها
        painter.setPen(QColor(self.color))
        painter.setFont(QFont("Segoe UI", 11, QFont.Bold))
        painter.drawText(20, 25, self.name)
        painter.setFont(QFont("Segoe UI", 8))
        painter.setPen(QColor("#AAAAAA"))
        painter.drawText(20, 45, self.ip)

        if not self.data: return

        pings = [p for (_, p) in self.data]
        avg = sum(pings) / len(pings)
        last = pings[-1]

        painter.setPen(QColor(self.color))
        painter.setFont(QFont("Segoe UI", 9, QFont.Bold))
        painter.drawText(w - 140, 25, f"{self.lang['ping']}: {last:.1f} ms")
        painter.drawText(w - 140, 45, f"{self.lang['avg']}: {avg:.1f} ms")

        # گرفتن بازه نمایش بر اساس اسلایدرها
        t_min, t_max, p_min, p_max = self.get_view_bounds()
        
        cw, ch = w - self.m_x - 15, h - self.m_y - self.m_top

        # رسم خطوط گرید و مقادیر محور Y
        painter.setPen(QColor("#888"))
        painter.setFont(QFont("Segoe UI", 7))
        for i in range(5):
            val_frac = i / 4.0
            y_val = p_min + val_frac * (p_max - p_min)
            y_pos = (h - self.m_y) - val_frac * ch
            
            painter.setPen(QPen(QColor("#333333"), 1, Qt.DashLine))
            painter.drawLine(self.m_x, int(y_pos), w - 15, int(y_pos))
            
            painter.setPen(QColor("#AAAAAA"))
            text_val = f"{y_val:.1f}" if y_val < 10 else f"{int(y_val)}"
            painter.drawText(self.m_x - 25, int(y_pos + 4), text_val)

        # جلوگیری از کشیده شدن نمودار بیرون از باکس
        painter.setClipRect(self.m_x, self.m_top, cw, ch)

        def get_pt(t, val):
            x = self.m_x + (t - t_min) / max((t_max - t_min), 0.001) * cw
            y = (h - self.m_y) - (val - p_min) / max((p_max - p_min), 0.001) * ch
            return QPointF(x, y)

        path = QPainterPath()
        fill_path = QPainterPath()
        
        # فیلتر داده‌های قابل نمایش جهت بهینه سازی
        visible_data = [(t, p) for t, p in self.data if t_min - 1 <= t <= t_max + 1]
        
        if visible_data:
            first_pt = get_pt(visible_data[0][0], visible_data[0][1])
            path.moveTo(first_pt)
            fill_path.moveTo(first_pt.x(), h - self.m_y)
            fill_path.lineTo(first_pt)
            
            last_pt = first_pt
            for t, p in visible_data:
                pt = get_pt(t, p)
                path.lineTo(pt)
                fill_path.lineTo(pt)
                last_pt = pt
                
            fill_path.lineTo(last_pt.x(), h - self.m_y)
            fill_path.closeSubpath()

            gradColor = QColor(self.color)
            gradColor.setAlpha(60)
            transColor = QColor(self.color)
            transColor.setAlpha(5)
            gradient = QLinearGradient(0, self.m_top, 0, h - self.m_y)
            gradient.setColorAt(0.0, gradColor)
            gradient.setColorAt(1.0, transColor)
            
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(gradient))
            painter.drawPath(fill_path)

            painter.setPen(QPen(QColor(self.color), 2))
            painter.setBrush(Qt.NoBrush)
            painter.drawPath(path)

        painter.setClipping(False)
        self.draw_sliders(painter)

class CombinedDnsGraph(ZoomableGraphBase):
    def __init__(self, dns_info, lang_dict, duration=10):
        super().__init__(duration)
        self.setMinimumHeight(350)
        self.lang = lang_dict
        self.dns_data = dns_info 
        self.m_top = 35

    def add_data(self, name, ping, t):
        if name in self.dns_data:
            self.dns_data[name]["data"].append((t, ping))
            min_allowed = max(0.0, t - self.duration)
            self.dns_data[name]["data"] = [(tt, pp) for (tt, pp) in self.dns_data[name]["data"] if tt >= min_allowed]
            self.update()

    def set_visibility(self, name, is_visible):
        if name in self.dns_data:
            self.dns_data[name]["visible"] = is_visible
            self.update()

    def get_raw_data_bounds(self):
        all_pings = []
        all_times = []
        for d in self.dns_data.values():
            if d["visible"] and d["data"]:
                all_times.extend([t for (t, _) in d["data"]])
                
        if not all_times: return 0, self.duration, 0, 100
        
        t_max = max(all_times)
        t_min = max(0.0, t_max - self.duration)
        
        for d in self.dns_data.values():
            if d["visible"]:
                valid = [p for (t, p) in d["data"] if t >= t_min]
                all_pings.extend(valid)
                
        if not all_pings: all_pings = [0]
        
        p_min = min(all_pings)
        p_max = max(all_pings)
        if p_max <= p_min: p_max = p_min + 10
        if p_min > 0: p_min = max(0, p_min - (p_max - p_min) * 0.1)
        p_max = p_max + (p_max - p_min) * 0.1
        
        return t_min, t_max, p_min, p_max

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        painter.setPen(QPen(QColor(BORDER_COLOR), 1))
        painter.setBrush(QColor(DARK_SEC))
        painter.drawRoundedRect(0, 0, w, h, 8, 8)

        # راهنمای زوم در بالا
        painter.setPen(QColor("#777777"))
        painter.setFont(QFont("Segoe UI", 8))
        painter.drawText(QRect(0, 5, w, 20), Qt.AlignCenter, self.lang["zoom_hint"])

        t_min, t_max, p_min, p_max = self.get_view_bounds()
        cw, ch = w - self.m_x - 15, h - self.m_y - self.m_top

        # خطوط شبکه و اعداد Y
        painter.setFont(QFont("Segoe UI", 7))
        for i in range(5):
            val_frac = i / 4.0
            y_val = p_min + val_frac * (p_max - p_min)
            y_pos = (h - self.m_y) - val_frac * ch
            
            painter.setPen(QPen(QColor("#333333"), 1, Qt.DashLine))
            painter.drawLine(self.m_x, int(y_pos), w - 15, int(y_pos))
            
            painter.setPen(QColor("#AAAAAA"))
            text_val = f"{y_val:.1f}" if y_val < 10 else f"{int(y_val)}"
            painter.drawText(self.m_x - 25, int(y_pos + 4), text_val)

        painter.setClipRect(self.m_x, self.m_top, cw, ch)

        def get_pt(t, val):
            x = self.m_x + (t - t_min) / max((t_max - t_min), 0.001) * cw
            y = (h - self.m_y) - (val - p_min) / max((p_max - p_min), 0.001) * ch
            return QPointF(x, y)

        # رسم نمودارها
        for name, info in self.dns_data.items():
            if not info["visible"] or not info["data"]:
                continue
            
            visible_data = [(t, p) for t, p in info["data"] if t_min - 1 <= t <= t_max + 1]
            if not visible_data: continue

            path = QPainterPath()
            path.moveTo(get_pt(visible_data[0][0], visible_data[0][1]))
            
            for t, p in visible_data:
                path.lineTo(get_pt(t, p))

            painter.setPen(QPen(QColor(info["color"]), 2))
            painter.setBrush(Qt.NoBrush)
            painter.drawPath(path)

        painter.setClipping(False)
        self.draw_sliders(painter)

        # رسم میانگین مجزا برای هر دی‌ان‌اس (Legend Box)
        legend_y = self.m_top + 10
        legend_x = w - 160
        painter.setFont(QFont("Segoe UI", 9, QFont.Bold))
        for name, info in self.dns_data.items():
            if info["visible"] and info["data"]:
                # محاسبه میانگین بر اساس دیتاهای نمایان در بازه زمانی
                valid_pings = [p for t, p in info["data"] if t_min <= t <= t_max]
                if not valid_pings: valid_pings = [p for _, p in info["data"]] # اگر تو بازه نبود کلش
                
                avg = sum(valid_pings) / len(valid_pings)
                last = info["data"][-1][1]
                
                painter.setPen(QColor(info["color"]))
                text = f"{name}: {avg:.1f} ms"
                painter.drawText(legend_x, legend_y, text)
                legend_y += 18


class PingTestDialog(QDialog):
    def __init__(self, categories, current_cat, current_lang, parent=None):
        super().__init__(parent)
        self.setWindowIcon(QIcon("logo.ico"))
        self.setAttribute(Qt.WA_QuitOnClose, False)
        self.texts = LANG[current_lang]
        self.setWindowTitle(self.texts["test_title"])
        self.setFixedSize(700, 600) 
        self.categories = categories
        self.current_cat = current_cat
        self.ping_worker = None
        self.graphs = {}
        self.combined_graph = None
        self.colors = ["#39FF14", "#00F0FF", "#FF00FF", "#FFFF00", "#FF5555", "#FFA500", "#00FF7F", "#FFFFFF"]
        
        self.latest_pings = {}

        main_layout = QHBoxLayout(self)
        
        left_panel = QFrame()
        left_panel.setFixedWidth(200)
        l_lay = QVBoxLayout(left_panel)
        
        l_lay.addWidget(QLabel(f"Category: {current_cat}"))
        
        scroll_chk = QScrollArea()
        scroll_chk.setWidgetResizable(True)
        scroll_chk.setStyleSheet("border: 1px solid #333338; border-radius: 5px;")
        chk_container = QWidget()
        self.chk_layout = QVBoxLayout(chk_container)
        
        if current_cat in categories:
            for dns_name in categories[current_cat].keys():
                chk = QCheckBox(dns_name)
                chk.setChecked(True)
                chk.stateChanged.connect(self.on_dns_selection_changed)
                self.chk_layout.addWidget(chk)
        self.chk_layout.addStretch()
        scroll_chk.setWidget(chk_container)
        l_lay.addWidget(scroll_chk)
        
        l_lay.addWidget(QLabel(self.texts["duration"]))
        self.spin_dur = QSpinBox()
        self.spin_dur.setRange(5, 3600)
        self.spin_dur.setValue(10)
        self.spin_dur.setSuffix(f" {self.texts['sec']}")
        l_lay.addWidget(self.spin_dur)

        l_lay.addWidget(QLabel(self.texts["view_mode"]))
        self.combo_view = QComboBox()
        self.combo_view.addItem(self.texts["separate"], "separate")
        self.combo_view.addItem(self.texts["combined"], "combined")
        self.combo_view.setCurrentIndex(1) 
        l_lay.addWidget(self.combo_view)
        
        self.btn_start = QPushButton(self.texts["start_test"])
        self.btn_start.setObjectName("ConnectBtn")
        self.btn_start.clicked.connect(self.toggle_test)
        l_lay.addWidget(self.btn_start)
        
        right_panel = QFrame()
        right_lay = QVBoxLayout(right_panel)
        right_lay.setContentsMargins(0, 0, 0, 0)
        
        scroll_right = QScrollArea()
        scroll_right.setWidgetResizable(True)
        scroll_right.setStyleSheet("border: none;")
        self.graphs_container = QWidget()
        self.graphs_layout = QVBoxLayout(self.graphs_container)
        self.graphs_layout.setAlignment(Qt.AlignTop)
        scroll_right.setWidget(self.graphs_container)
        right_lay.addWidget(scroll_right)
        
        avg_frame = QFrame()
        avg_frame.setStyleSheet("background-color: #222226; border-radius: 8px; border: 1px solid #333338;")
        avg_lay = QHBoxLayout(avg_frame)
        self.lbl_global_avg = QLabel(f"{self.texts['global_avg']} 0.0 ms")
        self.lbl_global_avg.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.lbl_global_avg.setStyleSheet(f"color: {NEON_BLUE};")
        self.lbl_global_avg.setAlignment(Qt.AlignCenter)
        avg_lay.addWidget(self.lbl_global_avg)
        right_lay.addWidget(avg_frame)
        
        main_layout.addWidget(left_panel)
        main_layout.addWidget(right_panel)

    def on_dns_selection_changed(self):
        self.recalc_global_average()

    def clear_right_panel(self):
        for i in reversed(range(self.graphs_layout.count())): 
            w = self.graphs_layout.itemAt(i).widget()
            if w: w.deleteLater()
            else:
                lay = self.graphs_layout.itemAt(i).layout()
                if lay:
                    while lay.count():
                        item = lay.takeAt(0)
                        if item.widget(): item.widget().deleteLater()
                    self.graphs_layout.removeItem(lay)

    def toggle_test(self):
        if self.ping_worker and self.ping_worker.isRunning():
            self.ping_worker.running = False
            self.btn_start.setText(self.texts["start_test"])
            self.btn_start.setStyleSheet("")
            self.combo_view.setEnabled(True)
            self.spin_dur.setEnabled(True)
            return
            
        to_test = {}
        for i in range(self.chk_layout.count()):
            w = self.chk_layout.itemAt(i).widget()
            if isinstance(w, QCheckBox) and w.isChecked():
                name = w.text()
                to_test[name] = self.categories[self.current_cat][name][0]
                
        if not to_test: return
        
        self.clear_right_panel()
        self.graphs.clear()
        self.latest_pings.clear()
        self.combined_graph = None
        self.combo_view.setEnabled(False)
        self.spin_dur.setEnabled(False)

        dur = self.spin_dur.value()
        view_mode = self.combo_view.currentData()

        if view_mode == "separate":
            for i, (name, ip) in enumerate(to_test.items()):
                color = self.colors[i % len(self.colors)]
                graph_widget = SingleDnsGraph(name, ip, color, self.texts, duration=dur)
                self.graphs_layout.addWidget(graph_widget)
                self.graphs[name] = graph_widget
                self.latest_pings[name] = 0.0
        else:
            dns_info = {}
            for i, (name, ip) in enumerate(to_test.items()):
                dns_info[name] = {
                    "color": self.colors[i % len(self.colors)],
                    "data": [],
                    "visible": True
                }
                self.latest_pings[name] = 0.0
                
            self.combined_graph = CombinedDnsGraph(dns_info, self.texts, duration=dur)
            self.graphs_layout.addWidget(self.combined_graph)
            
            toggle_panel = QFrame()
            toggle_panel.setStyleSheet("background-color: #222226; border-radius: 8px;")
            toggle_lay = QGridLayout(toggle_panel)
            
            row, col = 0, 0
            for name, info in dns_info.items():
                chk = QCheckBox(name)
                chk.setChecked(True)
                chk.setStyleSheet(f"color: {info['color']}; font-weight: bold;")
                chk.stateChanged.connect(lambda state, n=name: self.on_combined_dns_toggled(n, state == Qt.Checked))
                toggle_lay.addWidget(chk, row, col)
                col += 1
                if col > 2:
                    col = 0
                    row += 1
            
            self.graphs_layout.addWidget(toggle_panel)

        self.graphs_layout.addStretch()

        self.btn_start.setText(self.texts["stop_test"])
        self.btn_start.setStyleSheet("background-color: #CF142B; color:white;")
        
        self.ping_worker = PingWorker(to_test, dur)
        self.ping_worker.result_signal.connect(self.update_graph_data)
        self.ping_worker.finished_signal.connect(self.on_ping_finish)
        self.ping_worker.start()

    def on_combined_dns_toggled(self, name, is_visible):
        if self.combined_graph:
            self.combined_graph.set_visibility(name, is_visible)
            self.recalc_global_average()

    def recalc_global_average(self):
        active_pings = []
        
        view_mode = self.combo_view.currentData()
        if view_mode == "combined" and self.combined_graph:
            for name, info in self.combined_graph.dns_data.items():
                if info["visible"] and name in self.latest_pings and self.latest_pings[name] > 0:
                    active_pings.append(self.latest_pings[name])
        else:
            for i in range(self.chk_layout.count()):
                w = self.chk_layout.itemAt(i).widget()
                if isinstance(w, QCheckBox) and w.isChecked():
                    name = w.text()
                    if name in self.latest_pings and self.latest_pings[name] > 0:
                        active_pings.append(self.latest_pings[name])

        if active_pings:
            avg = sum(active_pings) / len(active_pings)
            self.lbl_global_avg.setText(f"{self.texts['global_avg']} {avg:.1f} ms")
        else:
            self.lbl_global_avg.setText(f"{self.texts['global_avg']} 0.0 ms")

    def update_graph_data(self, name, ping_val, elapsed):
        self.latest_pings[name] = ping_val
        
        if self.combined_graph:
            self.combined_graph.add_data(name, ping_val, elapsed)
        elif name in self.graphs:
            self.graphs[name].add_data(ping_val, elapsed)
            
        self.recalc_global_average()

    def on_ping_finish(self):
        self.btn_start.setText(self.texts["start_test"])
        self.btn_start.setStyleSheet("")
        self.combo_view.setEnabled(True)
        self.spin_dur.setEnabled(True)

# ==========================================
# پنجره اصلی برنامه
# ==========================================
class MainApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowIcon(QIcon("logo.ico"))
        
        if PORTABLE_MODE:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            self.data_file = os.path.join(base_dir, "dns_data.json")
        else:
            app_data_path = os.path.join(os.getenv('APPDATA'), 'ChampDnsPOW')
            os.makedirs(app_data_path, exist_ok=True)
            self.data_file = os.path.join(app_data_path, "dns_data.json")

        self.default_categories = {
            "Default": {
                # International DNS
                "Google": ["8.8.8.8", "8.8.4.4"],
                "Cloudflare": ["1.1.1.1", "1.0.0.1"],
                "OpenDNS": ["208.67.222.222", "208.67.220.220"],
                "Quad9": ["9.9.9.9", "149.112.112.112"],
                "AdGuard DNS": ["94.140.14.14", "94.140.15.15"],
                "Comodo Secure DNS": ["8.26.56.26", "8.20.247.20"],
                # Iranian DNS
                "Shecan (Ir)": ["178.22.122.100", "185.51.200.2"],
                "Electro (Ir)": ["78.157.42.100", "78.157.42.101"],
                "403 Online": ["10.202.10.202", "10.202.10.102"],
                "Radar Game": ["10.202.10.10", "10.202.10.11"],
                "Begzar (Ir)": ["185.55.226.26", "185.55.225.25"],
                "Host Iran": ["185.143.233.10", "185.143.234.10"],
                "Iran Server": ["185.116.161.25", "185.116.162.25"],
                "Pishgaman (Ir)": ["5.200.200.200", "5.200.200.201"],
                "Pars Online (Ir)": ["91.99.101.20", "91.99.101.21"],
                "Mizbanfa (Ir)": ["185.143.233.5", "185.143.234.5"],
                # Gaming DNS
                "Cloudflare Gaming": ["1.1.1.1", "1.0.0.1"],
                "Google Gaming": ["8.8.8.8", "8.8.4.4"],
                "Level3": ["4.2.2.1", "4.2.2.2"],
                "Verisign": ["64.6.64.6", "64.6.65.6"],
                # Privacy DNS
                "ControlD": ["76.76.2.0", "76.76.10.0"],
                "CleanBrowsing": ["185.228.168.9", "185.228.169.9"],
                "NextDNS": ["45.90.28.0", "45.90.30.0"]
            }
        }
        
        self.app_data = self.load_data()
        loaded_categories = self.app_data.get("categories", {})
        
        # -------------------------------------------------------------
        # ادغام هوشمند دی‌ان‌اس‌های پیش‌فرضِ جدید کد با اطلاعات ذخیره‌شده کاربر
        # -------------------------------------------------------------
        self.categories = {cat: items.copy() for cat, items in self.default_categories.items()}
        for cat, dns_dict in loaded_categories.items():
            if cat not in self.categories:
                # این دسته‌بندی کاملاً شخصی و توسط خود کاربر ساخته شده است
                self.categories[cat] = dns_dict
            else:
                # برای دسته‌بندی‌های مشترک (مانند "Default")، دی‌ان‌اس‌های جدید هاردکدشده در برنامه را ارجحیت می‌دهیم.
                # اما دی‌ان‌اس‌های شخصی که خود کاربر به دسته‌بندی "Default" اضافه کرده بود را حفظ می‌کنیم.
                for dns_name, ips in dns_dict.items():
                    if dns_name not in self.default_categories[cat]:
                        self.categories[cat][dns_name] = ips
        # -------------------------------------------------------------

        self.lang = self.app_data.get("language", "en")
        self.last_cat = self.app_data.get("last_category", "Default")
        self.last_dns = self.app_data.get("last_dns", "Google")
        self.last_int = self.app_data.get("last_adapter", "Wi-Fi")
        
        self.texts = LANG[self.lang]
        
        self.init_ui()
        self.update_texts()
        self.load_categories()
        self.get_adapters()

    def init_ui(self):
        self.setWindowTitle(self.texts["title"])
        self.setFixedSize(400, 500) 
        
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        l_layout = QVBoxLayout(main_widget)
        l_layout.setContentsMargins(25, 20, 25, 20)
        l_layout.setSpacing(12)
        
        self.admin_warning = QLabel(self.texts["admin_warn"])
        self.admin_warning.setStyleSheet("color: white; font-weight: bold; background-color: #CF142B; padding: 6px; border-radius: 5px;")
        self.admin_warning.setAlignment(Qt.AlignCenter)
        self.admin_warning.setVisible(not is_admin())
        l_layout.addWidget(self.admin_warning)

        h_lay = QHBoxLayout()
        self.lbl_logo = QLabel("Champ Dns POW")
        self.lbl_logo.setStyleSheet(f"color: {NEON_GREEN}; font-size: 20px; font-weight: bold;")
        
        self.btn_set = QPushButton("⚙")
        self.btn_set.setObjectName("TopBtn")
        self.btn_set.setFixedSize(30, 30)
        self.btn_set.clicked.connect(self.open_settings)
        
        h_lay.addWidget(self.lbl_logo)
        h_lay.addStretch()
        h_lay.addWidget(self.btn_set)
        l_layout.addLayout(h_lay)
        
        g_lay = QGridLayout()
        g_lay.setSpacing(10)
        
        self.lbl_cat = QLabel()
        self.combo_cat = QComboBox()
        self.combo_cat.currentTextChanged.connect(self.on_cat_change)
        
        self.lbl_adp = QLabel()
        self.combo_adp = QComboBox()
        
        self.lbl_dns = QLabel()
        self.combo_dns = QComboBox()
        self.combo_dns.currentTextChanged.connect(self.on_dns_change)
        
        g_lay.addWidget(self.lbl_cat, 0, 0)
        g_lay.addWidget(self.combo_cat, 1, 0)
        g_lay.addWidget(self.lbl_adp, 0, 1)
        g_lay.addWidget(self.combo_adp, 1, 1)
        
        l_layout.addLayout(g_lay)
        l_layout.addWidget(self.lbl_dns)
        l_layout.addWidget(self.combo_dns)
        
        tool_lay = QHBoxLayout()
        self.btn_test = QPushButton()
        self.btn_test.setObjectName("ToolBtn")
        self.btn_test.clicked.connect(self.open_ping_test)
        
        self.btn_mon = QPushButton()
        self.btn_mon.setObjectName("ToolBtn")
        self.btn_mon.clicked.connect(self.open_traffic_monitor)
        
        dev_btn = QPushButton("👤 Developer")
        dev_btn.setObjectName("ToolBtn")
        dev_btn.clicked.connect(self.open_dev_links)

        tool_lay.addWidget(self.btn_test)
        tool_lay.addWidget(self.btn_mon)
        tool_lay.addWidget(dev_btn)
        l_layout.addLayout(tool_lay)
        
        status_frame = QFrame()
        status_frame.setObjectName("PanelFrame")
        s_layout = QVBoxLayout(status_frame)
        s_layout.setSpacing(8)
        
        self.lbl_status = QLabel()
        self.lbl_status.setAlignment(Qt.AlignCenter)
        self.lbl_status.setStyleSheet("color: #888; font-weight: bold;")
        s_layout.addWidget(self.lbl_status)
        
        self.lbl_ip = QLabel("- / -")
        self.lbl_ip.setAlignment(Qt.AlignCenter)
        self.lbl_ip.setStyleSheet("color: #778; font-size: 11px;")
        s_layout.addWidget(self.lbl_ip)
        
        btn_lay2 = QHBoxLayout()
        self.btn_conn = QPushButton()
        self.btn_conn.setObjectName("ConnectBtn")
        self.btn_conn.clicked.connect(self.connect_dns)
        
        self.btn_disc = QPushButton()
        self.btn_disc.setObjectName("DisconnectBtn")
        self.btn_disc.clicked.connect(self.disconnect_dns)
        
        btn_lay2.addWidget(self.btn_conn)
        btn_lay2.addWidget(self.btn_disc)
        s_layout.addLayout(btn_lay2)
        
        self.btn_add = QPushButton()
        self.btn_add.setObjectName("AddBtn")
        self.btn_add.clicked.connect(self.open_add_dialog)
        s_layout.addWidget(self.btn_add)
        
        self.btn_del = QPushButton()
        self.btn_del.setObjectName("DeleteBtn")
        self.btn_del.clicked.connect(self.delete_dns)
        s_layout.addWidget(self.btn_del, alignment=Qt.AlignCenter)
        
        l_layout.addWidget(status_frame)
        l_layout.addStretch()
        
        self.lbl_footer = QLabel()
        self.lbl_footer.setAlignment(Qt.AlignCenter)
        self.lbl_footer.setStyleSheet("color: #555; font-size: 10px;")
        l_layout.addWidget(self.lbl_footer)

    def update_texts(self):
        t = self.texts
        self.setWindowTitle(t["title"])
        self.lbl_cat.setText(t["category"])
        self.lbl_adp.setText(t["adapter"])
        self.lbl_dns.setText(t["dns"])
        self.btn_test.setText(t["test_btn"])
        self.btn_mon.setText(t["monitor_btn"])
        self.lbl_status.setText(t["status_inactive"])
        self.btn_conn.setText(t["connect"])
        self.btn_disc.setText(t["disconnect"])
        self.btn_add.setText(t["add_dns"])
        self.btn_del.setText(t["delete_dns"])
        self.lbl_footer.setText(t["footer"])
        self.admin_warning.setText(t["admin_warn"])

    def open_dev_links(self):
        msg = QMessageBox(self)
        msg.setWindowTitle("Developer")
        msg.setText("Choose a link:")
        gh = msg.addButton("GitHub", QMessageBox.ActionRole)
        tg = msg.addButton("Telegram", QMessageBox.ActionRole)
        ig = msg.addButton("Instagram", QMessageBox.ActionRole)
        msg.exec_()

        if msg.clickedButton() == gh: webbrowser.open("https://github.com/wtfchampion")
        elif msg.clickedButton() == tg: webbrowser.open("https://t.me/Champ_Studio")
        elif msg.clickedButton() == ig: webbrowser.open("https://instagram.com/wtf.champion")

    def open_ping_test(self):
        dialog = PingTestDialog(self.categories, self.combo_cat.currentText(), self.lang, self)
        dialog.show()

    def open_traffic_monitor(self):
        dialog = TrafficMonitorDialog(self, self.lang, self)
        dialog.show()

    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if "categories" not in data: data["categories"] = {}
                    if "Default" not in data["categories"]: 
                        data["categories"]["Default"] = self.default_categories["Default"]
                    return data
            except: pass
        return {}

    def save_data(self):
        data = {
            "categories": self.categories,
            "language": self.lang,
            "last_category": self.combo_cat.currentText(),
            "last_dns": self.combo_dns.currentText(),
            "last_adapter": self.combo_adp.currentData()
        }
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except: pass

    def load_categories(self):
        self.combo_cat.blockSignals(True)
        self.combo_cat.clear()
        self.combo_cat.addItems(self.categories.keys())
        self.combo_cat.blockSignals(False)
        
        if self.last_cat in self.categories:
            self.combo_cat.setCurrentText(self.last_cat)
        self.on_cat_change(self.combo_cat.currentText())

    def on_cat_change(self, cat):
        if not cat or cat not in self.categories: return
        self.combo_dns.blockSignals(True)
        self.combo_dns.clear()
        self.combo_dns.addItems(self.categories[cat].keys())
        self.combo_dns.blockSignals(False)
        
        if self.last_dns in self.categories[cat]:
            self.combo_dns.setCurrentText(self.last_dns)
        self.on_dns_change(self.combo_dns.currentText())

    def on_dns_change(self, dns_name):
        cat = self.combo_cat.currentText()
        if cat in self.categories and dns_name in self.categories[cat]:
            ips = self.categories[cat][dns_name]
            p = ips[0]
            s = ips[1] if len(ips)>1 and ips[1] else "-"
            self.lbl_ip.setText(f"{p} | {s}")
        self.save_data()

    def get_adapters(self):
        self.combo_adp.blockSignals(True)
        self.combo_adp.clear()
        try:
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            res = subprocess.check_output("netsh interface show interface", shell=True, text=True, startupinfo=startupinfo)
            for line in res.splitlines():
                if "Connected" in line or "Disconnected" in line:
                    parts = line.split("  ")
                    name = [p for p in parts if p.strip()][-1].strip()
                    self.combo_adp.addItem(name, userData=name)
        except:
            self.combo_adp.addItem("Wi-Fi", userData="Wi-Fi")
            self.combo_adp.addItem("Ethernet", userData="Ethernet")
            
        for i in range(self.combo_adp.count()):
            if self.combo_adp.itemData(i) == self.last_int:
                self.combo_adp.setCurrentIndex(i)
                break
        self.combo_adp.blockSignals(False)

    def open_add_dialog(self):
        d = AddDnsDialog(self.categories.keys(), self.lang, self)
        if d.exec_() == QDialog.Accepted:
            data = d.get_data()
            if not data["name"] or not data["dns1"]: return
            c = data["cat"]
            if c not in self.categories: self.categories[c] = {}
            self.categories[c][data["name"]] = [data["dns1"], data["dns2"]]
            self.save_data()
            self.load_categories()
            self.combo_cat.setCurrentText(c)
            self.combo_dns.setCurrentText(data["name"])
            QMessageBox.information(self, "OK", self.texts["msg_added"])

    def delete_dns(self):
        cat = self.combo_cat.currentText()
        dns = self.combo_dns.currentText()
        if cat == "Default":
            QMessageBox.warning(self, "Error", self.texts["msg_del_def"])
            return
        
        reply = QMessageBox.question(self, "Delete", f"{self.texts['msg_sure']} {dns}?", QMessageBox.Yes|QMessageBox.No)
        if reply == QMessageBox.Yes:
            del self.categories[cat][dns]
            self.save_data()
            self.load_categories()

    def open_settings(self):
        d = SettingsDialog(self.categories.keys(), self.lang, self)
        if d.exec_() == QDialog.Accepted:
            if d.deleted_cat and d.deleted_cat in self.categories:
                del self.categories[d.deleted_cat]
            if d.selected_lang != self.lang:
                self.lang = d.selected_lang
                self.texts = LANG[self.lang]
                self.update_texts()
                self.admin_warning.setVisible(not is_admin())
            self.save_data()
            self.load_categories()

    def run_ps_cmd(self, cmd):
        sinfo = subprocess.STARTUPINFO()
        sinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        try:
            full_cmd = f'powershell -Command "{cmd}"'
            subprocess.run(full_cmd, check=True, startupinfo=sinfo, shell=True)
            return True
        except: return False

    def connect_dns(self):
        if not is_admin():
            QMessageBox.critical(self, "Error", self.texts["err_admin"])
            return

        cat = self.combo_cat.currentText()
        name = self.combo_dns.currentText()
        adp = self.combo_adp.currentData()
        
        if not adp or cat not in self.categories or name not in self.categories[cat]: return
        
        ips = self.categories[cat][name]
        p = ips[0]
        s = ips[1] if len(ips)>1 and ips[1].strip() != "" else None
        
        self.lbl_status.setText(self.texts["status_connecting"])
        self.lbl_status.setStyleSheet("color: #FFC000;")
        QApplication.processEvents()
        
        if s: ps_command = f"Set-DnsClientServerAddress -InterfaceAlias '{adp}' -ServerAddresses {p},{s}"
        else: ps_command = f"Set-DnsClientServerAddress -InterfaceAlias '{adp}' -ServerAddresses {p}"

        if self.run_ps_cmd(ps_command):
            self.lbl_status.setText(f"{self.texts['status_active']} {name}")
            self.lbl_status.setStyleSheet(f"color: {NEON_GREEN}; font-weight:bold;")
            self.btn_conn.setEnabled(False)
            self.btn_disc.setEnabled(True)
        else:
            self.lbl_status.setText(self.texts["status_error"])
            self.lbl_status.setStyleSheet("color: #FF5555;")
            QMessageBox.critical(self, "Error", self.texts["err_admin"])

    def disconnect_dns(self):
        if not is_admin():
            QMessageBox.critical(self, "Error", self.texts["err_admin"])
            return

        adp = self.combo_adp.currentData()
        if not adp: return
        
        self.lbl_status.setText(self.texts["status_disconnecting"])
        QApplication.processEvents()
        
        ps_command = f"Set-DnsClientServerAddress -InterfaceAlias '{adp}' -ResetServerAddresses"
        
        if self.run_ps_cmd(ps_command):
            self.lbl_status.setText(self.texts["status_inactive"])
            self.lbl_status.setStyleSheet("color: #888; font-weight:bold;")
            self.btn_conn.setEnabled(True)
            self.btn_disc.setEnabled(False)
        else:
            self.lbl_status.setText(self.texts["status_error"])
            self.lbl_status.setStyleSheet("color: #FF5555;")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    app.setFont(QFont("Segoe UI", 9))
    win = MainApp()
    win.show()
    sys.exit(app.exec_())