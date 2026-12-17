from gpiozero import LED, Button
from time import sleep, monotonic
from math import ceil
from collections import deque
import serial

# UART haberlesmesi
uart = serial.Serial("/dev/serial0", 9600, timeout=1)

# GRUP A LED'leri
A_kirmizi = LED(17)
A_sari = LED(27)
A_yesil = LED(22)

# GRUP B LED'leri
B_kirmizi = LED(23)
B_sari = LED(24)
B_yesil = LED(25)

# Butonlar ve 30 ms debounce
buton1 = Button(12, pull_up=True, bounce_time=0.03)
buton2 = Button(26, pull_up=True, bounce_time=0.03)

# Buton olaylarini saklayan kuyruk
olaylar = deque()

# Buton 1 callback fonksiyonu
def buton1_basildi():
    olaylar.append(1)

# Buton 2 callback fonksiyonu
def buton2_basildi():
    olaylar.append(2)

# Butonlara fonksiyonlari ata
buton1.when_pressed = buton1_basildi
buton2.when_pressed = buton2_basildi


# Tum LED'leri sondur
def tumunu_sondur():
    A_kirmizi.off()
    A_sari.off()
    A_yesil.off()

    B_kirmizi.off()
    B_sari.off()
    B_yesil.off()


# UART mesaj gonderme
def mesaj_gonder(buton_no):

    mesaj = f"B{buton_no}\n"

    uart.write(mesaj.encode())

    print("UART TX:", mesaj.strip())


# Trafik grubu kontrolu
def trafik_grubu(grup, sure):

    # Aktif ve pasif gruplari belirle
    if grup == "A":

        # Once B grubunu kirmizi yap
        B_yesil.off()
        B_sari.off()
        B_kirmizi.on()

        A_kirmizi.off()
        A_sari.off()

        sari = A_sari
        yesil = A_yesil

    else:

        # Once A grubunu kirmizi yap
        A_yesil.off()
        A_sari.off()
        A_kirmizi.on()

        B_kirmizi.off()
        B_sari.off()

        sari = B_sari
        yesil = B_yesil

    # Artik dogrudan yesil ile basliyoruz
    yesil.on()

    baslangic = monotonic()
    bitis = baslangic + sure

    sari_yandi = False
    son_gosterim = None

    while True:

        simdi = monotonic()

        if simdi >= bitis:
            break

        # Buton olaylarini kontrol et
        while olaylar:

            buton_no = olaylar.popleft()

            # Her basista UART mesaji gonder
            mesaj_gonder(buton_no)

            buton_grubu = "A" if buton_no == 1 else "B"

            kalan = bitis - simdi

            # Butonun ait oldugu grup kirmizida mi?
            if buton_grubu != grup and kalan > 3:

                bitis = simdi + 3

                print("Kirmizi sure 3 sn yapildi")

            else:

                print("Normal dongu devam ediyor")

        # Son 2 saniye sari isik yanacak
        sari_baslangic = bitis - 2

        if simdi >= sari_baslangic:

            if not sari_yandi:

                yesil.off()
                sari.on()

                sari_yandi = True

        # Geri sayim degerleri
        kalan = max(0, ceil(bitis - simdi))

        if sari_yandi:

            renk = "SARI"
            aktif_kalan = kalan
            sonraki = "KIRMIZI"

        else:

            renk = "YESIL"
            aktif_kalan = max(0, ceil(sari_baslangic - simdi))
            sonraki = "SARI"

        # A ve B gruplarinin bilgileri
        if grup == "A":

            A_renk = renk
            A_kalan = aktif_kalan
            A_sonraki = sonraki

            B_renk = "KIRMIZI"
            B_kalan = kalan
            B_sonraki = "YESIL"

        else:

            B_renk = renk
            B_kalan = aktif_kalan
            B_sonraki = sonraki

            A_renk = "KIRMIZI"
            A_kalan = kalan
            A_sonraki = "YESIL"

        # Geri sayimi konsolda goster
        gosterim = (A_renk, A_kalan, B_renk, B_kalan)

        if gosterim != son_gosterim:

            print(
                f"A: {A_renk} {A_kalan:02d} sn -> {A_sonraki}"
                f" | B: {B_renk} {B_kalan:02d} sn -> {B_sonraki}"
            )

            son_gosterim = gosterim

        sleep(0.02)

    yesil.off()
    sari.off()


# ANA PROGRAM
try:

    print("Trafik sistemi baslatildi")
    print("UART: 9600 baud")

    while True:

        # B: 5 sn yesil + 2 sn sari
        # A: 7 sn kirmizi
        trafik_grubu("B", 7)

        # A: 15 sn yesil + 2 sn sari
        # B: 17 sn kirmizi
        trafik_grubu("A", 17)

except KeyboardInterrupt:

    print("Sistem durduruldu")

finally:

    buton1.when_pressed = None
    buton2.when_pressed = None

    tumunu_sondur()
    uart.close()
