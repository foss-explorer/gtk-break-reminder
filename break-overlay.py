#!/usr/bin/env python3
import os
import sys

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GtkLayerShell", "0.1")

from gi.repository import Gdk, GLib, Gtk, GtkLayerShell

STATE_FILE = os.path.expanduser("~/.cache/break_overlay_postponed.state")


class BreakOverlay(Gtk.Window):
    def __init__(self, duration_seconds):
        super().__init__(title="Strict Break Overlay")
        self.remaining = duration_seconds
        self.postponed = os.path.exists(STATE_FILE)

        # Wayland layer-shell overlay, stretched across the output
        GtkLayerShell.init_for_window(self)
        GtkLayerShell.set_layer(self, GtkLayerShell.Layer.OVERLAY)
        for edge in (
            GtkLayerShell.Edge.TOP,
            GtkLayerShell.Edge.BOTTOM,
            GtkLayerShell.Edge.LEFT,
            GtkLayerShell.Edge.RIGHT,
        ):
            GtkLayerShell.set_anchor(self, edge, True)

        # Keep the window's own key handler usable.
        # GtkLayerShell.set_keyboard_interactivity(self, True)
        GtkLayerShell.set_keyboard_mode(self, GtkLayerShell.KeyboardMode.EXCLUSIVE)

        # Styling
        css = b"""
        window {
            background-color: #0d0f12;
        }
        label {
            color: #ffffff;
            font-size: 32px;
            font-weight: bold;
            font-family: sans-serif;
        }
        label.timer {
            color: #3584e4;
            font-size: 72px;
            margin-top: 20px;
            margin-bottom: 20px;
        }
        button.postpone-btn {
            background-image: none;
            background-color: #262a33;
            color: #f6f5f4;
            border: 1px solid #3d4251;
            border-radius: 8px;
            font-size: 18px;
            padding: 12px 24px;
            margin-top: 10px;
        }
        button.postpone-btn:hover {
            background-color: #3584e4;
            color: #ffffff;
        }
        """
        provider = Gtk.CssProvider()
        provider.load_from_data(css)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        # Layout Setup
        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        vbox.set_valign(Gtk.Align.CENTER)
        vbox.set_halign(Gtk.Align.CENTER)

        self.label_msg = Gtk.Label(label="Time to step away from the screen!")
        self.label_timer = Gtk.Label(label=self.format_time(self.remaining))
        self.label_timer.get_style_context().add_class("timer")

        vbox.pack_start(self.label_msg, False, False, 0)
        vbox.pack_start(self.label_timer, False, False, 0)

        # One-time Postpone Button
        if not self.postponed:
            self.postpone_btn = Gtk.Button(label="Postpone 10 Minutes (Single Use)")
            self.postpone_btn.get_style_context().add_class("postpone-btn")
            self.postpone_btn.connect("clicked", self.on_postpone_clicked)
            vbox.pack_start(self.postpone_btn, False, False, 0)

        self.add(vbox)

        # Intercept inputs
        self.connect("key-press-event", self.on_key_press)

        # Start Countdown Timer
        GLib.timeout_add_seconds(1, self.update_timer)

    def format_time(self, seconds):
        mins, secs = divmod(seconds, 60)
        return f"{mins:02d}:{secs:02d}"

    def update_timer(self):
        self.remaining -= 1
        if self.remaining <= 0:
            # Clear postponed state on completion so next scheduled break gets a postpone option
            if os.path.exists(STATE_FILE):
                os.remove(STATE_FILE)
            Gtk.main_quit()
            return False
        self.label_timer.set_text(self.format_time(self.remaining))
        return True

    def on_postpone_clicked(self, widget):
        # Record that postpone was used for this cycle
        with open(STATE_FILE, "w") as f:
            f.write("postponed")

        # Schedule next break trigger in 10 minutes (600 seconds)
        os.system(
            "systemd-run --user --on-active=10m ~/.local/bin/break-overlay.py 300"
        )

        # Close current overlay
        Gtk.main_quit()

    def on_key_press(self, widget, event):
        # Block escape / closing hotkeys
        return True


if __name__ == "__main__":
    duration = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    win = BreakOverlay(duration)
    win.show_all()
    Gtk.main()
