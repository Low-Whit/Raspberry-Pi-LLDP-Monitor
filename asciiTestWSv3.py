
import os
import sys
from PIL import Image, ImageDraw, ImageFont

base_dir = os.path.dirname(os.path.abspath(__file__))

waveshare_path = os.path.join(
    base_dir, "e-Paper", "RaspberryPi_JetsonNano", "python", "lib"
)
sys.path.append(waveshare_path)

from waveshare_epd import epd2in13_V3

art = r"""
===========================================.
     .-.   .-.     .--.                    |
    | OO| | OO|   / _.-' .-.   .-.   .''.  |
    |   | |   |   \  '-. '-'   '-'   '..'  |
    '^^^' '^^^'    '--'                    |
.==============.  .-.  .===========.  .-.  |
|              |  '-'  |           |  '-'  |
|              |       |           |       |
|              |  .-.  |           |  .-.  |
'=============='  '-'  '==========='  '-'  |
"""

epd = epd2in13_V3.EPD()

epd.init()
epd.Clear(0xFF)

# Create artwork using a monospaced font
font = ImageFont.truetype(
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    5
)

title_font = ImageFont.truetype(
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    12
)

lines = art.strip().splitlines()

line_height = font.getbbox("A")[3] - font.getbbox("A")[1] + 1
text_width = max(font.getlength(line) for line in lines)
title_height = 16
text_height = title_height + 5 + len(lines) * line_height

image = Image.new(
    "L",
    (int(text_width) + 4, text_height + 4),
    255
)

draw = ImageDraw.Draw(image)

title = "Please Hold..."
title_width = title_font.getlength(title)

draw.text(
    ((image.width - title_width) // 2, 2),
    title,
    font=title_font,
    fill=0
)

for i, line in enumerate(lines):
    draw.text(
        (2, title_height + 5 + i * line_height),
        line,
        font=font,
        fill=0
    )

# Scale to fit the display
display_size = (epd.height, epd.width)

scale = min(
    display_size[0] / image.width,
    display_size[1] / image.height
)

new_size = (
    int(image.width * scale),
    int(image.height * scale)
)

image = image.resize(new_size, Image.LANCZOS)

# Convert to black and white
image = image.point(lambda p: 0 if p < 160 else 255).convert("1")

# Center artwork
canvas = Image.new("1", display_size, 255)

x = (display_size[0] - image.width) // 2
y = (display_size[1] - image.height) // 2

canvas.paste(image, (x, y))

# Display
epd.display(epd.getbuffer(canvas))
epd.sleep()
