import serial


class SerialService:
    def __init__(self, port="COM1", baudrate=9600, timeout=1, log_callback=None):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.log_callback = log_callback
        self.serial_conn = None
        self.init_message = ""
        self.connect()

    def _log(self, message):
        if self.log_callback:
            self.log_callback(message)
        else:
            print(message)

    def connect(self):
        """Attempt to open the serial port; fallback to offline mode on failure."""
        try:
            self.serial_conn = serial.Serial(
                self.port, baudrate=self.baudrate, timeout=self.timeout
            )
            self.init_message = f"Successfully connected to {self.serial_conn.name}."
        except Exception as error:
            self.serial_conn = None
            self.init_message = (
                f"Arduino not connected (Skipped {self.port}: {error}). Running in Offline mode."
            )

    @property
    def is_connected(self):
        return self.serial_conn is not None and self.serial_conn.is_open

    def send_command(self, command_str, action_description=""):
        """Send a command string to Arduino safely, ignoring timeouts or offline state."""
        if self.is_connected:
            try:
                self.serial_conn.write(f"{command_str}\r\n".encode())
                self.serial_conn.flush()
                if action_description:
                    self._log(f"Sent command [{command_str}]: {action_description}")
            except serial.SerialTimeoutException:
                self._log(
                    f"Timeout while sending [{command_str}] ({action_description}) - Skipped."
                )
            except Exception as error:
                self._log(f"Serial transmission error ({error}) - Disconnected temporarily.")
                self.serial_conn = None
        else:
            if action_description:
                self._log(f"[Offline - Skipped '{command_str}'] {action_description}")

    def read_data(self):
        """
        Read status packet from Arduino.
        Expected format: current_mode|current_state|trigger|white_count|red_count|blue_count
        """
        if not self.is_connected:
            return None

        try:
            if self.serial_conn.in_waiting > 0:
                raw_line = self.serial_conn.readline()
                decoded_data = raw_line.decode(errors="ignore").rstrip()
                if decoded_data:
                    fields = decoded_data.split("|")
                    try:
                        return {
                            "current_mode": int(fields[0]),
                            "current_state": int(fields[1]),
                            "trigger_inspection": int(fields[2]),
                            "white_count": int(fields[3]),
                            "red_count": int(fields[4]),
                            "blue_count": int(fields[5]),
                        }
                    except (IndexError, ValueError):
                        self._log(f"Incomplete or malformed serial packet: {decoded_data}")
        except serial.SerialTimeoutException:
            self._log("Timeout while reading from Arduino - Skipped.")
        except Exception as error:
            self._log(f"Lost COM port connection ({error}). Switched to Offline mode.")
            self.serial_conn = None

        return None

    def close(self):
        if self.is_connected:
            self.serial_conn.close()