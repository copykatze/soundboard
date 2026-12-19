# boot.py - läuft nur nach einem echten Neustart (Reset-Knopf, Einstecken)
# - aktiviert einen zweiten USB-Seriell-Kanal für die Sound-App
# - startet den Upload-Modus, wenn die App ihn angefordert hat:
#   dann darf der Feather selbst Dateien schreiben, CIRCUITPY ist am
#   Computer/Handy aber nur lesbar. Reset-Knopf = zurück zum Normalmodus.
import usb_cdc
import storage
import microcontroller

usb_cdc.enable(console=True, data=True)

if microcontroller.nvm[0] == 1:
    microcontroller.nvm[0] = 0
    storage.remount("/", readonly=False)
