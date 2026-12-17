import serial
from time import sleep

uart = serial.Serial("/dev/serial0", 9600, timeout=0)

sayac1 = 0
sayac2 = 0

tampon = b""

print("Alici hazir")

while True:

    if uart.in_waiting > 0:

        tampon += uart.read(uart.in_waiting)

        while b"\n" in tampon:

            mesaj, tampon = tampon.split(b"\n", 1)

            if mesaj == b"B1":
                sayac1 += 1

            elif mesaj == b"B2":
                sayac2 += 1

            else:
                continue

            print("--------------------")
            print("UART RX:", mesaj)
            print("Buton 1:", sayac1)
            print("Buton 2:", sayac2)
            print("Toplam:", sayac1 + sayac2)

    sleep(0.02)
