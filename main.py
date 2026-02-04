import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import subprocess
import json
import os
import sys
import ctypes
import webbrowser  # برای باز کردن لینک‌ها
from functools import partial

# --- تنظیمات ظاهری و رنگ‌ها ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("green")

# رنگ‌های اختصاصی نئونی
NEON_GREEN = "#39FF14"
DARK_BG = "#121212"
DARK_SEC = "#1E1E1E"
TEXT_COLOR = "#FFFFFF"
LINK_COLOR = "#00BFFF"  # رنگ آبی برای لینک‌ها

class DNSChangerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # بررسی دسترسی ادمین
        if not self.is_admin():
            messagebox.showwarning("دسترسی محدود", "لطفاً برنامه را به صورت Run as Administrator اجرا کنید تا بتواند DNS را تغییر دهد.")

        # تنظیمات پنجره اصلی (کوتاه‌تر شد ~20px)
        self.title("Champ Dns POW")
        self.geometry("450x680")  # <-- از 750 به 730 کاهش یافت
        self.resizable(False, False)
        self.configure(fg_color=DARK_BG)

        # فایل ذخیره دیتا
        self.data_file = "dns_data.json"

        # تعریف دی‌ان‌اس‌های پیش‌فرض
        self.default_dns_items = {
            "Google": ["8.8.8.8", "8.8.4.4"],
            "Cloudflare": ["1.1.1.1", "1.0.0.1"],
            "Shecan (Ir)": ["178.22.122.100", "185.51.200.2"],
            "Electro (Ir)": ["78.157.42.100", "78.157.42.101"],
            "403 Online (Ir)": ["10.202.10.202", "10.202.10.102"],
            "Radar Game (Ir)": ["10.202.10.10", "10.202.10.11"],
            "OpenDNS": ["208.67.222.222", "208.67.220.220"],
            "Quad9": ["9.9.9.9", "149.112.112.112"],
            "AdGuard": ["94.140.14.14", "94.140.15.15"]
        }

        # بارگذاری تنظیمات و داده‌ها
        self.app_data = self.load_data()
        self.dns_list = self.app_data.get("items", {})

        # بازیابی آخرین انتخاب‌ها
        self.last_dns = self.app_data.get("last_selected_dns", "Google")
        self.last_interface = self.app_data.get("last_interface", "Wi-Fi")

        # متغیر پنجره سازنده
        self.dev_popup = None

        # ساخت رابط کاربری
        self.create_widgets()
        self.get_active_adapters()

        # اعمال آخرین انتخاب‌ها در UI
        if hasattr(self, "adapter_combo") and self.last_interface in getattr(self.adapter_combo, "_values", []):
            self.adapter_combo.set(self.last_interface)

        self.update_dns_dropdown()

    def is_admin(self):
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False

    def create_widgets(self):
        # --- هدر ---
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(pady=14, padx=10, fill="x")

        title_container = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        title_container.pack(fill="x")

        self.logo_label = ctk.CTkLabel(
            title_container,
            text="Champ Dns POW",
            font=("Roboto Medium", 22, "bold"),
            text_color=NEON_GREEN
        )
        self.logo_label.pack(side="left", padx=(6, 10))

        # دکمه سازنده در هدر (وقتی زده شد پنجره باز میشه)
        self.dev_btn = ctk.CTkButton(
            title_container,
            text="Developer ▾",
            width=120,
            height=30,
            fg_color=DARK_SEC,
            hover_color="#2a2a2a",
            font=("Arial", 11, "bold"),
            command=self.show_dev_info
        )
        self.dev_btn.pack(side="right")

        # --- وضعیت فعلی ---
        self.status_frame = ctk.CTkFrame(self, fg_color=DARK_SEC, corner_radius=15, border_width=1, border_color=NEON_GREEN)
        self.status_frame.pack(pady=10, padx=20, fill="x")

        self.status_label = ctk.CTkLabel(self.status_frame, text="وضعیت: غیرفعال", text_color="gray", font=("Arial", 14))
        self.status_label.pack(pady=12)

        # --- انتخاب آداپتور شبکه ---
        self.adapter_label = ctk.CTkLabel(self, text="انتخاب شبکه (Wi-Fi/Ethernet):", text_color="white", font=("Arial", 12))
        self.adapter_label.pack(pady=(8, 0))

        self.adapter_combo = ctk.CTkComboBox(
            self,
            values=["Wi-Fi", "Ethernet"],
            fg_color=DARK_SEC,
            border_color="gray",
            button_color=NEON_GREEN,
            button_hover_color="#32CD32",
            dropdown_fg_color=DARK_SEC,
            text_color="white",
            command=self.save_current_state
        )
        self.adapter_combo.pack(pady=6)

        # --- لیست DNS ها ---
        self.selection_label = ctk.CTkLabel(self, text="انتخاب سرور DNS:", text_color="white", font=("Arial", 12))
        self.selection_label.pack(pady=(12, 0))

        self.dns_combo = ctk.CTkComboBox(
            self,
            values=[],
            fg_color=DARK_SEC,
            border_color="gray",
            button_color=NEON_GREEN,
            button_hover_color="#32CD32",
            dropdown_fg_color=DARK_SEC,
            text_color="white",
            width=250,
            command=self.on_dns_select
        )
        self.dns_combo.pack(pady=6)

        # نمایش آی‌پی‌های انتخاب شده
        self.selected_ip_label = ctk.CTkLabel(self, text="- / -", text_color="gray", font=("Arial", 11))
        self.selected_ip_label.pack(pady=(0, 10))

        # --- دکمه‌های اصلی (روشن/خاموش) ---
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.pack(pady=10)

        self.connect_btn = ctk.CTkButton(
            self.btn_frame,
            text="اتصال (Connect)",
            fg_color=NEON_GREEN,
            text_color="black",
            hover_color="#32CD32",
            font=("Arial", 14, "bold"),
            width=140,
            height=40,
            command=self.connect_dns
        )
        self.connect_btn.grid(row=0, column=0, padx=10)

        self.disconnect_btn = ctk.CTkButton(
            self.btn_frame,
            text="قطع (Default)",
            fg_color="#CF142B",
            text_color="white",
            hover_color="#A00F21",
            font=("Arial", 14, "bold"),
            width=140,
            height=40,
            command=self.disconnect_dns
        )
        self.disconnect_btn.grid(row=0, column=1, padx=10)

        # افزودن افکت هاور برای دکمه‌های اصلی
        self.add_hover_effect(self.connect_btn, NEON_GREEN, "#2fff4a")
        self.add_hover_effect(self.disconnect_btn, "#CF142B", "#e64b5a")

        # --- بخش افزودن دستی ---
        self.add_frame = ctk.CTkFrame(self, fg_color=DARK_SEC, corner_radius=12)
        self.add_frame.pack(pady=16, padx=20, fill="x")

        ctk.CTkLabel(self.add_frame, text="افزودن DNS جدید", font=("Arial", 14, "bold"), text_color=NEON_GREEN).pack(pady=10)

        self.entry_name = ctk.CTkEntry(self.add_frame, placeholder_text="نام (مثلا: Custom)", fg_color=DARK_BG, border_color="gray")
        self.entry_name.pack(pady=6, padx=20, fill="x")

        self.entry_dns1 = ctk.CTkEntry(self.add_frame, placeholder_text="DNS اولیه (مثلا: 8.8.8.8)", fg_color=DARK_BG, border_color="gray")
        self.entry_dns1.pack(pady=6, padx=20, fill="x")

        self.entry_dns2 = ctk.CTkEntry(self.add_frame, placeholder_text="DNS ثانویه (مثلا: 8.8.4.4)", fg_color=DARK_BG, border_color="gray")
        self.entry_dns2.pack(pady=6, padx=20, fill="x")

        self.add_btn = ctk.CTkButton(
            self.add_frame,
            text="افزودن به لیست",
            fg_color="transparent",
            border_width=2,
            border_color=NEON_GREEN,
            text_color=NEON_GREEN,
            hover_color="#1a1a1a",
            command=self.add_dns
        )
        self.add_btn.pack(pady=10)
        self.add_hover_effect(self.add_btn, "transparent", "#163716")

        self.delete_btn = ctk.CTkButton(
            self,
            text="حذف مورد انتخاب شده",
            fg_color="transparent",
            text_color="#FF4444",
            hover_color="#1a1a1a",
            width=140,
            font=("Arial", 10),
            command=self.delete_dns
        )
        self.delete_btn.pack(pady=6)
        self.add_hover_effect(self.delete_btn, "transparent", "#3a1a1a")

        # --- فوتر (کم و جمع و جور) ---
        self.footer_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.footer_frame.pack(side="bottom", pady=10)
        dev_label = ctk.CTkLabel(self.footer_frame, text="© Champion Studio", font=("Arial", 9), text_color="gray")
        dev_label.pack()

    def add_hover_effect(self, widget, normal_color, hover_color):
        # اضافه کردن افکت ساده هاور (تغییر رنگ)
        def on_enter(e):
            try:
                widget.configure(fg_color=hover_color)
            except:
                pass
        def on_leave(e):
            try:
                widget.configure(fg_color=normal_color)
            except:
                pass
        try:
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
        except:
            pass

    def show_dev_info(self):
        # اگر قبلا بازه، بالا بیار و فوکوس کن
        if self.dev_popup and tk.Toplevel.winfo_exists(self.dev_popup):
            try:
                self.dev_popup.lift()
                self.dev_popup.attributes('-topmost', True)
                self.dev_popup.focus_force()
                # بعد از 100ms topmost رو خاموش کن تا رفتار طبیعی حفظ بشه
                self.after(100, lambda: self.dev_popup.attributes('-topmost', False))
                return
            except:
                self.dev_popup = None

        # کوچک پالس رنگ برای دکمه سازنده (حس کلیک)
        try:
            orig_fg = self.dev_btn.cget("fg_color")
        except:
            orig_fg = None
        try:
            self.dev_btn.configure(fg_color="#2e2e2e")
            self.after(140, lambda: self.dev_btn.configure(fg_color=orig_fg if orig_fg else DARK_SEC))
        except:
            pass

        # ساخت پنجره جدید (شروع در بالای صفحه برای اسلاید)
        self.dev_popup = ctk.CTkToplevel(self)
        self.dev_popup.title("Developer")
        w, h = 360, 160

        # محاسبه‌ی موقعیت هدف و موقعیت شروع (شروع بالاتر از هدف برای افکت اسلاید)
        try:
            target_x = self.winfo_x() + (self.winfo_width() - w) // 2
            target_y = self.winfo_y() + (self.winfo_height() - h) // 2
        except:
            # اگر به هر دلیلی نشد، قرار دادن در مرکز صفحه نمایش
            target_x, target_y = 200, 100

        start_y = target_y - 60  # 60 پیکسل بالاتر از هدف

        # قرار دادن اولیه پنجره خارج از مرکز (برای انیمیشن)
        self.dev_popup.geometry(f"{w}x{h}+{target_x}+{start_y}")
        self.dev_popup.resizable(False, False)
        self.dev_popup.configure(fg_color=DARK_SEC)

        # رفتار پنجره: موقتی روی مادر، شفافیت صفر (برای fade-in)، و modal
        self.dev_popup.transient(self)
        self.dev_popup.attributes('-topmost', True)
        try:
            self.dev_popup.attributes('-alpha', 0.0)
        except:
            pass
        # modal (تا پشت نره)
        try:
            self.dev_popup.grab_set()
        except:
            pass

        # محتوای پنجره
        ctk.CTkLabel(self.dev_popup, text="Developed by Champ Studio", font=("Arial", 13, "bold"), text_color=NEON_GREEN).pack(pady=(12, 6))
        links_container = ctk.CTkFrame(self.dev_popup, fg_color="transparent")
        links_container.pack(pady=6, padx=12, fill="x")

        # سه دکمه لینک
        self.create_link_button(links_container, "GitHub", "https://github.com/wtfchampion")
        self.create_link_button(links_container, "Telegram", "https://t.me/Champ_Studio")
        self.create_link_button(links_container, "Instagram", "https://instagram.com/wtf.champion")

        # دکمه بستن که grab رو آزاد و پنجره رو می‌بنده
        #close_btn = ctk.CTkButton(self.dev_popup, text="بستن", width=80, height=30, command=self.close_dev_popup)
        #close_btn.pack(pady=(6, 8))

        # انیمیشن اسلاید + fade-in (تدریجی)
        def animate(step=0, steps=10):
            # محاسبه موقعیت و alpha فعلی
            frac = step / steps
            new_y = int(start_y + (target_y - start_y) * frac)
            try:
                self.dev_popup.geometry(f"+{target_x}+{new_y}")
                self.dev_popup.attributes('-alpha', frac)
            except:
                # اگر attributes پشتیبانی نشد، فقط موقعیت رو آپدیت کن
                try:
                    self.dev_popup.geometry(f"+{target_x}+{new_y}")
                except:
                    pass
            if step < steps:
                self.after(18, lambda: animate(step + 1, steps))
            else:
                # بعد از پایان انیمیشن، topmost رو خاموش کن تا پنجره رفتار طبیعی داشته باشه
                try:
                    self.dev_popup.attributes('-topmost', False)
                except:
                    pass
                try:
                    self.dev_popup.focus_force()
                except:
                    pass

        # شروع انیمیشن
        self.after(10, lambda: animate())

    def close_dev_popup(self):
        # آزادسازی grab و بستن پنجره با یک fade-out ساده
        if not (self.dev_popup and tk.Toplevel.winfo_exists(self.dev_popup)):
            return
        try:
            # fade-out در چند مرحله
            steps = 6
            def fade(step=steps):
                try:
                    self.dev_popup.attributes('-alpha', step / steps)
                except:
                    pass
                if step > 0:
                    self.after(30, lambda: fade(step - 1))
                else:
                    try:
                        self.dev_popup.grab_release()
                    except:
                        pass
                    try:
                        self.dev_popup.destroy()
                    except:
                        pass
            fade()
        except:
            try:
                self.dev_popup.grab_release()
            except:
                pass
            try:
                self.dev_popup.destroy()
            except:
                pass
        finally:
            self.dev_popup = None

    def create_link_button(self, parent, text, url):
        btn = ctk.CTkButton(parent, text=text, width=100, height=30, fg_color=DARK_BG, hover_color="#2a2a2a", command=lambda: webbrowser.open_new(url))
        btn.pack(side="left", padx=8)
        # افکت هاور برای هر دکمه لینک
        self.add_hover_effect(btn, DARK_BG, "#1f1f1f")

    # --- منطق داده‌ها ---
    def load_data(self):
        default_data = {
            "items": self.default_dns_items,
            "last_selected_dns": "Google",
            "last_interface": "Wi-Fi"
        }

        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r") as f:
                    data = json.load(f)

                    if "items" not in data:
                        new_structure = default_data.copy()
                        for k, v in data.items():
                            new_structure["items"][k] = v
                        return new_structure

                    # اطمینان از وجود دیفالت‌ها
                    for k, v in self.default_dns_items.items():
                        if k not in data["items"]:
                            data["items"][k] = v
                    return data
            except:
                return default_data
        return default_data

    def save_data(self):
        data_to_save = {
            "items": self.dns_list,
            "last_selected_dns": self.dns_combo.get() if hasattr(self, "dns_combo") else self.last_dns,
            "last_interface": self.adapter_combo.get() if hasattr(self, "adapter_combo") else self.last_interface
        }
        try:
            with open(self.data_file, "w") as f:
                json.dump(data_to_save, f)
        except Exception as e:
            print(f"Error saving data: {e}")

    def save_current_state(self, event=None):
        self.save_data()

    def update_dns_dropdown(self):
        names = list(self.dns_list.keys())
        try:
            self.dns_combo.configure(values=names)
        except:
            pass

        if self.last_dns in names:
            try:
                self.dns_combo.set(self.last_dns)
                self.on_dns_select(self.last_dns)
            except:
                pass
        elif names:
            try:
                self.dns_combo.set(names[0])
                self.on_dns_select(names[0])
            except:
                pass

    def on_dns_select(self, choice):
        if choice in self.dns_list:
            ips = self.dns_list[choice]
            self.selected_ip_label.configure(text=f"{ips[0]} | {ips[1]}")
            self.save_current_state()

    def add_dns(self):
        name = self.entry_name.get()
        dns1 = self.entry_dns1.get()
        dns2 = self.entry_dns2.get()

        if name and dns1:
            if name in self.default_dns_items:
                messagebox.showerror("خطا", "نمی‌توانید نام DNS های پیش‌فرض را تغییر دهید.")
                return

            self.dns_list[name] = [dns1, dns2 if dns2 else ""]
            self.save_data()
            self.update_dns_dropdown()

            try:
                self.dns_combo.set(name)
                self.on_dns_select(name)
            except:
                pass

            self.entry_name.delete(0, "end")
            self.entry_dns1.delete(0, "end")
            self.entry_dns2.delete(0, "end")
            messagebox.showinfo("موفق", "DNS جدید اضافه شد.")
        else:
            messagebox.showerror("خطا", "نام و DNS اولیه الزامی است.")

    def delete_dns(self):
        selected = self.dns_combo.get()

        if selected in self.default_dns_items:
            messagebox.showwarning("خطا", "امکان حذف DNS های پیش‌فرض (دیفالت) وجود ندارد.")
            return

        if selected in self.dns_list:
            del self.dns_list[selected]
            self.save_data()
            self.update_dns_dropdown()
            messagebox.showinfo("حذف", f"{selected} حذف شد.")

    def get_active_adapters(self):
        try:
            result = subprocess.run(["netsh", "interface", "show", "interface"], capture_output=True, text=True)
            output = result.stdout
            adapters = []
            for line in output.splitlines():
                if "Connected" in line or "Disconnected" in line:
                    parts = line.split()
                    if len(parts) > 3:
                        # سعی در گرفتن نام آداپتور از پسِ فاصله‌های زیاد
                        adapter_name = line.split("   ")[-1].strip()
                        adapters.append(adapter_name)

            if adapters:
                try:
                    self.adapter_combo.configure(values=adapters)
                except:
                    pass
                if self.last_interface in adapters:
                    try:
                        self.adapter_combo.set(self.last_interface)
                    except:
                        pass
                elif "Wi-Fi" in adapters:
                    try:
                        self.adapter_combo.set("Wi-Fi")
                    except:
                        pass
        except Exception as e:
            print(f"Error fetching adapters: {e}")

    # --- منطق تغییر سیستم (ویندوز) ---
    def run_command(self, cmd):
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        try:
            subprocess.run(cmd, check=True, startupinfo=startupinfo, shell=True)
            return True
        except subprocess.CalledProcessError as e:
            print(f"Error: {e}")
            return False

    def connect_dns(self):
        interface = self.adapter_combo.get()
        selected_name = self.dns_combo.get()

        if selected_name not in self.dns_list:
            return

        self.save_data()

        primary = self.dns_list[selected_name][0]
        secondary = self.dns_list[selected_name][1]

        # افکت موقت هنگام اعمال تغییر
        self.status_label.configure(text="در حال اعمال تغییرات...", text_color="yellow")
        self.update()

        cmd1 = f'netsh interface ip set dns name="{interface}" source=static addr={primary}'
        success1 = self.run_command(cmd1)

        if secondary:
            cmd2 = f'netsh interface ip add dns name="{interface}" addr={secondary} index=2'
            self.run_command(cmd2)

        if success1:
            self.status_label.configure(text=f"فعال: {selected_name}", text_color=NEON_GREEN)
            try:
                self.connect_btn.configure(state="disabled", fg_color="gray")
                self.disconnect_btn.configure(state="normal", fg_color="#CF142B")
            except:
                pass
        else:
            self.status_label.configure(text="خطا در تغییر DNS", text_color="red")
            messagebox.showerror("خطا", f"امکان تغییر DNS برای {interface} وجود ندارد.\nلطفا دسترسی ادمین یا نام شبکه را بررسی کنید.")

    def disconnect_dns(self):
        interface = self.adapter_combo.get()

        self.status_label.configure(text="در حال بازنشانی...", text_color="yellow")
        self.update()

        cmd = f'netsh interface ip set dns name="{interface}" source=dhcp'

        if self.run_command(cmd):
            self.status_label.configure(text="وضعیت: غیرفعال (پیش‌فرض)", text_color="gray")
            try:
                self.connect_btn.configure(state="normal", fg_color=NEON_GREEN)
                self.disconnect_btn.configure(state="disabled", fg_color="gray")
            except:
                pass
        else:
            self.status_label.configure(text="خطا در بازنشانی", text_color="red")

if __name__ == "__main__":
    app = DNSChangerApp()
    app.mainloop()
