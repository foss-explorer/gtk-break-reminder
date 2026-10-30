# Python GTK Break Reminder

A lightweight, distraction-free, strict full-screen break overlay for Linux desktop environments (optimized for GNOME/Wayland). Built in native GTK3 Python, it enforces screen breaks with zero background resource consumption by delegating scheduling entirely to `systemd` user timers.

## Features

- **Strict Full-Screen Overlay:** Covers all display outputs, grabs focus, and blocks escape hotkeys (`Esc`, `Alt+F4`).
- **One-Time Postpone Button:** Allows a single 10-minute postponement per break cycle. Once used, subsequent break overlays become non-dismissable until the countdown finishes.
- **Zero Idle Resource Usage:** Uses `systemd` user timers instead of persistent background polling daemons. Consumes **0 MB RAM** and **0% CPU** when inactive.
- **Native GTK3 Integration:** Smooth performance without heavy Electron or WebKit dependencies.

---

## Prerequisites

Ensure you have Python 3 and GTK 3 PyGObject bindings installed on your system.

* **openSUSE:** `sudo zypper install python3-gobject gtk3`
* **Fedora:** `sudo dnf install python3-gobject gtk3`
* **Arch Linux:** `sudo pacman -S python-gobject gtk3`
* **Debian/Ubuntu:** `sudo apt install python3-gi gi-typelib-Gtk-3.0`

---

## Installation

### 1. Clone the Repository & Install Script

```bash
git clone [https://codeberg.org/your-username/python-gtk-break-reminder.git](https://codeberg.org/your-username/python-gtk-break-reminder.git)
cd python-gtk-break-reminder

# Copy script to your user local bin directory
mkdir -p ~/.local/bin
cp break-overlay.py ~/.local/bin/break-overlay.py
chmod +x ~/.local/bin/break-overlay.py

```

### 2. Set Up Systemd User Automation

Configure the break interval (default: **5-minute break every 40 minutes**).

#### A. Create the Systemd Service File

```bash
mkdir -p ~/.config/systemd/user

cat << 'EOF' > ~/.config/systemd/user/strict-break.service
[Unit]
Description=Strict Fullscreen Break Overlay

[Service]
Type=simple
ExecStart=/usr/bin/python3 %h/.local/bin/break-overlay.py 300
EOF

```

#### B. Create the Systemd Timer File

```bash
cat << 'EOF' > ~/.config/systemd/user/strict-break.timer
[Unit]
Description=Trigger Strict Break Overlay Every 40 Minutes

[Timer]
OnActiveSec=40min
OnUnitActiveSec=40min

[Install]
WantedBy=timers.target
EOF

```

#### C. Enable and Start the Timer

```bash
systemctl --user daemon-reload
systemctl --user enable --now strict-break.timer

```

---

## Management & Usage Commands

* **Check Next Scheduled Break:**
```bash
systemctl --user list-timers strict-break.timer

```


* **Manually Test Break Overlay (e.g., 60 Seconds Test):**
```bash
~/.local/bin/break-overlay.py 60

```


* **Temporarily Pause Timer (e.g., During Presentations/Meetings):**
```bash
systemctl --user stop strict-break.timer

```


* **Resume Timer:**
```bash
systemctl --user start strict-break.timer

```



---

## License

This project is licensed under the **GNU General Public License v3.0 or later** (`GPL-3.0-or-later`).