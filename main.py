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

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QLineEdit, QFrame, QMessageBox,
    QDialog, QCheckBox, QScrollArea, QGridLayout, QSpinBox,
    QGraphicsDropShadowEffect
)
from PyQt6.QtCore import (
    Qt, QTimer, QPointF, pyqtSignal, QThread, QRect, QPoint, QEvent,
    QPropertyAnimation, QParallelAnimationGroup, QEasingCurve
)
from PyQt6.QtGui import (
    QFont, QPainter, QPen, QColor, QPainterPath,
    QIcon, QLinearGradient, QBrush
)

# ==========================================
# تنظیمات حالت پورتابل
# ==========================================
PORTABLE_MODE = True

# ==========================================
# دیکشنری زبان‌ها (بدون ایموجی روی دکمه‌ها)
# ==========================================
LANG = {
    "en": {
        "title": "Champ Dns POW",
        "category": "Category",
        "adapter": "Network Adapter",
        "dns": "DNS Server",
        "test_btn": "Ping Test",
        "monitor_btn": "Traffic Monitor",
        "dev_btn": "Developer",
        "status_inactive": "Status: Inactive",
        "status_connecting": "Applying to adapter...",
        "status_active": "Active:",
        "status_disconnecting": "Resetting to DHCP...",
        "status_error": "Error applying DNS",
        "connect": "Connect DNS",
        "disconnect": "Reset (DHCP)",
        "add_dns": "+ Add Custom DNS",
        "delete_dns": "Delete Selected DNS",
        "settings": "Settings",
        "dev": "Developer Links",
        "footer": "Champion Studio  •  PyQt6 Responsive Edition",
        "add_title": "Add Custom DNS",
        "name_lbl": "Profile Name",
        "dns1_lbl": "Primary DNS (IPv4)",
        "dns2_lbl": "Secondary DNS (Optional)",
        "cat_lbl": "Category",
        "name_ph": "e.g. Cloudflare Warp DNS",
        "dns1_ph": "e.g. 1.1.1.1",
        "dns2_ph": "e.g. 1.0.0.1",
        "cat_ph": "Select existing or type a new category...",
        "add_btn": "Save DNS",
        "cancel": "Cancel",
        "close": "Close",
        "test_title": "DNS Ping & Stability Analyzer",
        "duration": "Test Duration:",
        "start_test": "Start Test",
        "stop_test": "Stop Test",
        "monitor_title": "Live Network Traffic",
        "dl": "Download",
        "ul": "Upload",
        "set_title": "Preferences",
        "language": "Interface Language:",
        "del_cat": "Remove Custom Category:",
        "del_cat_btn": "Delete",
        "no_custom_cat": "No custom categories",
        "save": "Save Changes",
        "err_admin": "Cannot modify DNS adapter settings. Please run as Administrator and verify the adapter is enabled.",
        "msg_added": "Custom DNS profile added successfully.",
        "msg_del_def": "Default DNS entries cannot be deleted.",
        "msg_sure": "Are you sure you want to delete",
        "sec": "sec",
        "ping": "Ping",
        "avg": "Avg",
        "global_avg": "Global Average Ping:",
        "view_mode": "Graph Mode:",
        "separate": "Separate Cards",
        "combined": "Combined Overlay",
        "admin_warn": "Administrator privileges required — DNS changes will not apply without elevated access.",
        "zoom_hint": "Drag Bottom (Time) & Left (Ping) sliders to zoom • Drag selection to pan • Right-Click to reset"
    },
    "fa": {
        "title": "چمپ دی‌ان‌اس",
        "category": "دسته‌بندی",
        "adapter": "آداپتور شبکه",
        "dns": "سرور DNS",
        "test_btn": "تست پینگ",
        "monitor_btn": "مانیتور ترافیک",
        "dev_btn": "سازنده",
        "status_inactive": "وضعیت: غیرفعال",
        "status_connecting": "در حال اعمال تنظیمات...",
        "status_active": "فعال:",
        "status_disconnecting": "در حال بازگشت به حالت خودکار...",
        "status_error": "خطا در اعمال دی‌ان‌اس",
        "connect": "اتصال به DNS",
        "disconnect": "بازنشانی (DHCP)",
        "add_dns": "+ افزودن DNS سفارشی",
        "delete_dns": "حذف DNS انتخاب‌شده",
        "settings": "تنظیمات",
        "dev": "ارتباط با سازنده",
        "footer": "چمپیون استودیو  •  نسخه ریسپانسیو PyQt6",
        "add_title": "افزودن DNS جدید",
        "name_lbl": "نام پروفایل",
        "dns1_lbl": "دی‌ان‌اس اولیه (Primary)",
        "dns2_lbl": "دی‌ان‌اس ثانویه (اختیاری)",
        "cat_lbl": "دسته‌بندی",
        "name_ph": "مثلاً: شکن اختصاصی",
        "dns1_ph": "مثلاً: 178.22.122.100",
        "dns2_ph": "مثلاً: 185.51.200.2",
        "cat_ph": "انتخاب کنید یا نام دسته‌بندی جدید بنویسید...",
        "add_btn": "ذخیره DNS",
        "cancel": "لغو",
        "close": "بستن",
        "test_title": "تحلیلگر تست و پایداری پینگ DNS",
        "duration": "مدت زمان تست:",
        "start_test": "شروع تست",
        "stop_test": "توقف تست",
        "monitor_title": "مانیتورینگ زنده ترافیک شبکه",
        "dl": "دانلود",
        "ul": "آپلود",
        "set_title": "تنظیمات برنامه",
        "language": "زبان رابط کاربری:",
        "del_cat": "حذف دسته‌بندی سفارشی:",
        "del_cat_btn": "حذف",
        "no_custom_cat": "دسته‌بندی سفارشی وجود ندارد",
        "save": "ذخیره تغییرات",
        "err_admin": "امکان تغییر DNS وجود ندارد. برنامه را با دسترسی Administrator اجرا کرده و از فعال بودن آداپتور مطمئن شوید.",
        "msg_added": "دی‌ان‌اس جدید با موفقیت اضافه شد.",
        "msg_del_def": "حذف موارد پیش‌فرض امکان‌پذیر نیست.",
        "msg_sure": "آیا از حذف این مورد اطمینان دارید:",
        "sec": "ثانیه",
        "ping": "پینگ",
        "avg": "میانگین",
        "global_avg": "میانگین کلی پینگ:",
        "view_mode": "نوع نمایش نمودار:",
        "separate": "کارت‌های مجزا",
        "combined": "نمودار ترکیبی",
        "admin_warn": "برنامه با دسترسی Administrator اجرا نشده است — تغییر DNS انجام نخواهد شد.",
        "zoom_hint": "کشیدن دستگیره‌های پایین (زمان) و چپ (پینگ): زوم • کشیدن وسط: جابجایی • راست‌کلیک: بازنشانی"
    }
}

# ==========================================
# پالت رنگی و استایل مدرن تیره
# ==========================================
NEON_GREEN = "#39FF14"
NEON_BLUE = "#00E5FF"
DARK_BG = "#111216"
DARK_CARD = "#191B22"
DARK_ELEVATED = "#222530"
BORDER_COLOR = "#2C303D"
TEXT_PRIMARY = "#F3F4F8"
TEXT_SECONDARY = "#9AA0B4"
DANGER_RED = "#EF233C"
WARNING_AMBER = "#FFB703"

STYLESHEET = f"""
QMainWindow, QDialog {{
    background-color: {DARK_BG};
    color: {TEXT_PRIMARY};
}}

QLabel {{
    color: {TEXT_PRIMARY};
    background: transparent;
}}

QLabel#SectionLabel {{
    color: {TEXT_SECONDARY};
    font-size: 11px;
    font-weight: 600;
}}

QLabel#PanelHeaderTitle {{
    color: {NEON_BLUE};
    font-size: 13px;
    font-weight: 800;
}}

QLabel#IpBadge {{
    background-color: {DARK_ELEVATED};
    color: {NEON_BLUE};
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    padding: 5px 10px;
    font-family: "Consolas", "Courier New", monospace;
    font-size: 11px;
    font-weight: bold;
}}

QLabel#AdminBanner {{
    background-color: rgba(239, 35, 60, 0.14);
    color: #FF758F;
    border: 1px solid rgba(239, 35, 60, 0.45);
    border-radius: 8px;
    padding: 7px 10px;
    font-size: 11px;
    font-weight: 600;
}}

QFrame#PanelFrame, QFrame#GraphContainer {{
    background-color: {DARK_CARD};
    border: 1px solid {BORDER_COLOR};
    border-radius: 12px;
}}

QFrame#DockedShell {{
    background-color: {DARK_BG};
    border: 1px solid #353B4C;
    border-radius: 14px;
}}

QComboBox, QLineEdit, QSpinBox {{
    background-color: {DARK_ELEVATED};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_COLOR};
    border-radius: 8px;
    padding: 7px 11px;
    font-size: 12px;
    selection-background-color: {NEON_GREEN};
    selection-color: #090B0E;
}}

QComboBox:hover, QLineEdit:hover, QSpinBox:hover {{
    border: 1px solid #474E64;
}}

QComboBox:focus, QLineEdit:focus, QSpinBox:focus {{
    border: 1px solid {NEON_GREEN};
    background-color: #262A36;
}}

QComboBox::drop-down, QSpinBox::up-button, QSpinBox::down-button {{
    border: none;
    width: 18px;
}}

QComboBox QAbstractItemView {{
    background-color: {DARK_ELEVATED};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    selection-background-color: {NEON_GREEN};
    selection-color: #090B0E;
    padding: 4px;
}}

QPushButton {{
    border-radius: 8px;
    font-size: 12px;
    font-weight: 700;
    padding: 8px 12px;
}}

QPushButton#ToolBtn {{
    background-color: {DARK_ELEVATED};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_COLOR};
}}
QPushButton#ToolBtn:hover {{
    background-color: #2A2E3B;
    border: 1px solid {NEON_BLUE};
    color: {NEON_BLUE};
}}
QPushButton#ToolBtn[active="true"] {{
    background-color: rgba(0, 229, 255, 0.14);
    border: 1px solid {NEON_BLUE};
    color: {NEON_BLUE};
}}

QPushButton#CloseDockBtn {{
    background-color: {DARK_ELEVATED};
    color: {TEXT_SECONDARY};
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 11px;
}}
QPushButton#CloseDockBtn:hover {{
    background-color: rgba(239, 35, 60, 0.2);
    color: #FF6B7E;
    border: 1px solid rgba(239, 35, 60, 0.5);
}}

QPushButton#ConnectBtn {{
    background-color: {NEON_GREEN};
    color: #090C08;
    border: none;
    padding: 10px 14px;
}}
QPushButton#ConnectBtn:hover {{
    background-color: #52FF33;
}}
QPushButton#ConnectBtn:pressed {{
    background-color: #2AD60B;
}}
QPushButton#ConnectBtn:disabled {{
    background-color: #252832;
    color: #656B7E;
}}

QPushButton#DisconnectBtn {{
    background-color: rgba(239, 35, 60, 0.14);
    color: #FF6B7E;
    border: 1px solid rgba(239, 35, 60, 0.45);
    padding: 10px 14px;
}}
QPushButton#DisconnectBtn:hover {{
    background-color: {DANGER_RED};
    color: #FFFFFF;
    border: 1px solid {DANGER_RED};
}}
QPushButton#DisconnectBtn:disabled {{
    background-color: #20232C;
    color: #5B6073;
    border: 1px solid #2A2E39;
}}

QPushButton#AddBtn {{
    background-color: rgba(57, 255, 20, 0.06);
    color: {NEON_GREEN};
    border: 1px dashed rgba(57, 255, 20, 0.55);
    padding: 8px 12px;
}}
QPushButton#AddBtn:hover {{
    background-color: rgba(57, 255, 20, 0.15);
    border: 1px dashed {NEON_GREEN};
}}

QPushButton#DeleteBtn {{
    background-color: transparent;
    color: #8D93A8;
    border: none;
    font-size: 11px;
    font-weight: 600;
    padding: 4px 8px;
}}
QPushButton#DeleteBtn:hover {{
    color: #FF5C72;
}}

QPushButton#TopBtn {{
    background-color: {DARK_CARD};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_COLOR};
    border-radius: 8px;
    padding: 6px 12px;
    font-size: 11px;
}}
QPushButton#TopBtn:hover {{
    color: {NEON_GREEN};
    border: 1px solid {NEON_GREEN};
    background-color: {DARK_ELEVATED};
}}
QPushButton#TopBtn[active="true"] {{
    background-color: rgba(57, 255, 20, 0.14);
    border: 1px solid {NEON_GREEN};
    color: {NEON_GREEN};
}}

QMessageBox {{
    background-color: {DARK_CARD};
    color: {TEXT_PRIMARY};
}}
QMessageBox QLabel {{
    color: {TEXT_PRIMARY};
}}
QMessageBox QPushButton {{
    background-color: {DARK_ELEVATED};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_COLOR};
    min-width: 75px;
}}
QMessageBox QPushButton:hover {{
    border: 1px solid {NEON_GREEN};
    color: {NEON_GREEN};
}}

QCheckBox {{
    color: {TEXT_PRIMARY};
    spacing: 6px;
    font-size: 12px;
}}
QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    background-color: {DARK_ELEVATED};
    border: 1px solid #444A5E;
    border-radius: 4px;
}}
QCheckBox::indicator:checked {{
    background-color: {NEON_GREEN};
    border: 1px solid {NEON_GREEN};
}}

QScrollBar:vertical {{
    border: none;
    background: {DARK_BG};
    width: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: #333848;
    border-radius: 4px;
    min-height: 24px;
}}
QScrollBar::handle:vertical:hover {{
    background: {NEON_GREEN};
}}

QScrollArea {{
    background-color: transparent;
}}
QScrollArea > QWidget > QWidget {{
    background-color: transparent;
}}
"""


def is_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def apply_card_shadow(widget: QWidget, blur: int = 18, alpha: int = 75):
    shadow = QGraphicsDropShadowEffect(widget)
    shadow.setBlurRadius(blur)
    shadow.setOffset(0, 4)
    shadow.setColor(QColor(0, 0, 0, alpha))
    widget.setGraphicsEffect(shadow)


# ==========================================
# ویجت نشانگر وضعیت رنگی
# ==========================================
class StatusIndicatorDot(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(12, 12)
        self._color = QColor("#6C7286")

    def set_state_color(self, hex_color: str):
        self._color = QColor(hex_color)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        glow = QColor(self._color)
        glow.setAlpha(65)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(glow)
        painter.drawEllipse(0, 0, 12, 12)

        painter.setBrush(self._color)
        painter.drawEllipse(2, 2, 8, 8)


# ==========================================
# دستگیره تغییر اندازه ریسپانسیو برای پنل‌های متصل
# ==========================================
class ResizeGripEdge(QWidget):
    """نوار کناری یا پایینی برای تغییر سایز نرم و ریسپانسیو پنل‌های متصل"""
    def __init__(self, panel, edge: str):
        super().__init__(panel)
        self.panel = panel
        self.edge = edge  # "left", "right", "bottom"
        self.dragging = False
        self.drag_start_global = QPoint()
        self.start_geo = QRect()

        if edge in ("left", "right"):
            self.setFixedWidth(7)
            self.setCursor(Qt.CursorShape.SizeHorCursor)
        else:
            self.setFixedHeight(7)
            self.setCursor(Qt.CursorShape.SizeVerCursor)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(68, 75, 96, 130))
        if self.edge in ("left", "right"):
            cx = self.width() // 2 - 1
            cy = self.height() // 2 - 18
            painter.drawRoundedRect(cx, cy, 3, 36, 2, 2)
        else:
            cx = self.width() // 2 - 18
            cy = self.height() // 2 - 1
            painter.drawRoundedRect(cx, cy, 36, 3, 2, 2)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.drag_start_global = event.globalPosition().toPoint()
            self.start_geo = self.panel.geometry()
            event.accept()

    def mouseMoveEvent(self, event):
        if not self.dragging:
            return
        curr = event.globalPosition().toPoint()
        dx = curr.x() - self.drag_start_global.x()
        dy = curr.y() - self.drag_start_global.y()

        min_w = self.panel.minimumWidth()
        min_h = self.panel.minimumHeight()
        max_w = self.panel.maximumWidth()
        max_h = self.panel.maximumHeight()

        if self.edge == "left":
            new_w = max(min_w, min(max_w, self.start_geo.width() - dx))
            new_x = self.start_geo.right() - new_w + 1
            self.panel.setGeometry(new_x, self.start_geo.y(), new_w, self.start_geo.height())
            self.panel.user_custom_width = new_w
        elif self.edge == "right":
            new_w = max(min_w, min(max_w, self.start_geo.width() + dx))
            self.panel.resize(new_w, self.start_geo.height())
            self.panel.user_custom_width = new_w
        elif self.edge == "bottom":
            new_h = max(min_h, min(max_h, self.start_geo.height() + dy))
            self.panel.resize(self.start_geo.width(), new_h)
            self.panel.user_custom_height = new_h

        event.accept()

    def mouseReleaseEvent(self, event):
        self.dragging = False
        event.accept()


# ==========================================
# کلاس پایه پنجره‌های متصل (Docked & Animated Panels)
# ==========================================
class DockedSidePanel(QDialog):
    """
    پنجره جانبی متصل به بیرون پنجره اصلی بدون هیچ‌گونه هم‌پوشانی.
    در صورت کمبود فضا در لبه مانیتور، پنجره اصلی به‌صورت خودکار جابه‌جا می‌شود
    تا پنل دقیقاً کنار آن بنشیند.
    """
    closed_signal = pyqtSignal()

    def __init__(self, main_window, side: str, title_text: str, lang: str = "en"):
        super().__init__(main_window)
        self.main_window = main_window
        self.side = side  # "left", "right", "bottom"
        self.lang = lang
        self.texts = LANG[lang]
        self.gap = 10
        self._is_closing_animated = False
        self.anim_group = None
        self._position_animation_pending = False
        self._position_syncing = False

        self.user_custom_width = None
        self.user_custom_height = None
        self.match_main_height = False
        self.match_main_width = False

        self.setWindowFlags(
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_QuitOnClose, False)
        self.setLayoutDirection(
            Qt.LayoutDirection.RightToLeft if lang == "fa" else Qt.LayoutDirection.LeftToRight
        )

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        self.shell_frame = QFrame()
        self.shell_frame.setObjectName("DockedShell")
        outer_layout.addWidget(self.shell_frame)

        shell_wrapper = QHBoxLayout(self.shell_frame)
        shell_wrapper.setContentsMargins(0, 0, 0, 0)
        shell_wrapper.setSpacing(0)

        self.grip_left = ResizeGripEdge(self, "left") if side == "left" else None
        self.grip_right = ResizeGripEdge(self, "right") if side == "right" else None
        self.grip_bottom = ResizeGripEdge(self, "bottom") if side == "bottom" else None

        if self.grip_left:
            shell_wrapper.addWidget(self.grip_left)

        center_col = QVBoxLayout()
        center_col.setContentsMargins(14, 12, 14, 12 if not self.grip_bottom else 6)
        center_col.setSpacing(10)

        header_lay = QHBoxLayout()
        header_lay.setContentsMargins(2, 0, 2, 0)

        self.lbl_panel_title = QLabel(title_text)
        self.lbl_panel_title.setObjectName("PanelHeaderTitle")

        self.btn_close_panel = QPushButton(self.texts["close"])
        self.btn_close_panel.setObjectName("CloseDockBtn")
        self.btn_close_panel.clicked.connect(self.animated_close)

        header_lay.addWidget(self.lbl_panel_title)
        header_lay.addStretch()
        header_lay.addWidget(self.btn_close_panel)
        center_col.addLayout(header_lay)

        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet(f"background-color: {BORDER_COLOR};")
        center_col.addWidget(divider)

        self.body_widget = QWidget()
        self.body_layout = QVBoxLayout(self.body_widget)
        self.body_layout.setContentsMargins(0, 0, 0, 0)
        self.body_layout.setSpacing(10)
        center_col.addWidget(self.body_widget, stretch=1)

        if self.grip_bottom:
            center_col.addWidget(self.grip_bottom)

        shell_wrapper.addLayout(center_col, stretch=1)

        if self.grip_right:
            shell_wrapper.addWidget(self.grip_right)

    def _ensure_main_room(self, w: int, h: int):
        """اگر پنجره اصلی نزدیک لبه صفحه باشد، به مقدار لازم جابه‌جا می‌شود تا پنل روی آن نیفتد."""
        screen = self.main_window.screen() or QApplication.primaryScreen()
        avail = screen.availableGeometry() if screen else QRect(0, 0, 1920, 1080)
        main_geo = self.main_window.frameGeometry()

        new_main_x = main_geo.x()
        new_main_y = main_geo.y()

        if self.side == "left":
            needed_left = avail.left() + w + self.gap
            if main_geo.left() < needed_left:
                new_main_x = min(avail.right() - main_geo.width(), needed_left)
        elif self.side == "right":
            max_right = avail.right() - w - self.gap
            if main_geo.right() > max_right:
                new_main_x = max(avail.left(), max_right - main_geo.width() + 1)
        elif self.side == "bottom":
            max_bottom = avail.bottom() - h - self.gap
            if main_geo.bottom() > max_bottom:
                new_main_y = max(avail.top(), max_bottom - main_geo.height() + 1)

        if new_main_x != main_geo.x() or new_main_y != main_geo.y():
            self.main_window.move(new_main_x, new_main_y)

    def _compute_target_rect(self) -> QRect:
        """محاسبه دقیق مستطیل بیرونی پنل بدون هم‌پوشانی با پنجره اصلی"""
        main_geo = self.main_window.frameGeometry()
        screen = self.main_window.screen() or QApplication.primaryScreen()
        avail = screen.availableGeometry() if screen else QRect(0, 0, 1920, 1080)

        w = self.user_custom_width if self.user_custom_width else self.width()
        h = self.user_custom_height if self.user_custom_height else self.height()

        if self.match_main_width:
            w = main_geo.width()
        if self.match_main_height:
            h = main_geo.height()

        w = max(self.minimumWidth(), min(w, avail.width() - main_geo.width() - 30))
        h = max(self.minimumHeight(), min(h, avail.height() - 30))

        if self.side == "right":
            x = main_geo.right() + 1 + self.gap
            y = main_geo.top()
        elif self.side == "left":
            x = main_geo.left() - w - self.gap
            y = main_geo.top()
        else:  # "bottom"
            x = main_geo.left() + (main_geo.width() - w) // 2
            y = main_geo.bottom() + 1 + self.gap

        # اطمینان از اینکه در محور عمودی/افقی آزاد از صفحه بیرون نزند
        if self.side in ("left", "right"):
            y = max(avail.top(), min(y, avail.bottom() - h))
        else:
            x = max(avail.left(), min(x, avail.right() - w))

        return QRect(x, y, w, h)

    def sync_position(self):
        """همگام‌سازی فوری موقعیت و ابعاد هنگام تغییر سایز یا حرکت پنجره اصلی"""
        if not self.main_window or not self.isVisible():
            return
        if self._position_animation_pending or self._position_syncing:
            return
        if self.anim_group and self.anim_group.state() == QPropertyAnimation.State.Running:
            return
        target = self._compute_target_rect()
        self.setGeometry(target)

    def animate_to_target(self, duration: int = 280):
        """انتقال نرم پنل به موقعیت محاسبه‌شده، بدون پرش یا هم‌پوشانی."""
        if not self.main_window or not self.isVisible():
            return

        # هنگام جابه‌جایی پنجره اصلی، رویدادهای move/resize نباید قبل از شروع
        # انیمیشن، پنل را یک‌باره به مقصد منتقل کنند.
        self._position_animation_pending = True
        try:
            self._ensure_main_room(self.width(), self.height())
            target = self._compute_target_rect()
        finally:
            self._position_animation_pending = False

        if self.anim_group and self.anim_group.state() == QPropertyAnimation.State.Running:
            self.anim_group.stop()

        start = QRect(self.geometry())
        if start == target:
            self.setWindowOpacity(1.0)
            return

        animation = QPropertyAnimation(self, b"geometry", self)
        animation.setDuration(duration)
        animation.setStartValue(start)
        animation.setEndValue(target)
        animation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self.anim_group = animation
        animation.start()

    def show_docked(self):
        """نمایش پنل با تنظیم خودکار فضای صفحه و انیمیشن لغزش نرم"""
        pre_target = self._compute_target_rect()
        self._ensure_main_room(pre_target.width(), pre_target.height())
        target = self._compute_target_rect()

        offset = 22
        start_rect = QRect(target)

        if self.side == "right":
            start_rect.moveLeft(target.left() - offset)
        elif self.side == "left":
            start_rect.moveLeft(target.left() + offset)
        else:
            start_rect.moveTop(target.top() - offset)

        self.setGeometry(start_rect)
        self.setWindowOpacity(0.0)
        self.show()
        self.raise_()

        anim_geo = QPropertyAnimation(self, b"geometry")
        anim_geo.setDuration(230)
        anim_geo.setStartValue(start_rect)
        anim_geo.setEndValue(target)
        anim_geo.setEasingCurve(QEasingCurve.Type.OutCubic)

        anim_op = QPropertyAnimation(self, b"windowOpacity")
        anim_op.setDuration(200)
        anim_op.setStartValue(0.0)
        anim_op.setEndValue(1.0)
        anim_op.setEasingCurve(QEasingCurve.Type.OutQuad)

        self.anim_group = QParallelAnimationGroup(self)
        self.anim_group.addAnimation(anim_geo)
        self.anim_group.addAnimation(anim_op)
        self.anim_group.start()

    def animated_close(self):
        """بستن نرم پنل با انیمیشن Fade Out"""
        if self._is_closing_animated:
            return
        self._is_closing_animated = True

        curr = self.geometry()
        end_rect = QRect(curr)
        offset = 16
        if self.side == "right":
            end_rect.moveLeft(curr.left() - offset)
        elif self.side == "left":
            end_rect.moveLeft(curr.left() + offset)
        else:
            end_rect.moveTop(curr.top() - offset)

        anim_geo = QPropertyAnimation(self, b"geometry")
        anim_geo.setDuration(160)
        anim_geo.setStartValue(curr)
        anim_geo.setEndValue(end_rect)
        anim_geo.setEasingCurve(QEasingCurve.Type.InCubic)

        anim_op = QPropertyAnimation(self, b"windowOpacity")
        anim_op.setDuration(150)
        anim_op.setStartValue(self.windowOpacity())
        anim_op.setEndValue(0.0)

        self.anim_group = QParallelAnimationGroup(self)
        self.anim_group.addAnimation(anim_geo)
        self.anim_group.addAnimation(anim_op)
        self.anim_group.finished.connect(self.close)
        self.anim_group.start()

    def closeEvent(self, event):
        self.closed_signal.emit()
        super().closeEvent(event)


# ==========================================
# پنجره متصل افزودن DNS جدید (پایین پنجره اصلی)
# ==========================================
class AddDnsDockedPanel(DockedSidePanel):
    dns_added = pyqtSignal(dict)

    def __init__(self, main_window, categories, current_lang):
        super().__init__(main_window, "bottom", LANG[current_lang]["add_title"], current_lang)
        self.match_main_width = True
        self.setMinimumSize(360, 295)
        self.resize(main_window.width(), 325)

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

        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(6)

        lbl_name = QLabel(self.texts["name_lbl"])
        lbl_name.setObjectName("SectionLabel")
        lbl_cat = QLabel(self.texts["cat_lbl"])
        lbl_cat.setObjectName("SectionLabel")

        grid.addWidget(lbl_name, 0, 0)
        grid.addWidget(lbl_cat, 0, 1)
        grid.addWidget(self.name_input, 1, 0)
        grid.addWidget(self.cat_combo, 1, 1)

        lbl_d1 = QLabel(self.texts["dns1_lbl"])
        lbl_d1.setObjectName("SectionLabel")
        lbl_d2 = QLabel(self.texts["dns2_lbl"])
        lbl_d2.setObjectName("SectionLabel")

        grid.addWidget(lbl_d1, 2, 0)
        grid.addWidget(lbl_d2, 2, 1)
        grid.addWidget(self.dns1_input, 3, 0)
        grid.addWidget(self.dns2_input, 3, 1)

        self.body_layout.addLayout(grid)
        self.body_layout.addStretch()

        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton(self.texts["cancel"])
        cancel_btn.setObjectName("ToolBtn")
        cancel_btn.clicked.connect(self.animated_close)

        add_btn = QPushButton(self.texts["add_btn"])
        add_btn.setObjectName("ConnectBtn")
        add_btn.clicked.connect(self.submit_data)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(add_btn)
        self.body_layout.addLayout(btn_layout)

    def submit_data(self):
        data = {
            "name": self.name_input.text().strip(),
            "dns1": self.dns1_input.text().strip(),
            "dns2": self.dns2_input.text().strip(),
            "cat": self.cat_combo.currentText().strip() or "Default"
        }
        if not data["name"] or not data["dns1"]:
            return
        self.dns_added.emit(data)
        self.animated_close()


# ==========================================
# پنجره متصل تنظیمات (پایین پنجره اصلی)
# ==========================================
class SettingsDockedPanel(DockedSidePanel):
    settings_saved = pyqtSignal(str, object)

    def __init__(self, main_window, categories, current_lang):
        super().__init__(main_window, "bottom", LANG[current_lang]["set_title"], current_lang)
        self.match_main_width = True
        self.setMinimumSize(360, 215)
        self.resize(main_window.width(), 235)
        self.deleted_cat = None

        lbl_lang = QLabel(self.texts["language"])
        lbl_lang.setObjectName("SectionLabel")
        self.body_layout.addWidget(lbl_lang)

        self.lang_combo = QComboBox()
        self.lang_combo.addItem("English", "en")
        self.lang_combo.addItem("فارسی", "fa")
        self.lang_combo.setCurrentIndex(0 if current_lang == "en" else 1)
        self.body_layout.addWidget(self.lang_combo)

        lbl_del = QLabel(self.texts["del_cat"])
        lbl_del.setObjectName("SectionLabel")
        self.body_layout.addWidget(lbl_del)

        self.cat_combo = QComboBox()
        cats = [c for c in categories if c != "Default"]
        if cats:
            self.cat_combo.addItems(cats)
        else:
            self.cat_combo.addItem(self.texts["no_custom_cat"])
            self.cat_combo.setEnabled(False)

        self.del_btn = QPushButton(self.texts["del_cat_btn"])
        self.del_btn.setFixedWidth(74)
        self.del_btn.setEnabled(bool(cats))
        self.del_btn.setStyleSheet(
            "background-color: rgba(239, 35, 60, 0.16); color: #FF6B7E; "
            "border: 1px solid rgba(239, 35, 60, 0.45);"
        )
        self.del_btn.clicked.connect(self.do_delete)

        h_lay = QHBoxLayout()
        h_lay.addWidget(self.cat_combo)
        h_lay.addWidget(self.del_btn)
        self.body_layout.addLayout(h_lay)

        self.body_layout.addStretch()

        save_btn = QPushButton(self.texts["save"])
        save_btn.setObjectName("ConnectBtn")
        save_btn.clicked.connect(self.accept_settings)
        self.body_layout.addWidget(save_btn)

    def do_delete(self):
        if self.cat_combo.isEnabled():
            self.deleted_cat = self.cat_combo.currentText()
            self.cat_combo.removeItem(self.cat_combo.currentIndex())
            if self.cat_combo.count() == 0:
                self.cat_combo.setEnabled(False)
                self.del_btn.setEnabled(False)
                self.cat_combo.addItem(self.texts["no_custom_cat"])

    def accept_settings(self):
        selected_lang = self.lang_combo.currentData()
        self.settings_saved.emit(selected_lang, self.deleted_cat)
        self.animated_close()


# ==========================================
# پنجره متصل لینک‌های سازنده (سمت راست یا زیر مانیتورینگ)
# ==========================================
class DeveloperDockedPanel(DockedSidePanel):
    """پنل سازنده؛ کنار پنجره اصلی و در صورت باز بودن مانیتورینگ، زیر آن."""
    def __init__(self, main_window, current_lang):
        super().__init__(main_window, "right", LANG[current_lang]["dev"], current_lang)
        self.match_main_width = False
        self.match_main_height = False
        self.setMinimumSize(320, 130)
        self.resize(395, 145)

        links_row = QHBoxLayout()
        links_row.setSpacing(10)

        for label, url in [
            ("GitHub", "https://github.com/wtfchampion"),
            ("Telegram", "https://t.me/Champ_Studio"),
            ("Instagram", "https://instagram.com/wtf.champion"),
        ]:
            btn = QPushButton(label)
            btn.setObjectName("ToolBtn")
            btn.clicked.connect(lambda checked=False, u=url: webbrowser.open(u))
            links_row.addWidget(btn)

        self.body_layout.addLayout(links_row)
        self.body_layout.addStretch()

    def _visible_traffic_panel(self):
        """مانیتورینگ فعالی که پنل سازنده باید زیر آن قرار بگیرد."""
        panel = getattr(self.main_window, "traffic_panel", None)
        return panel if panel is not None and panel.isVisible() else None

    def _compute_target_rect(self) -> QRect:
        traffic_panel = self._visible_traffic_panel()
        if traffic_panel is None:
            # وقتی مانیتورینگ بسته است، پنل سمت راست و هم‌تراز بالای پنجره اصلی می‌آید.
            return super()._compute_target_rect()

        monitor_geo = traffic_panel.frameGeometry()
        main_geo = self.main_window.frameGeometry()
        screen = self.main_window.screen() or QApplication.primaryScreen()
        avail = screen.availableGeometry() if screen else QRect(0, 0, 1920, 1080)

        # لبه چپ پنل سازنده هیچ‌وقت از محدوده بیرونی پنجره اصلی عبور نمی‌کند.
        # این محاسبه حتی در اختلاف جزئی frameGeometry دو پنل نیز فاصله را حفظ می‌کند.
        min_x = main_geo.right() + 1 + self.gap
        x = max(monitor_geo.left(), min_x)
        width = self.user_custom_width or monitor_geo.width()
        width = min(width, avail.right() - x + 1)
        width = max(1, width)

        height = self.user_custom_height or self.height()
        height = min(max(self.minimumHeight(), height), avail.height() - 30)

        y = monitor_geo.bottom() + 1 + self.gap
        y = max(avail.top(), min(y, avail.bottom() - height + 1))
        return QRect(x, y, width, height)

    def _ensure_main_room(self, width: int, height: int):
        # ابتدا فضای افقی را مثل پنل مانیتورینگ تضمین می‌کنیم؛ در نتیجه
        # پنل سازنده همیشه کاملاً بیرون از پنجره اصلی قرار می‌گیرد.
        super()._ensure_main_room(width, height)

        traffic_panel = self._visible_traffic_panel()
        if traffic_panel is None:
            return

        # اگر فضای زیر مانیتورینگ کافی نباشد، پنجره اصلی کمی به بالا می‌رود
        # تا هر دو پنل بدون هم‌پوشانی و بدون خروج از صفحه دیده شوند.
        screen = self.main_window.screen() or QApplication.primaryScreen()
        avail = screen.availableGeometry() if screen else QRect(0, 0, 1920, 1080)
        monitor_height = traffic_panel.frameGeometry().height()
        max_monitor_top = (
            avail.bottom() - monitor_height - self.gap - height + 1
        )

        main_geo = self.main_window.frameGeometry()
        target_main_y = max(avail.top(), min(main_geo.top(), max_monitor_top))
        if target_main_y != main_geo.top():
            self.main_window.move(main_geo.left(), target_main_y)

    def sync_position(self):
        """همگام‌سازی موقعیت با مانیتورینگ یا پنجره اصلی."""
        if not self.main_window or not self.isVisible():
            return
        if self._position_animation_pending or self._position_syncing:
            return
        if self.anim_group and self.anim_group.state() == QPropertyAnimation.State.Running:
            return

        self._position_syncing = True
        try:
            self._ensure_main_room(self.width(), self.height())
        finally:
            self._position_syncing = False
        super().sync_position()


# ==========================================
# مانیتورینگ ترافیک (متصل به سمت راست پنجره اصلی)
# ==========================================
class LiveSpeedGraph(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(180)
        self.max_points = 40
        self.dl_hist = [0.0] * self.max_points
        self.ul_hist = [0.0] * self.max_points
        self.cur_dl = "0 KB/s"
        self.cur_ul = "0 KB/s"
        self.lang_dict = LANG["en"]

    def set_lang(self, lang_dict):
        self.lang_dict = lang_dict
        self.update()

    def add_data(self, dl, ul):
        self.dl_hist.pop(0)
        self.dl_hist.append(dl)
        self.ul_hist.pop(0)
        self.ul_hist.append(ul)
        self.cur_dl = self.format_speed(dl)
        self.cur_ul = self.format_speed(ul)
        self.update()

    def format_speed(self, bps):
        if bps >= 1024 * 1024:
            return f"{bps / (1024 * 1024):.1f} MB/s"
        elif bps >= 1024:
            return f"{bps / 1024:.1f} KB/s"
        else:
            return f"{bps:.0f} B/s"

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        painter.setPen(QPen(QColor(BORDER_COLOR), 1))
        painter.setBrush(QColor(DARK_CARD))
        painter.drawRoundedRect(0, 0, w, h, 12, 12)

        max_val = max(max(self.dl_hist), max(self.ul_hist), 1024)
        m_x, m_top, m_bot = 14, 38, 14
        cw = max(1, w - m_x * 2)
        ch = max(1, h - m_top - m_bot)

        painter.setPen(QPen(QColor("#242834"), 1, Qt.PenStyle.DashLine))
        for i in range(1, 4):
            y_grid = m_top + int((i / 4) * ch)
            painter.drawLine(m_x, y_grid, w - m_x, y_grid)

        def get_pt(idx, val):
            x = m_x + (idx / (self.max_points - 1)) * cw
            y = (h - m_bot) - (val / max_val) * ch
            return QPointF(x, y)

        dl_path = QPainterPath(get_pt(0, self.dl_hist[0]))
        dl_fill = QPainterPath(QPointF(m_x, h - m_bot))
        dl_fill.lineTo(get_pt(0, self.dl_hist[0]))
        for i in range(1, self.max_points):
            pt = get_pt(i, self.dl_hist[i])
            dl_path.lineTo(pt)
            dl_fill.lineTo(pt)
        dl_fill.lineTo(QPointF(w - m_x, h - m_bot))
        dl_fill.closeSubpath()

        dl_grad = QLinearGradient(0, m_top, 0, h - m_bot)
        dl_grad.setColorAt(0.0, QColor(57, 255, 20, 65))
        dl_grad.setColorAt(1.0, QColor(57, 255, 20, 4))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(dl_grad))
        painter.drawPath(dl_fill)

        painter.setPen(QPen(QColor(NEON_GREEN), 2.2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(dl_path)

        ul_path = QPainterPath(get_pt(0, self.ul_hist[0]))
        for i in range(1, self.max_points):
            ul_path.lineTo(get_pt(i, self.ul_hist[i]))
        painter.setPen(QPen(QColor(NEON_BLUE), 2.2))
        painter.drawPath(ul_path)

        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))

        painter.setBrush(QColor(NEON_GREEN))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(16, 14, 8, 8)
        painter.setPen(QColor(TEXT_PRIMARY))
        painter.drawText(30, 22, f"{self.lang_dict['dl']}: {self.cur_dl}")

        painter.setBrush(QColor(NEON_BLUE))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(175, 14, 8, 8)
        painter.setPen(QColor(TEXT_PRIMARY))
        painter.drawText(189, 22, f"{self.lang_dict['ul']}: {self.cur_ul}")


class TrafficMonitorDialog(DockedSidePanel):
    """پنل زنده ترافیک شبکه — متصل و ریسپانسیو در سمت راست پنجره اصلی"""
    def __init__(self, main_app, current_lang):
        super().__init__(main_app, "right", LANG[current_lang]["monitor_title"], current_lang)
        self.main_app = main_app
        self.setMinimumSize(320, 240)
        self.resize(395, 290)

        self.speed_graph = LiveSpeedGraph()
        self.speed_graph.set_lang(self.texts)
        self.body_layout.addWidget(self.speed_graph)

        self.last_bytes_sent = 0
        self.last_bytes_recv = 0
        self.last_time = time.time()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_traffic)
        self.timer.start(1000)

    def update_traffic(self):
        if not PSUTIL_AVAILABLE:
            return
        adp = self.main_app.combo_adp.currentData()
        if not adp:
            return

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
        except Exception:
            pass

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # هنگام تغییر عرض پنل مانیتورینگ، عرض پنل سازنده هم با آن هماهنگ شود.
        dev_panel = getattr(self.main_app, "bottom_panel", None)
        if isinstance(dev_panel, DeveloperDockedPanel) and dev_panel.isVisible():
            dev_panel.sync_position()

    def closeEvent(self, event):
        self.timer.stop()
        super().closeEvent(event)


# ==========================================
# کلاس پایه گراف‌های زوم‌دار و داینامیک
# ==========================================
class ZoomableGraphBase(QFrame):
    def __init__(self, duration=10):
        super().__init__()
        self.setObjectName("GraphContainer")
        self.setMouseTracking(True)
        self.duration = duration

        self.m_x = 46
        self.m_y = 36
        self.m_top = 26

        self.x_start = 0.0
        self.x_end = 1.0
        self.y_start = 0.0
        self.y_end = 1.0

        self.active_handle = None
        self.last_mouse_pos = None

    def get_slider_rects(self):
        w, h = self.width(), self.height()
        cw = max(1, w - self.m_x - 16)
        ch = max(1, h - self.m_y - self.m_top)

        x_track = QRect(self.m_x, h - 15, cw, 6)
        x_body = QRect(
            self.m_x + int(self.x_start * cw),
            h - 15,
            max(4, int((self.x_end - self.x_start) * cw)),
            6,
        )
        hx_s = QRect(self.m_x + int(self.x_start * cw) - 6, h - 18, 12, 12)
        hx_e = QRect(self.m_x + int(self.x_end * cw) - 6, h - 18, 12, 12)

        y_track = QRect(9, self.m_top, 6, ch)
        y_body = QRect(
            9,
            self.m_top + int((1.0 - self.y_end) * ch),
            6,
            max(4, int((self.y_end - self.y_start) * ch)),
        )
        hy_e = QRect(6, self.m_top + int((1.0 - self.y_end) * ch) - 6, 12, 12)
        hy_s = QRect(6, self.m_top + int((1.0 - self.y_start) * ch) - 6, 12, 12)

        return x_track, x_body, hx_s, hx_e, y_track, y_body, hy_s, hy_e

    def mousePressEvent(self, event):
        pos = event.pos()
        if event.button() == Qt.MouseButton.RightButton:
            self.x_start, self.x_end = 0.0, 1.0
            self.y_start, self.y_end = 0.0, 1.0
            self.update()
            return

        x_track, x_body, hx_s, hx_e, y_track, y_body, hy_s, hy_e = self.get_slider_rects()
        self.last_mouse_pos = pos

        if hx_s.contains(pos):
            self.active_handle = "xs"
        elif hx_e.contains(pos):
            self.active_handle = "xe"
        elif x_body.contains(pos):
            self.active_handle = "x_pan"
        elif hy_s.contains(pos):
            self.active_handle = "ys"
        elif hy_e.contains(pos):
            self.active_handle = "ye"
        elif y_body.contains(pos):
            self.active_handle = "y_pan"
        else:
            self.active_handle = None

    def mouseMoveEvent(self, event):
        if not self.active_handle or not self.last_mouse_pos:
            return
        pos = event.pos()
        dx = pos.x() - self.last_mouse_pos.x()
        dy = pos.y() - self.last_mouse_pos.y()
        self.last_mouse_pos = pos

        w, h = self.width(), self.height()
        cw = max(1, w - self.m_x - 16)
        ch = max(1, h - self.m_y - self.m_top)

        dx_norm = dx / cw
        dy_norm = -dy / ch
        min_gap = 0.02

        if self.active_handle == "xs":
            self.x_start = max(0.0, min(self.x_end - min_gap, self.x_start + dx_norm))
        elif self.active_handle == "xe":
            self.x_end = min(1.0, max(self.x_start + min_gap, self.x_end + dx_norm))
        elif self.active_handle == "x_pan":
            if dx_norm > 0 and self.x_end + dx_norm <= 1.0:
                self.x_start += dx_norm
                self.x_end += dx_norm
            elif dx_norm < 0 and self.x_start + dx_norm >= 0.0:
                self.x_start += dx_norm
                self.x_end += dx_norm
        elif self.active_handle == "ys":
            self.y_start = max(0.0, min(self.y_end - min_gap, self.y_start + dy_norm))
        elif self.active_handle == "ye":
            self.y_end = min(1.0, max(self.y_start + min_gap, self.y_end + dy_norm))
        elif self.active_handle == "y_pan":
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

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#2B303E"))
        painter.drawRoundedRect(x_track, 3, 3)
        painter.drawRoundedRect(y_track, 3, 3)

        painter.setBrush(QColor(57, 255, 20, 85))
        painter.drawRoundedRect(x_body, 3, 3)
        painter.drawRoundedRect(y_body, 3, 3)

        painter.setBrush(QColor(NEON_GREEN))
        painter.drawRoundedRect(hx_s, 4, 4)
        painter.drawRoundedRect(hx_e, 4, 4)

        painter.setBrush(QColor(NEON_BLUE))
        painter.drawRoundedRect(hy_s, 4, 4)
        painter.drawRoundedRect(hy_e, 4, 4)

    def get_raw_data_bounds(self):
        return 0, 10, 0, 100

    def get_view_bounds(self):
        r_t_min, r_t_max, r_p_min, r_p_max = self.get_raw_data_bounds()
        t_span = max(r_t_max - r_t_min, 0.001)
        p_span = max(r_p_max - r_p_min, 0.001)

        t_min = r_t_min + self.x_start * t_span
        t_max = r_t_min + self.x_end * t_span
        p_min = r_p_min + self.y_start * p_span
        p_max = r_p_min + self.y_end * p_span

        return t_min, t_max, p_min, p_max


# ==========================================
# تست پینگ (گراف‌ها و پنل متصل به سمت چپ)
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
                if not self.running:
                    break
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
            output = subprocess.check_output(
                f"ping -n 1 -w 1000 {ip}",
                shell=True,
                text=True,
                startupinfo=sinfo,
            )
            if "time=" in output:
                time_str = output.split("time=")[1].split("ms")[0]
                return float(time_str)
        except Exception:
            pass
        return 1000.0


class SingleDnsGraph(ZoomableGraphBase):
    def __init__(self, name, ip, color, lang_dict, duration=10):
        super().__init__(duration)
        self.setMinimumHeight(185)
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
        if not self.data:
            return 0, self.duration, 0, 100
        times = [t for (t, _) in self.data]
        t_max = max(times)
        t_min = max(0.0, t_max - self.duration)

        valid_pings = [p for (t, p) in self.data if t >= t_min]
        if not valid_pings:
            valid_pings = [0]

        p_min = min(valid_pings)
        p_max = max(valid_pings)
        if p_max <= p_min:
            p_max = p_min + 10
        if p_min > 0:
            p_min = max(0, p_min - (p_max - p_min) * 0.1)
        p_max = p_max + (p_max - p_min) * 0.1

        return t_min, t_max, p_min, p_max

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        painter.setPen(QPen(QColor(BORDER_COLOR), 1))
        painter.setBrush(QColor(DARK_CARD))
        painter.drawRoundedRect(0, 0, w, h, 12, 12)

        painter.setPen(QColor(self.color))
        painter.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        painter.drawText(20, 25, self.name)

        painter.setFont(QFont("Consolas", 8))
        painter.setPen(QColor(TEXT_SECONDARY))
        painter.drawText(20, 44, self.ip)

        if not self.data:
            return

        pings = [p for (_, p) in self.data]
        avg = sum(pings) / len(pings)
        last = pings[-1]

        painter.setPen(QColor(self.color))
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.drawText(w - 145, 25, f"{self.lang['ping']}: {last:.1f} ms")
        painter.drawText(w - 145, 44, f"{self.lang['avg']}: {avg:.1f} ms")

        t_min, t_max, p_min, p_max = self.get_view_bounds()
        cw = max(1, w - self.m_x - 16)
        ch = max(1, h - self.m_y - self.m_top)

        painter.setFont(QFont("Segoe UI", 7))
        for i in range(5):
            val_frac = i / 4.0
            y_val = p_min + val_frac * (p_max - p_min)
            y_pos = (h - self.m_y) - val_frac * ch

            painter.setPen(QPen(QColor("#262A36"), 1, Qt.PenStyle.DashLine))
            painter.drawLine(self.m_x, int(y_pos), w - 16, int(y_pos))

            painter.setPen(QColor(TEXT_SECONDARY))
            text_val = f"{y_val:.1f}" if y_val < 10 else f"{int(y_val)}"
            painter.drawText(16, int(y_pos + 4), text_val)

        painter.setClipRect(self.m_x, self.m_top, cw, ch)

        def get_pt(t, val):
            x = self.m_x + (t - t_min) / max((t_max - t_min), 0.001) * cw
            y = (h - self.m_y) - (val - p_min) / max((p_max - p_min), 0.001) * ch
            return QPointF(x, y)

        visible_data = [(t, p) for t, p in self.data if t_min - 1 <= t <= t_max + 1]
        if visible_data:
            path = QPainterPath()
            fill_path = QPainterPath()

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

            grad_color = QColor(self.color)
            grad_color.setAlpha(65)
            trans_color = QColor(self.color)
            trans_color.setAlpha(5)

            gradient = QLinearGradient(0, self.m_top, 0, h - self.m_y)
            gradient.setColorAt(0.0, grad_color)
            gradient.setColorAt(1.0, trans_color)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(gradient))
            painter.drawPath(fill_path)

            painter.setPen(QPen(QColor(self.color), 2.2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(path)

        painter.setClipping(False)
        self.draw_sliders(painter)


class CombinedDnsGraph(ZoomableGraphBase):
    def __init__(self, dns_info, lang_dict, duration=10):
        super().__init__(duration)
        self.setMinimumHeight(330)
        self.lang = lang_dict
        self.dns_data = dns_info
        self.m_top = 36

    def add_data(self, name, ping, t):
        if name in self.dns_data:
            self.dns_data[name]["data"].append((t, ping))
            min_allowed = max(0.0, t - self.duration)
            self.dns_data[name]["data"] = [
                (tt, pp) for (tt, pp) in self.dns_data[name]["data"] if tt >= min_allowed
            ]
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

        if not all_times:
            return 0, self.duration, 0, 100

        t_max = max(all_times)
        t_min = max(0.0, t_max - self.duration)

        for d in self.dns_data.values():
            if d["visible"]:
                valid = [p for (t, p) in d["data"] if t >= t_min]
                all_pings.extend(valid)

        if not all_pings:
            all_pings = [0]

        p_min = min(all_pings)
        p_max = max(all_pings)
        if p_max <= p_min:
            p_max = p_min + 10
        if p_min > 0:
            p_min = max(0, p_min - (p_max - p_min) * 0.1)
        p_max = p_max + (p_max - p_min) * 0.1

        return t_min, t_max, p_min, p_max

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        painter.setPen(QPen(QColor(BORDER_COLOR), 1))
        painter.setBrush(QColor(DARK_CARD))
        painter.drawRoundedRect(0, 0, w, h, 12, 12)

        painter.setPen(QColor(TEXT_SECONDARY))
        painter.setFont(QFont("Segoe UI", 8))
        painter.drawText(
            QRect(0, 6, w, 20),
            Qt.AlignmentFlag.AlignCenter,
            self.lang["zoom_hint"],
        )

        t_min, t_max, p_min, p_max = self.get_view_bounds()
        cw = max(1, w - self.m_x - 16)
        ch = max(1, h - self.m_y - self.m_top)

        painter.setFont(QFont("Segoe UI", 7))
        for i in range(5):
            val_frac = i / 4.0
            y_val = p_min + val_frac * (p_max - p_min)
            y_pos = (h - self.m_y) - val_frac * ch

            painter.setPen(QPen(QColor("#262A36"), 1, Qt.PenStyle.DashLine))
            painter.drawLine(self.m_x, int(y_pos), w - 16, int(y_pos))

            painter.setPen(QColor(TEXT_SECONDARY))
            text_val = f"{y_val:.1f}" if y_val < 10 else f"{int(y_val)}"
            painter.drawText(16, int(y_pos + 4), text_val)

        painter.setClipRect(self.m_x, self.m_top, cw, ch)

        def get_pt(t, val):
            x = self.m_x + (t - t_min) / max((t_max - t_min), 0.001) * cw
            y = (h - self.m_y) - (val - p_min) / max((p_max - p_min), 0.001) * ch
            return QPointF(x, y)

        for info in self.dns_data.values():
            if not info["visible"] or not info["data"]:
                continue

            visible_data = [(t, p) for t, p in info["data"] if t_min - 1 <= t <= t_max + 1]
            if not visible_data:
                continue

            path = QPainterPath()
            path.moveTo(get_pt(visible_data[0][0], visible_data[0][1]))
            for t, p in visible_data:
                path.lineTo(get_pt(t, p))

            painter.setPen(QPen(QColor(info["color"]), 2.2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(path)

        painter.setClipping(False)
        self.draw_sliders(painter)

        visible_items = [
            (name, info) for name, info in self.dns_data.items() if info["visible"] and info["data"]
        ]
        if visible_items:
            box_w = 165
            box_h = 12 + len(visible_items) * 18
            box_x = w - box_w - 22
            box_y = self.m_top + 8

            painter.setPen(QPen(QColor(BORDER_COLOR), 1))
            painter.setBrush(QColor(17, 18, 22, 215))
            painter.drawRoundedRect(box_x, box_y, box_w, box_h, 8, 8)

            legend_y = box_y + 18
            painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            for name, info in visible_items:
                valid_pings = [p for t, p in info["data"] if t_min <= t <= t_max]
                if not valid_pings:
                    valid_pings = [p for _, p in info["data"]]
                avg = sum(valid_pings) / len(valid_pings)

                painter.setPen(QColor(info["color"]))
                painter.drawText(box_x + 10, legend_y, f"{name}: {avg:.1f} ms")
                legend_y += 18


class PingTestDialog(DockedSidePanel):
    """پنل تحلیلگر تست پینگ — متصل و ریسپانسیو در سمت چپ پنجره اصلی"""
    def __init__(self, main_window, categories, current_cat, current_lang):
        super().__init__(main_window, "left", LANG[current_lang]["test_title"], current_lang)
        self.match_main_height = True
        self.setMinimumSize(540, 480)
        self.resize(670, main_window.height())

        self.categories = categories
        self.current_cat = current_cat
        self.ping_worker = None
        self.graphs = {}
        self.combined_graph = None
        self.colors = [
            NEON_GREEN, NEON_BLUE, "#FF4DFF", "#FFD166",
            "#FF5C72", "#FF9F1C", "#2EC4B6", "#F8F9FA"
        ]
        self.latest_pings = {}

        content_row = QHBoxLayout()
        content_row.setSpacing(12)

        left_panel = QFrame()
        left_panel.setObjectName("PanelFrame")
        left_panel.setFixedWidth(205)
        l_lay = QVBoxLayout(left_panel)
        l_lay.setContentsMargins(12, 12, 12, 12)
        l_lay.setSpacing(8)

        lbl_cat = QLabel(f"{self.texts['category']}: {current_cat}")
        lbl_cat.setStyleSheet(f"color: {NEON_GREEN}; font-weight: bold;")
        l_lay.addWidget(lbl_cat)

        scroll_chk = QScrollArea()
        scroll_chk.setWidgetResizable(True)
        scroll_chk.setStyleSheet(
            f"border: 1px solid {BORDER_COLOR}; border-radius: 8px; background: {DARK_BG};"
        )
        chk_container = QWidget()
        self.chk_layout = QVBoxLayout(chk_container)
        self.chk_layout.setSpacing(6)

        if current_cat in categories:
            for dns_name in categories[current_cat].keys():
                chk = QCheckBox(dns_name)
                chk.setChecked(True)
                chk.stateChanged.connect(self.on_dns_selection_changed)
                self.chk_layout.addWidget(chk)
        self.chk_layout.addStretch()
        scroll_chk.setWidget(chk_container)
        l_lay.addWidget(scroll_chk)

        lbl_dur = QLabel(self.texts["duration"])
        lbl_dur.setObjectName("SectionLabel")
        l_lay.addWidget(lbl_dur)

        self.spin_dur = QSpinBox()
        self.spin_dur.setRange(5, 3600)
        self.spin_dur.setValue(10)
        self.spin_dur.setSuffix(f" {self.texts['sec']}")
        l_lay.addWidget(self.spin_dur)

        lbl_view = QLabel(self.texts["view_mode"])
        lbl_view.setObjectName("SectionLabel")
        l_lay.addWidget(lbl_view)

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
        right_lay.setSpacing(10)

        scroll_right = QScrollArea()
        scroll_right.setWidgetResizable(True)
        scroll_right.setStyleSheet("border: none;")
        self.graphs_container = QWidget()
        self.graphs_layout = QVBoxLayout(self.graphs_container)
        self.graphs_layout.setContentsMargins(0, 0, 4, 0)
        self.graphs_layout.setSpacing(10)
        self.graphs_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll_right.setWidget(self.graphs_container)
        right_lay.addWidget(scroll_right)

        avg_frame = QFrame()
        avg_frame.setObjectName("PanelFrame")
        avg_lay = QHBoxLayout(avg_frame)
        avg_lay.setContentsMargins(12, 10, 12, 10)
        self.lbl_global_avg = QLabel(f"{self.texts['global_avg']} 0.0 ms")
        self.lbl_global_avg.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        self.lbl_global_avg.setStyleSheet(f"color: {NEON_BLUE};")
        self.lbl_global_avg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avg_lay.addWidget(self.lbl_global_avg)
        right_lay.addWidget(avg_frame)

        content_row.addWidget(left_panel)
        content_row.addWidget(right_panel, stretch=1)
        self.body_layout.addLayout(content_row)

    def on_dns_selection_changed(self):
        self.recalc_global_average()

    def clear_right_panel(self):
        for i in reversed(range(self.graphs_layout.count())):
            item = self.graphs_layout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                lay = item.layout()
                while lay.count():
                    sub_item = lay.takeAt(0)
                    if sub_item.widget():
                        sub_item.widget().deleteLater()
                self.graphs_layout.removeItem(lay)

    def toggle_test(self):
        if self.ping_worker and self.ping_worker.isRunning():
            self.ping_worker.running = False
            self.reset_test_controls()
            return

        to_test = {}
        for i in range(self.chk_layout.count()):
            w = self.chk_layout.itemAt(i).widget()
            if isinstance(w, QCheckBox) and w.isChecked():
                name = w.text()
                to_test[name] = self.categories[self.current_cat][name][0]

        if not to_test:
            return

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
                    "visible": True,
                }
                self.latest_pings[name] = 0.0

            self.combined_graph = CombinedDnsGraph(dns_info, self.texts, duration=dur)
            self.graphs_layout.addWidget(self.combined_graph)

            toggle_panel = QFrame()
            toggle_panel.setObjectName("PanelFrame")
            toggle_lay = QGridLayout(toggle_panel)

            row, col = 0, 0
            for name, info in dns_info.items():
                chk = QCheckBox(name)
                chk.setChecked(True)
                chk.setStyleSheet(f"color: {info['color']}; font-weight: bold;")
                chk.stateChanged.connect(
                    lambda state, n=name: self.on_combined_dns_toggled(
                        n, state == Qt.CheckState.Checked.value
                    )
                )
                toggle_lay.addWidget(chk, row, col)
                col += 1
                if col > 2:
                    col = 0
                    row += 1

            self.graphs_layout.addWidget(toggle_panel)

        self.graphs_layout.addStretch()

        self.btn_start.setText(self.texts["stop_test"])
        self.btn_start.setObjectName("DisconnectBtn")
        self.btn_start.style().unpolish(self.btn_start)
        self.btn_start.style().polish(self.btn_start)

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

    def reset_test_controls(self):
        self.btn_start.setText(self.texts["start_test"])
        self.btn_start.setObjectName("ConnectBtn")
        self.btn_start.style().unpolish(self.btn_start)
        self.btn_start.style().polish(self.btn_start)
        self.combo_view.setEnabled(True)
        self.spin_dur.setEnabled(True)

    def on_ping_finish(self):
        self.reset_test_controls()

    def closeEvent(self, event):
        if self.ping_worker and self.ping_worker.isRunning():
            self.ping_worker.running = False
            self.ping_worker.wait(500)
        super().closeEvent(event)


# ==========================================
# پنجره اصلی برنامه
# ==========================================
class MainApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowIcon(QIcon("logo.ico"))

        # رفرنس پنل‌های متصل به پنجره اصلی
        self.ping_panel = None
        self.traffic_panel = None
        self.bottom_panel = None

        if PORTABLE_MODE:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            self.data_file = os.path.join(base_dir, "dns_data.json")
        else:
            app_data_path = os.path.join(os.getenv("APPDATA", os.path.expanduser("~")), "ChampDnsPOW")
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
                "NextDNS": ["45.90.28.0", "45.90.30.0"],
            }
        }

        self.app_data = self.load_data()
        loaded_categories = self.app_data.get("categories", {})

        self.categories = {cat: items.copy() for cat, items in self.default_categories.items()}
        for cat, dns_dict in loaded_categories.items():
            if cat not in self.categories:
                self.categories[cat] = dns_dict
            else:
                for dns_name, ips in dns_dict.items():
                    if dns_name not in self.default_categories[cat]:
                        self.categories[cat][dns_name] = ips

        self.lang = self.app_data.get("language", "en")
        self.last_cat = self.app_data.get("last_category", "Default")
        self.last_dns = self.app_data.get("last_dns", "Google")
        self.last_int = self.app_data.get("last_adapter", "Wi-Fi")

        self.texts = LANG[self.lang]

        self.init_ui()
        self.apply_direction()
        self.update_texts()
        self.load_categories()
        self.get_adapters()

    def apply_direction(self):
        direction = (
            Qt.LayoutDirection.RightToLeft if self.lang == "fa" else Qt.LayoutDirection.LeftToRight
        )
        self.setLayoutDirection(direction)

    def init_ui(self):
        self.setWindowTitle(self.texts["title"])
        self.setMinimumSize(390, 520)
        self.resize(430, 560)

        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        l_layout = QVBoxLayout(main_widget)
        l_layout.setContentsMargins(20, 18, 20, 14)
        l_layout.setSpacing(12)

        # بنر هشدار دسترسی ادمین
        self.admin_warning = QLabel(self.texts["admin_warn"])
        self.admin_warning.setObjectName("AdminBanner")
        self.admin_warning.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.admin_warning.setWordWrap(True)
        self.admin_warning.setVisible(not is_admin())
        l_layout.addWidget(self.admin_warning)

        # هدر برنامه
        h_lay = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(1)

        self.lbl_logo = QLabel("CHAMP DNS POW")
        self.lbl_logo.setStyleSheet(
            f"color: {NEON_GREEN}; font-size: 20px; font-weight: 800; letter-spacing: 0.5px;"
        )

        self.lbl_sub = QLabel("Smart DNS & Network Toolkit")
        self.lbl_sub.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 10px;")

        title_box.addWidget(self.lbl_logo)
        title_box.addWidget(self.lbl_sub)

        self.btn_set = QPushButton()
        self.btn_set.setObjectName("TopBtn")
        self.btn_set.clicked.connect(self.toggle_settings_panel)

        h_lay.addLayout(title_box)
        h_lay.addStretch()
        h_lay.addWidget(self.btn_set)
        l_layout.addLayout(h_lay)

        # کارت انتخاب دسته‌بندی، آداپتور و DNS
        config_card = QFrame()
        config_card.setObjectName("PanelFrame")
        apply_card_shadow(config_card)
        c_layout = QVBoxLayout(config_card)
        c_layout.setContentsMargins(14, 14, 14, 14)
        c_layout.setSpacing(10)

        g_lay = QGridLayout()
        g_lay.setHorizontalSpacing(10)
        g_lay.setVerticalSpacing(5)

        self.lbl_cat = QLabel()
        self.lbl_cat.setObjectName("SectionLabel")
        self.combo_cat = QComboBox()
        self.combo_cat.currentTextChanged.connect(self.on_cat_change)

        self.lbl_adp = QLabel()
        self.lbl_adp.setObjectName("SectionLabel")
        self.combo_adp = QComboBox()

        g_lay.addWidget(self.lbl_cat, 0, 0)
        g_lay.addWidget(self.lbl_adp, 0, 1)
        g_lay.addWidget(self.combo_cat, 1, 0)
        g_lay.addWidget(self.combo_adp, 1, 1)

        c_layout.addLayout(g_lay)

        dns_header = QHBoxLayout()
        self.lbl_dns = QLabel()
        self.lbl_dns.setObjectName("SectionLabel")
        self.lbl_ip = QLabel("-  |  -")
        self.lbl_ip.setObjectName("IpBadge")
        dns_header.addWidget(self.lbl_dns)
        dns_header.addStretch()
        dns_header.addWidget(self.lbl_ip)

        self.combo_dns = QComboBox()
        self.combo_dns.currentTextChanged.connect(self.on_dns_change)

        c_layout.addLayout(dns_header)
        c_layout.addWidget(self.combo_dns)
        l_layout.addWidget(config_card)

        # نوار ابزارهای جانبی (بدون ایموجی، متصل به اطراف پنجره اصلی)
        tool_lay = QHBoxLayout()
        tool_lay.setSpacing(8)

        self.btn_test = QPushButton()
        self.btn_test.setObjectName("ToolBtn")
        self.btn_test.clicked.connect(self.toggle_ping_panel)

        self.btn_mon = QPushButton()
        self.btn_mon.setObjectName("ToolBtn")
        self.btn_mon.clicked.connect(self.toggle_traffic_panel)

        self.btn_dev = QPushButton()
        self.btn_dev.setObjectName("ToolBtn")
        self.btn_dev.clicked.connect(self.toggle_dev_panel)

        tool_lay.addWidget(self.btn_test)
        tool_lay.addWidget(self.btn_mon)
        tool_lay.addWidget(self.btn_dev)
        l_layout.addLayout(tool_lay)

        # کارت وضعیت و کنترل اتصال
        status_frame = QFrame()
        status_frame.setObjectName("PanelFrame")
        apply_card_shadow(status_frame)
        s_layout = QVBoxLayout(status_frame)
        s_layout.setContentsMargins(14, 14, 14, 12)
        s_layout.setSpacing(10)

        status_row = QHBoxLayout()
        status_row.addStretch()
        self.status_dot = StatusIndicatorDot()
        self.status_dot.set_state_color("#6C7286")
        self.lbl_status = QLabel()
        self.lbl_status.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 13px; font-weight: 700;")
        status_row.addWidget(self.status_dot)
        status_row.addWidget(self.lbl_status)
        status_row.addStretch()
        s_layout.addLayout(status_row)

        btn_lay2 = QHBoxLayout()
        btn_lay2.setSpacing(10)

        self.btn_conn = QPushButton()
        self.btn_conn.setObjectName("ConnectBtn")
        self.btn_conn.clicked.connect(self.connect_dns)

        self.btn_disc = QPushButton()
        self.btn_disc.setObjectName("DisconnectBtn")
        self.btn_disc.clicked.connect(self.disconnect_dns)

        btn_lay2.addWidget(self.btn_conn, stretch=2)
        btn_lay2.addWidget(self.btn_disc, stretch=1)
        s_layout.addLayout(btn_lay2)

        self.btn_add = QPushButton()
        self.btn_add.setObjectName("AddBtn")
        self.btn_add.clicked.connect(self.toggle_add_panel)
        s_layout.addWidget(self.btn_add)

        self.btn_del = QPushButton()
        self.btn_del.setObjectName("DeleteBtn")
        self.btn_del.clicked.connect(self.delete_dns)
        s_layout.addWidget(self.btn_del, alignment=Qt.AlignmentFlag.AlignCenter)

        l_layout.addWidget(status_frame)
        l_layout.addStretch()

        self.lbl_footer = QLabel()
        self.lbl_footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_footer.setStyleSheet("color: #5C6275; font-size: 10px;")
        l_layout.addWidget(self.lbl_footer)

    def _set_btn_active(self, btn: QPushButton, active: bool):
        btn.setProperty("active", "true" if active else "false")
        btn.style().unpolish(btn)
        btn.style().polish(btn)

    def _sync_all_docked_panels(self):
        if self.ping_panel and self.ping_panel.isVisible():
            self.ping_panel.sync_position()
        if self.traffic_panel and self.traffic_panel.isVisible():
            self.traffic_panel.sync_position()
        if self.bottom_panel and self.bottom_panel.isVisible():
            self.bottom_panel.sync_position()

    def moveEvent(self, event):
        super().moveEvent(event)
        self._sync_all_docked_panels()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._sync_all_docked_panels()

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.Type.WindowStateChange:
            if self.isMinimized():
                for p in (self.ping_panel, self.traffic_panel, self.bottom_panel):
                    if p and p.isVisible():
                        p.hide()
            else:
                for p in (self.ping_panel, self.traffic_panel, self.bottom_panel):
                    if p and not p.isVisible():
                        p.show()
                self._sync_all_docked_panels()

    def _close_bottom_panel(self):
        if self.bottom_panel:
            old = self.bottom_panel
            self.bottom_panel = None
            old.animated_close()
        self._set_btn_active(self.btn_set, False)
        self._set_btn_active(self.btn_dev, False)

    # ------------------------------------------
    # کنترل باز و بسته شدن پنل‌های متصل با انیمیشن
    # ------------------------------------------
    def toggle_ping_panel(self):
        """باز/بسته کردن پنل تست پینگ در سمت چپ پنجره اصلی"""
        if self.ping_panel and self.ping_panel.isVisible():
            self.ping_panel.animated_close()
            return

        self.ping_panel = PingTestDialog(
            self, self.categories, self.combo_cat.currentText(), self.lang
        )
        self.ping_panel.closed_signal.connect(self._on_ping_closed)
        self._set_btn_active(self.btn_test, True)
        self.ping_panel.show_docked()

    def _on_ping_closed(self):
        self.ping_panel = None
        self._set_btn_active(self.btn_test, False)

    def toggle_traffic_panel(self):
        """باز/بسته کردن پنل ترافیک زنده در سمت راست پنجره اصلی"""
        if self.traffic_panel and self.traffic_panel.isVisible():
            self.traffic_panel.animated_close()
            return

        self.traffic_panel = TrafficMonitorDialog(self, self.lang)
        self.traffic_panel.closed_signal.connect(self._on_traffic_closed)
        self._set_btn_active(self.btn_mon, True)
        self.traffic_panel.show_docked()
        # پنل سازنده با انیمیشن به زیر مانیتورینگ منتقل شود.
        if isinstance(self.bottom_panel, DeveloperDockedPanel) and self.bottom_panel.isVisible():
            self.bottom_panel.animate_to_target(300)
        self._sync_all_docked_panels()

    def _on_traffic_closed(self):
        self.traffic_panel = None
        self._set_btn_active(self.btn_mon, False)
        # پس از بسته‌شدن کامل مانیتورینگ، پنل سازنده نرم به موقعیت بالایی برگردد.
        if self.bottom_panel and isinstance(self.bottom_panel, DeveloperDockedPanel):
            self.bottom_panel.animate_to_target(300)

    def toggle_settings_panel(self):
        """باز/بسته کردن پنل تنظیمات متصل به پایین پنجره اصلی"""
        was_settings = isinstance(self.bottom_panel, SettingsDockedPanel) and self.bottom_panel.isVisible()
        self._close_bottom_panel()
        if was_settings:
            return

        panel = SettingsDockedPanel(self, self.categories.keys(), self.lang)
        panel.settings_saved.connect(self._on_settings_saved)
        panel.closed_signal.connect(lambda: self._set_btn_active(self.btn_set, False))
        self.bottom_panel = panel
        self._set_btn_active(self.btn_set, True)
        panel.show_docked()

    def toggle_add_panel(self):
        """باز/بسته کردن پنل افزودن DNS متصل به پایین پنجره اصلی"""
        was_add = isinstance(self.bottom_panel, AddDnsDockedPanel) and self.bottom_panel.isVisible()
        self._close_bottom_panel()
        if was_add:
            return

        panel = AddDnsDockedPanel(self, self.categories.keys(), self.lang)
        panel.dns_added.connect(self._on_dns_added)
        self.bottom_panel = panel
        panel.show_docked()

    def toggle_dev_panel(self):
        """باز/بسته کردن پنل سازنده؛ زیر مانیتورینگ یا بالای سمت راست پنجره اصلی"""
        was_dev = isinstance(self.bottom_panel, DeveloperDockedPanel) and self.bottom_panel.isVisible()
        self._close_bottom_panel()
        if was_dev:
            return

        panel = DeveloperDockedPanel(self, self.lang)
        panel.closed_signal.connect(lambda: self._set_btn_active(self.btn_dev, False))
        self.bottom_panel = panel
        self._set_btn_active(self.btn_dev, True)
        panel.show_docked()

    def _on_dns_added(self, data: dict):
        c = data["cat"]
        if c not in self.categories:
            self.categories[c] = {}
        self.categories[c][data["name"]] = [data["dns1"], data["dns2"]]
        self.save_data()
        self.load_categories()
        self.combo_cat.setCurrentText(c)
        self.combo_dns.setCurrentText(data["name"])
        QMessageBox.information(self, "OK", self.texts["msg_added"])

    def _on_settings_saved(self, selected_lang: str, deleted_cat):
        if deleted_cat and deleted_cat in self.categories:
            del self.categories[deleted_cat]
        if selected_lang != self.lang:
            self.lang = selected_lang
            self.texts = LANG[self.lang]
            self.apply_direction()
            self.update_texts()
            self.admin_warning.setVisible(not is_admin())
            if self.ping_panel and self.ping_panel.isVisible():
                self.ping_panel.close()
                self.toggle_ping_panel()
            if self.traffic_panel and self.traffic_panel.isVisible():
                self.traffic_panel.close()
                self.toggle_traffic_panel()
        self.save_data()
        self.load_categories()

    def showEvent(self, event):
        """انیمیشن نرم ورود پنجره اصلی هنگام اجرا"""
        super().showEvent(event)
        if not getattr(self, "_intro_played", False):
            self._intro_played = True
            self.setWindowOpacity(0.0)
            self._intro_anim = QPropertyAnimation(self, b"windowOpacity")
            self._intro_anim.setDuration(260)
            self._intro_anim.setStartValue(0.0)
            self._intro_anim.setEndValue(1.0)
            self._intro_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            self._intro_anim.start()

    def update_texts(self):
        t = self.texts
        self.setWindowTitle(t["title"])
        self.btn_set.setText(t["settings"])
        self.lbl_cat.setText(t["category"])
        self.lbl_adp.setText(t["adapter"])
        self.lbl_dns.setText(t["dns"])
        self.btn_test.setText(t["test_btn"])
        self.btn_mon.setText(t["monitor_btn"])
        self.btn_dev.setText(t["dev_btn"])
        self.lbl_status.setText(t["status_inactive"])
        self.btn_conn.setText(t["connect"])
        self.btn_disc.setText(t["disconnect"])
        self.btn_add.setText(t["add_dns"])
        self.btn_del.setText(t["delete_dns"])
        self.lbl_footer.setText(t["footer"])
        self.admin_warning.setText(t["admin_warn"])

    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if "categories" not in data:
                        data["categories"] = {}
                    if "Default" not in data["categories"]:
                        data["categories"]["Default"] = self.default_categories["Default"]
                    return data
            except Exception:
                pass
        return {}

    def save_data(self):
        data = {
            "categories": self.categories,
            "language": self.lang,
            "last_category": self.combo_cat.currentText(),
            "last_dns": self.combo_dns.currentText(),
            "last_adapter": self.combo_adp.currentData(),
        }
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except Exception:
            pass

    def load_categories(self):
        self.combo_cat.blockSignals(True)
        self.combo_cat.clear()
        self.combo_cat.addItems(self.categories.keys())
        self.combo_cat.blockSignals(False)

        if self.last_cat in self.categories:
            self.combo_cat.setCurrentText(self.last_cat)
        self.on_cat_change(self.combo_cat.currentText())

    def on_cat_change(self, cat):
        if not cat or cat not in self.categories:
            return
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
            s = ips[1] if len(ips) > 1 and ips[1] else "-"
            self.lbl_ip.setText(f"{p}  |  {s}")
        self.save_data()

    def get_adapters(self):
        self.combo_adp.blockSignals(True)
        self.combo_adp.clear()
        try:
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            res = subprocess.check_output(
                "netsh interface show interface",
                shell=True,
                text=True,
                startupinfo=startupinfo,
            )
            for line in res.splitlines():
                if "Connected" in line or "Disconnected" in line:
                    parts = line.split("  ")
                    name = [p for p in parts if p.strip()][-1].strip()
                    self.combo_adp.addItem(name, userData=name)
        except Exception:
            self.combo_adp.addItem("Wi-Fi", userData="Wi-Fi")
            self.combo_adp.addItem("Ethernet", userData="Ethernet")

        for i in range(self.combo_adp.count()):
            if self.combo_adp.itemData(i) == self.last_int:
                self.combo_adp.setCurrentIndex(i)
                break
        self.combo_adp.blockSignals(False)

    def delete_dns(self):
        cat = self.combo_cat.currentText()
        dns = self.combo_dns.currentText()
        if cat == "Default":
            QMessageBox.warning(self, "Error", self.texts["msg_del_def"])
            return

        reply = QMessageBox.question(
            self,
            self.texts["delete_dns"],
            f"{self.texts['msg_sure']} {dns}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            del self.categories[cat][dns]
            self.save_data()
            self.load_categories()

    def run_ps_cmd(self, cmd):
        sinfo = subprocess.STARTUPINFO()
        sinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        try:
            full_cmd = f'powershell -Command "{cmd}"'
            subprocess.run(full_cmd, check=True, startupinfo=sinfo, shell=True)
            return True
        except Exception:
            return False

    def connect_dns(self):
        if not is_admin():
            QMessageBox.critical(self, "Error", self.texts["err_admin"])
            return

        cat = self.combo_cat.currentText()
        name = self.combo_dns.currentText()
        adp = self.combo_adp.currentData()

        if not adp or cat not in self.categories or name not in self.categories[cat]:
            return

        ips = self.categories[cat][name]
        p = ips[0]
        s = ips[1] if len(ips) > 1 and ips[1].strip() != "" else None

        self.status_dot.set_state_color(WARNING_AMBER)
        self.lbl_status.setText(self.texts["status_connecting"])
        self.lbl_status.setStyleSheet(f"color: {WARNING_AMBER}; font-size: 13px; font-weight: 700;")
        QApplication.processEvents()

        if s:
            ps_command = f"Set-DnsClientServerAddress -InterfaceAlias '{adp}' -ServerAddresses {p},{s}"
        else:
            ps_command = f"Set-DnsClientServerAddress -InterfaceAlias '{adp}' -ServerAddresses {p}"

        if self.run_ps_cmd(ps_command):
            self.status_dot.set_state_color(NEON_GREEN)
            self.lbl_status.setText(f"{self.texts['status_active']} {name}")
            self.lbl_status.setStyleSheet(f"color: {NEON_GREEN}; font-size: 13px; font-weight: 800;")
            self.btn_conn.setEnabled(False)
            self.btn_disc.setEnabled(True)
        else:
            self.status_dot.set_state_color(DANGER_RED)
            self.lbl_status.setText(self.texts["status_error"])
            self.lbl_status.setStyleSheet("color: #FF5C72; font-size: 13px; font-weight: 700;")
            QMessageBox.critical(self, "Error", self.texts["err_admin"])

    def disconnect_dns(self):
        if not is_admin():
            QMessageBox.critical(self, "Error", self.texts["err_admin"])
            return

        adp = self.combo_adp.currentData()
        if not adp:
            return

        self.status_dot.set_state_color(WARNING_AMBER)
        self.lbl_status.setText(self.texts["status_disconnecting"])
        self.lbl_status.setStyleSheet(f"color: {WARNING_AMBER}; font-size: 13px; font-weight: 700;")
        QApplication.processEvents()

        ps_command = f"Set-DnsClientServerAddress -InterfaceAlias '{adp}' -ResetServerAddresses"

        if self.run_ps_cmd(ps_command):
            self.status_dot.set_state_color("#6C7286")
            self.lbl_status.setText(self.texts["status_inactive"])
            self.lbl_status.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 13px; font-weight: 700;")
            self.btn_conn.setEnabled(True)
            self.btn_disc.setEnabled(False)
        else:
            self.status_dot.set_state_color(DANGER_RED)
            self.lbl_status.setText(self.texts["status_error"])
            self.lbl_status.setStyleSheet("color: #FF5C72; font-size: 13px; font-weight: 700;")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    app.setFont(QFont("Segoe UI", 9))
    win = MainApp()
    win.show()
    sys.exit(app.exec())