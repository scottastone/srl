import argparse
from srl.app import SerialApp
from serial.tools import list_ports
from rich import print


def main():
    parser = argparse.ArgumentParser(description="Serial Monitor TUI")
    parser.add_argument(
        "port", nargs="?", help="Serial port to connect to (e.g., /dev/ttyUSB0)"
    )
    parser.add_argument(
        "--baudrate", "-b", type=int, default=115200, help="Baud rate (default: 115200)"
    )

    args = parser.parse_args()
    if not args.port:
        ports = list_ports.comports()
        print("Available ports:")
        for i, port in enumerate(ports):
            print(f" {i + 1}: {port.device}")
        try:
            port = ports[int(input("Select a port: ")) - 1].device
        except IndexError:
            print("Invalid port number")
            return
        args.port = port

    app = SerialApp(port=args.port, baudrate=args.baudrate)
    app.run()


if __name__ == "__main__":
    main()
