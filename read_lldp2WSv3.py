#https://www.waveshare.com/wiki/2.13inch_e-Paper_HAT_Manual#Working_With_Raspberry_Pi

import subprocess
import json
import sys
import os
from PIL import Image, ImageDraw, ImageFont

sys.path.append('/home/aerion/e-Paper/RaspberryPi_JetsonNano/python/lib')
#base_dir = os.path.dirname(os.path.abspath(__file__))
#sys.path.append(
#	os.path.join(base_dir, "e-Paper", "RaspberryPi_JetsonNano", "python", "lib")
#)

from waveshare_epd import epd2in13_V3

interface = "eth0"

def get_lldp_info(interface):
	try:
		result = subprocess.run(
			["sudo", "lldpctl", "-f", "json", interface],
			capture_output = True,
			text = True,
			timeout = 10
		)

		if result.returncode != 0:
			print(result.stderr)
			return None

		return json.loads(result.stdout)

	except FileNotFoundError:
		print("lldpctl not found.")
	except json.JSONDecodeError:
		print("Unable to parse LLDP JSON.")
	except subprocess.TimeoutExpired:
		print("LLDP request timed out.")


def waveshare_display(interface, sysname, port_id, vlan, via):

	epd = epd2in13_V3.EPD()

	epd.init()
	epd.Clear(0xFF)

	image = Image.new('1', (epd.height, epd.width), 255)
	draw = ImageDraw.Draw(image)

	#font = ImageFont.load_default(size=20)
	font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 16)

	draw.text((5, 25), f"Device : {sysname}", font=font, fill=0)
	draw.text((5, 43), f"  Port : {port_id}", font=font, fill=0)
	draw.text((5, 61), f"  VLAN : {vlan}", font=font, fill=0)
	draw.text((5, 79), f"   VIA : {via}", font=font, fill=0)

	#image = image.rotate(270, expand=True)
	epd.display(epd.getbuffer(image))
	epd.sleep()


def main(interface):
	data = get_lldp_info(interface)

	if not data:
		return

	interfaces = data.get("lldp", {}).get("interface", {})

	if not interfaces:
		print("No LLDP neighbors detected.")
		return

	for interface, neighbor in interfaces.items():
		chassis = neighbor.get("chassis", {})
		port = neighbor.get("port", {})

		sysname = next(iter(chassis), "Unknown").replace(".friendshipretirement.com", "")

		port_id = port.get("id", {})
		port_id = port_id.get("value", "Unknown") if isinstance(port_id, dict) else port_id

		vlan = neighbor.get("vlan", {})
		vlan = vlan.get("vlan-id", "Unknown") if isinstance(vlan, dict) else vlan

		via = neighbor.get("via", "Unknown")

	print(f"  Interface: {interface}")
	print(f"System Name: {sysname}")
	print(f"  Port Name: {port_id}")
	print(f"       VLAN: {vlan}")
	print(f"        VIA: {via}")

	waveshare_display(interface, sysname, port_id, vlan, via)

if __name__ == "__main__":
	main(interface)
