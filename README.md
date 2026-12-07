# Champ DNS Changer

A lightweight, modern, and powerful **Windows DNS changer** built with Python and CustomTkinter. Champ DNS Changer allows you to switch, add, and manage DNS servers with a clean neon-style UI — fast, offline, and without unnecessary complexity.

---

## ✨ Features

* ⚡ **One‑click DNS change** (Connect / Reset to Default)
* 🌐 **Automatic network adapter detection** (Wi‑Fi / Ethernet)
* 📋 **Built‑in popular DNS providers**

  * Google
  * Cloudflare
  * OpenDNS
  * Quad9
  * AdGuard
  * Iranian DNS providers (Shecan, Electro, 403, Radar)
* ➕ **Add custom DNS servers manually**
* 🗑️ **Delete custom DNS entries** (defaults are protected)
* 💾 **Auto‑save last DNS & network adapter**
* 🎨 **Dark neon UI** (modern & minimal)
* 📴 **Fully offline** (no API, no tracking)
* 🔐 **Runs using native Windows `netsh` commands**

---

## 🖥️ Preview & UI

Champ DNS Changer is designed to be:

* Simple for normal users
* Powerful enough for advanced users
* Safe by default

The interface clearly shows:

* Current DNS status
* Selected adapter
* Active DNS IPs

---

## 🧠 How It Works

* Uses **Python + CustomTkinter** for the UI
* DNS changes are applied via native Windows commands:

```bash
netsh interface ip set dns
```

* All user data is stored locally in:

```text
dns_data.json
```

No background services. No hidden processes.

---

## 📂 Project Structure

```
main.py           # Main application
 dns_data.json    # Saved DNS configs (auto‑generated)
 README.md        # Documentation
```

> The app must be run as **Administrator** to change system DNS settings.

---

## 🚀 Usage

1. Download or clone the repository
2. Run the app **as Administrator**
3. Select your network adapter
4. Choose a DNS provider or add your own
5. Click **Connect**

To revert back to system default DNS:

* Click **Default (Disconnect)**

---

## ⚠️ Notes & Warnings

* Administrator access is required
* DNS changes affect the selected network adapter only
* Default DNS entries cannot be deleted (for safety)

---

## 🛠️ Customization

You can easily:

* Add more default DNS providers in the source code
* Change colors and theme
* Package the app as a single-file EXE using PyInstaller:

```powershell
pyinstaller --noconfirm --clean --onefile --windowed --uac-admin --name ChampDnsChanger --icon logo.png --add-data "logo.png;." main.py
```

The command bundles `logo.png` for the application window and taskbar icon, uses it as the EXE icon, and requests administrator access when the EXE starts. Run it from the project directory; PyInstaller and the project dependencies must already be installed.

---

## 📜 License

This project is licensed under the **MIT License**.

You are free to:

* Use
* Modify
* Distribute
* Commercialize

With proper attribution.

---

## 👤 Author

Developed by **Champion Studio**

* GitHub: [https://github.com/wtfchampion](https://github.com/wtfchampion)
* Telegram: [https://t.me/Champ_Studio](https://t.me/Champ_Studio)
* Instagram: [https://instagram.com/wtf.champion](https://instagram.com/wtf.champion)

---

## ⭐ Support

If you like this project:

* ⭐ Star the repository
* 🍴 Fork it
* 🧠 Share ideas or improvements

Your support keeps the project alive 🚀
