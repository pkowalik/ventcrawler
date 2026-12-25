"""The real robot: motor driver, current sensor, red button and camera, on a Raspberry Pi Zero 2 W."""

from __future__ import annotations

import threading
import time


class Motor:
    """DRV8871 on GPIO12 and GPIO13."""

    def __init__(self):
        from gpiozero import PWMOutputDevice
        self.pins = PWMOutputDevice(12, frequency=1000), PWMOutputDevice(13, frequency=1000)

    def set(self, level: float) -> None:
        a, b = self.pins
        a.value, b.value = (max(0.0, min(1.0, level)), max(0.0, min(1.0, -level)))


class Meter:
    """INA219 at 0x40, and the motor power after the red button on GPIO17."""

    def __init__(self, bus: int = 1):
        from gpiozero import DigitalInputDevice
        from smbus2 import SMBus
        self.bus = SMBus(bus)
        # 16 V range, gain 1/2 (+-80 mV), 12 bits, 8 readings averaged, all the time
        self._write(0x00, 0x0000 | (0b01 << 11) | (0b0011 << 7) | (0b1011 << 3) | 0b111)
        self.sense = DigitalInputDevice(17, pull_up=False)

    def _write(self, reg, v):
        self.bus.write_i2c_block_data(0x40, reg, [v >> 8 & 255, v & 255])

    def amps(self) -> float:
        hi, lo = self.bus.read_i2c_block_data(0x40, 0x01, 2)
        return amps(hi, lo)

    def power(self) -> bool:
        return bool(self.sense.value)


def amps(hi: int, lo: int) -> float:
    """Shunt register to amps: 10 microvolts a step across 0.1 ohm."""
    return abs(int.from_bytes(bytes([hi, lo]), "big", signed=True)) * 0.0001


class UsbCamera:
    def __init__(self, index: int = 0):
        import cv2
        self.cv2 = cv2
        self.cap = cv2.VideoCapture(index)
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        self._frame, self.running = b"", True
        threading.Thread(target=self._watch, daemon=True).start()

    def _watch(self):
        while self.running:
            ok, img = self.cap.read()
            if not ok:
                self._frame = b""
                time.sleep(0.5)
                continue
            self._frame = self.cv2.imencode(".jpg", self.cv2.resize(img, (960, 540)), [self.cv2.IMWRITE_JPEG_QUALITY, 75])[1].tobytes()

    def frame(self) -> bytes:
        return self._frame
