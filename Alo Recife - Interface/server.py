#!/usr/bin/env python3
"""Servidor local do Alô Recife: interface, feedbacks e comunicação serial com Arduino."""
from __future__ import annotations

import json
import os
import queue
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

try:
    import serial
    from serial.tools import list_ports
except ImportError:  # O site e os feedbacks ainda podem funcionar sem PySerial.
    serial = None
    list_ports = None

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DATA_FILE = DATA_DIR / "feedbacks.json"
ARDUINO_CONFIG_FILE = ROOT / "arduino_config.json"
PORT = int(os.environ.get("PORT", "8000"))
HOST = os.environ.get("HOST", "127.0.0.1")
LOCK = threading.Lock()
MAX_BODY = 256_000


def load_arduino_config() -> dict:
    """Lê a configuração da porta. Por padrão, procura automaticamente o CP210x."""
    default = {"port": "auto", "baudrate": 9600, "vendor_id": "10C4", "product_id": "EA60"}
    try:
        config = json.loads(ARDUINO_CONFIG_FILE.read_text(encoding="utf-8"))
        if not isinstance(config, dict):
            raise ValueError("A configuração precisa ser um objeto JSON.")
        default.update(config)
    except FileNotFoundError:
        pass
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"[Arduino] Não foi possível ler arduino_config.json: {error}. Usando configuração padrão.")

    default["port"] = str(os.environ.get("ARDUINO_PORT", default["port"])).strip()
    try:
        default["baudrate"] = int(os.environ.get("ARDUINO_BAUDRATE", default["baudrate"]))
        if default["baudrate"] <= 0:
            raise ValueError("A velocidade serial precisa ser positiva.")
    except (TypeError, ValueError):
        default["baudrate"] = 9600
    return default


ARDUINO_CONFIG = load_arduino_config()


def read_records() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    try:
        value = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        return value if isinstance(value, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def write_records(records: list[dict]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    temporary = DATA_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(DATA_FILE)


class ArduinoSerialBridge:
    """Lê os números 1..6 enviados pelo Arduino e os disponibiliza ao navegador."""

    def __init__(self) -> None:
        self.events: queue.Queue[int] = queue.Queue(maxsize=100)
        self.stop_event = threading.Event()
        self.status_lock = threading.Lock()
        self.status = {
            "connected": False,
            "port": None,
            "baudrate": ARDUINO_CONFIG["baudrate"],
            "message": "Aguardando inicialização da comunicação serial.",
        }
        self.thread: threading.Thread | None = None

    def start(self) -> None:
        if serial is None or list_ports is None:
            self._set_status(
                False,
                None,
                "PySerial não está instalado. Execute: py -m pip install -r requirements.txt",
            )
            print(f"[Arduino] {self.status['message']}")
            return
        if self.thread and self.thread.is_alive():
            return
        self.thread = threading.Thread(target=self._run, name="ArduinoSerialReader", daemon=True)
        self.thread.start()

    def stop(self) -> None:
        self.stop_event.set()
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=1.0)

    def _set_status(self, connected: bool, port: str | None, message: str) -> None:
        snapshot = {
            "connected": connected,
            "port": port,
            "baudrate": ARDUINO_CONFIG["baudrate"],
            "message": message,
        }
        with self.status_lock:
            changed = snapshot != self.status
            self.status = snapshot
        if changed:
            prefix = "conectado" if connected else "desconectado"
            print(f"[Arduino] {prefix}: {message}")

    def _find_port(self) -> tuple[str | None, str]:
        configured_port = str(ARDUINO_CONFIG.get("port", "auto")).strip()
        if configured_port and configured_port.lower() != "auto":
            return configured_port, f"Porta definida manualmente: {configured_port}."

        ports = list(list_ports.comports())
        def parse_usb_id(value, fallback):
            try:
                if isinstance(value, int):
                    return value
                text = str(value).strip().lower().removeprefix("0x")
                return int(text, 16)
            except (TypeError, ValueError):
                return fallback

        vendor_id = parse_usb_id(ARDUINO_CONFIG.get("vendor_id", "10C4"), 0x10C4)
        product_id = parse_usb_id(ARDUINO_CONFIG.get("product_id", "EA60"), 0xEA60)

        # O INF incluído no projeto identifica o CP210x como VID_10C4&PID_EA60.
        candidates = [p for p in ports if p.vid == vendor_id and p.pid == product_id]
        if not candidates:
            candidates = [
                p for p in ports
                if "CP210" in (p.description or "").upper()
                or "SILICON LABS" in (p.manufacturer or "").upper()
            ]

        if len(candidates) == 1:
            selected = candidates[0]
            label = selected.description or "Conversor USB-serial CP210x"
            return selected.device, f"CP210x detectado ({label})."

        detected = ", ".join(
            f"{p.device} ({p.description or 'dispositivo serial'})" for p in ports
        ) or "nenhuma porta serial detectada"

        if len(candidates) > 1:
            return None, (
                "Mais de um dispositivo CP210x foi encontrado. Informe a porta correta "
                f"em arduino_config.json. Portas: {detected}."
            )
        return None, (
            "BlackBoard/CP210x não encontrado automaticamente. Verifique o cabo e o driver. "
            f"Portas detectadas: {detected}. Se necessário, defina a porta em arduino_config.json."
        )

    def _enqueue(self, button_id: int) -> None:
        try:
            self.events.put_nowait(button_id)
        except queue.Full:
            # Em caso de excesso de eventos, conserva os apertos mais recentes.
            try:
                self.events.get_nowait()
            except queue.Empty:
                pass
            try:
                self.events.put_nowait(button_id)
            except queue.Full:
                pass

    def get_payload(self) -> dict:
        buttons: list[int] = []
        while True:
            try:
                buttons.append(self.events.get_nowait())
            except queue.Empty:
                break
        with self.status_lock:
            current_status = dict(self.status)
        current_status["buttons"] = buttons
        return current_status

    def _run(self) -> None:
        while not self.stop_event.is_set():
            device, discovery_message = self._find_port()
            if not device:
                self._set_status(False, None, discovery_message)
                self.stop_event.wait(3.0)
                continue

            connection = None
            try:
                baudrate = int(ARDUINO_CONFIG["baudrate"])
                print(f"[Arduino] Tentando abrir {device} a {baudrate} baud...")
                # Abrir a porta pode reiniciar a placa. A pausa permite que setup() termine.
                connection = serial.Serial(device, baudrate=baudrate, timeout=0.2)
                time.sleep(2.0)
                connection.reset_input_buffer()
                self._set_status(True, device, f"BlackBoard conectada em {device} ({baudrate} baud).")

                while not self.stop_event.is_set():
                    raw_line = connection.readline()
                    if not raw_line:
                        continue
                    value = raw_line.decode("ascii", errors="ignore").strip()
                    if value in {"1", "2", "3", "4", "5", "6"}:
                        button_id = int(value)
                        self._enqueue(button_id)
                        print(f"[Arduino] Botão físico {button_id} recebido.")

            except Exception as error:  # Inclui porta ocupada, desconexão e erro de leitura.
                self._set_status(
                    False,
                    device,
                    f"Não foi possível ler {device}: {error}. Feche o Monitor Serial da IDE do Arduino e tente novamente.",
                )
                self.stop_event.wait(2.0)
            finally:
                if connection is not None:
                    try:
                        connection.close()
                    except Exception:
                        pass


ARDUINO = ArduinoSerialBridge()


class AlorecifeHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_json(self, payload, status=200):
        encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/feedback":
            with LOCK:
                self.send_json(read_records())
            return
        if path == "/api/arduino/events":
            self.send_json(ARDUINO.get_payload())
            return
        super().do_GET()

    def do_POST(self):
        if urlparse(self.path).path != "/api/feedback":
            self.send_json({"error": "Endpoint not found"}, 404)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > MAX_BODY:
                self.send_json({"error": "Invalid request size"}, 413)
                return
            record = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(record, dict):
                self.send_json({"error": "Feedback must be a JSON object"}, 400)
                return
            value = record.get("valor")
            if value is not None and (type(value) is not int or value not in (1, 2, 3, 4)):
                self.send_json({"error": "Rating must be null or an integer from 1 to 4"}, 400)
                return
            if not record.get("id") or not record.get("data"):
                self.send_json({"error": "Feedback id and date are required"}, 400)
                return
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
            self.send_json({"error": "Invalid JSON"}, 400)
            return

        with LOCK:
            records = read_records()
            if not any(item.get("id") == record["id"] for item in records):
                records.append(record)
                write_records(records)
            self.send_json({"saved": True, "count": len(records)})

    def log_message(self, fmt, *args):
        # Evita poluir o terminal do totem a cada consulta periódica de eventos.
        if args and str(args[1] if len(args) > 1 else "").startswith("4"):
            super().log_message(fmt, *args)


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    DATA_FILE.touch(exist_ok=True)
    if DATA_FILE.stat().st_size == 0:
        DATA_FILE.write_text("[]\n", encoding="utf-8")

    server = ThreadingHTTPServer((HOST, PORT), AlorecifeHandler)
    print(f"Alô Recife disponível em http://localhost:{PORT}")
    print(f"Feedbacks serão gravados em: {DATA_FILE}")
    ARDUINO.start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        ARDUINO.stop()
        server.server_close()
