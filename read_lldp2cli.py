#https://www.waveshare.com/wiki/2.13inch_e-Paper_HAT_Manual#Working_With_Raspberry_Pi

import subprocess
import json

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

		sysname = next(iter(chassis), "Unknown")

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

if __name__ == "__main__":
	main(interface)
