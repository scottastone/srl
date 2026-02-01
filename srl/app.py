from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, Log
import serial
import threading
import time
from datetime import datetime


class SerialApp(App):
    CSS = """
    Screen {
        layout: vertical;
    }
    
    Log {
        height: 1fr;
        border: solid black;
    }
    
    Input {
        dock: bottom;
        border: solid black;
    }
    """

    BINDINGS = [
        ("d", "toggle_dark", "Toggle dark mode"),
        ("t", "toggle_timestamps", "Toggle timestamps"),
    ]

    def __init__(self, port: str | None, baudrate: int):
        super().__init__()
        self.port = port
        self.baudrate = baudrate
        self.ser: serial.Serial | None = None
        self.running = False
        self.thread: threading.Thread | None = None
        self.timestamps = False

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()
        yield Log(id="serial_log")
        yield Input()
        yield Footer()

    def on_mount(self) -> None:
        """Called when app starts."""
        self.log_widget = self.query_one("#serial_log", Log)

        if self.port:
            self.connect_serial()
        else:
            self.log_widget.write_line(
                "No port specified. Start with arguments or implement a selector."
            )

    def connect_serial(self):
        try:
            self.ser = serial.Serial(self.port, self.baudrate, timeout=0.1)
            self.log_widget.write_line(
                f"Connected to {self.port} at {self.baudrate} baud."
            )
            self.running = True
            self.thread = threading.Thread(target=self.read_serial_loop, daemon=True)
            self.thread.start()
        except Exception as e:
            self.log_widget.write_line(f"Error connecting to {self.port}: {e}")

    def read_serial_loop(self):
        """Background thread to read from serial port."""
        while self.running and self.ser and self.ser.is_open:
            try:
                if self.ser.in_waiting > 0:
                    line = self.ser.readline().decode("utf-8", errors="replace").strip()
                    if line:
                        if self.timestamps:
                            line = f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}: {line}"
                        self.call_from_thread(self.log_widget.write_line, line)
                else:
                    time.sleep(0.01)
            except Exception as e:
                self.call_from_thread(self.log_widget.write_line, f"Read Error: {e}")
                break

    def on_input_submitted(self, message: Input.Submitted) -> None:
        """Handle input submission."""
        user_input = message.value
        self.log_widget.write_line(f"> {user_input}")

        if self.ser and self.ser.is_open:
            try:
                data_to_send = (user_input + "\n").encode("utf-8")
                self.ser.write(data_to_send)
            except Exception as e:
                self.log_widget.write_line(f"Write Error: {e}")
        else:
            self.log_widget.write_line("Not connected.")

        message.input.value = ""  # Clear input

    def on_unmount(self) -> None:
        """Cleanup on exit."""
        self.running = False
        if self.ser and self.ser.is_open:
            self.ser.close()

    # Handle toggling timestamps
    def action_toggle_timestamps(self) -> None:
        """Action called when the 't' key is pressed."""
        self.timestamps = not self.timestamps
