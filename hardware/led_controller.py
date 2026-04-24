from __future__ import annotations

from dataclasses import dataclass, field

import serial
from serial import SerialException


@dataclass
class LEDController:
    port: str | None = None
    baudrate: int = 9600
    simulation: bool = True
    is_on: bool = field(default=False, init=False)
    status_text: str = field(default="Modo simulado ativo.", init=False)

    def _send_command(self, command: str) -> None:
        if self.simulation or not self.port:
            self.status_text = f"Simulacao: comando `{command}` processado sem hardware fisico."
            return

        try:
            with serial.Serial(self.port, self.baudrate, timeout=2) as connection:
                connection.write(f"{command}\n".encode("utf-8"))
            self.status_text = f"Comando `{command}` enviado para {self.port}."
        except SerialException as exc:
            self.status_text = (
                f"Falha ao acessar a serial {self.port}. Alternando para observacao local. Erro: {exc}"
            )

    def turn_on(self) -> None:
        self.is_on = True
        self._send_command("LED_ON")

    def turn_off(self) -> None:
        self.is_on = False
        self._send_command("LED_OFF")
