# Python GTK Break Reminder

A lightweight GTK 3 break reminder for Wayland compositors that support
GTK Layer Shell, including Sway. It displays a timed overlay and uses
systemd user units to schedule breaks.

## Features

- **Wayland layer-shell overlay:** Anchors across the selected output.
- **Timed breaks:** The overlay closes when its countdown finishes.
- **Optional postponement:** The button schedules a break for 10 minutes
  later. Postponement state is stored locally for the current cycle.
- **systemd scheduling:** Uses a user timer rather than a continuously
  running reminder daemon.
- **GTK 3 and Python:** Uses native GTK bindings.

> **Limitations:** This is a break reminder, not a secure screen lock.
> It consumes key events delivered to its window, but cannot reliably
> prevent switching workspaces, using compositor shortcuts, or otherwise
> dismissing or bypassing the overlay. Layer-shell overlays are not
> guaranteed to cover every display unless the program creates a surface
> for each output.

## Compatibility

Requires a Wayland compositor that supports the layer-shell protocol.
Sway is supported. GNOME on Wayland and X11 are not supported by
GTK Layer Shell. Other compositors may or may not support the protocol.

## Prerequisites

Install Python 3, GTK 3, PyGObject, GTK Layer Shell, and its
GObject-introspection bindings. Package names differ between
distributions.

On Debian, for example:

```bash
sudo apt install python3-gi gir1.2-gtk-3.0 gir1.2-gtklayershell-0.1
```

## Installation

### 1. Clone the repository and install the script

```bash
git clone https://codeberg.org/hrithik-c-a/python-gtk-break-reminder.git
cd python-gtk-break-reminder

mkdir -p ~/.local/bin
install -m 755 break-overlay.py ~/.local/bin/break-overlay.py
```

### 2. Set up systemd user automation

The example below schedules a 5-minute break every 40 minutes.

#### Create the service file

```bash
mkdir -p ~/.config/systemd/user

cat > ~/.config/systemd/user/strict-break.service <<'EOF'
[Unit]
Description=GTK Break Reminder

[Service]
Type=simple
ExecStart=/usr/bin/python3 %h/.local/bin/break-overlay.py 300
EOF
```

#### Create the timer file

```bash
cat > ~/.config/systemd/user/strict-break.timer <<'EOF'
[Unit]
Description=Schedule GTK Break Reminder

[Timer]
OnActiveSec=40min
OnUnitActiveSec=40min

[Install]
WantedBy=timers.target
EOF
```

#### Enable and start the timer

```bash
systemctl --user daemon-reload
systemctl --user enable --now strict-break.timer
```

## Management and usage

Check the next scheduled break:

```bash
systemctl --user list-timers strict-break.timer
```

Test the overlay manually for 60 seconds:

```bash
GDK_BACKEND=wayland ~/.local/bin/break-overlay.py 60
```

Pause the timer:

```bash
systemctl --user stop strict-break.timer
```

Resume the timer:

```bash
systemctl --user start strict-break.timer
```

Check service status and logs:

```bash
systemctl --user status strict-break.service
journalctl --user -u strict-break.service
```

## License

This project is licensed under the GNU General Public License v3.0 or later
(`GPL-3.0-or-later`).
