import os
import sys

base_dir = os.path.dirname(os.path.abspath(__file__))

waveshare_path = os.path.join(
    base_dir, "e-Paper", "RaspberryPi_JetsonNano", "python", "lib"
)

sys.path.append(waveshare_path)

from waveshare_epd import epd2in13_V3

epd = epd2in13_V3.EPD()

epd.init()
epd.Clear(0xFF)
epd.sleep()
