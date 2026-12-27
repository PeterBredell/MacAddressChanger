"""Change, randomise or restore a network adapter's MAC address on Windows."""

import ctypes
import json
import os
import re
import secrets
import subprocess
import sys
import time
import winreg

ADAPTER_CLASS = r"SYSTEM\CurrentControlSet\Control\Class\{4D36E972-E325-11CE-BFC1-08002BE10318}"


def powershell(command):
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", "$ErrorActionPreference = 'Stop'; " + command],
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    return result.stdout


def list_adapters():
    output = powershell(
        "ConvertTo-Json @(Get-NetAdapter -Physical | "
        "Select-Object Name, InterfaceDescription, InterfaceGuid, MacAddress, PhysicalMediaType)"
    )
    return json.loads(output)


def normalise_mac(text):
    """Return 12 uppercase hex digits, or raise ValueError."""
    mac = re.sub(r"[\s:.-]", "", text).upper()
    if not re.fullmatch(r"[0-9A-F]{12}", mac):
        raise ValueError("A MAC address has 12 hexadecimal digits, for example 02-A1-B2-C3-D4-E5.")
    if int(mac[:2], 16) & 1:
        raise ValueError("The second digit must be even: odd ones are for multicast.")
    if mac == "0" * 12:
        raise ValueError("The address cannot be all zeros.")
    return mac


def make_local(mac):
    """Set the locally administered bit, which Windows requires on wireless adapters."""
    return f"{int(mac[:2], 16) | 0x02:02X}{mac[2:]}"


def random_mac():
    first = secrets.randbelow(256) & 0xFC | 0x02  # locally administered, not multicast
    return f"{first:02X}{secrets.token_hex(5).upper()}"


def registry_path(guid):
    """Find the adapter's driver key by its GUID, so another adapter is never changed."""
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, ADAPTER_CLASS) as adapters:
        for index in range(winreg.QueryInfoKey(adapters)[0]):
            name = winreg.EnumKey(adapters, index)
            try:
                with winreg.OpenKey(adapters, name) as key:
                    if winreg.QueryValueEx(key, "NetCfgInstanceId")[0].lower() == guid.lower():
                        return f"{ADAPTER_CLASS}\\{name}"
            except OSError:  # no permission, or a key that is not an adapter
                continue
    raise RuntimeError("Could not find this adapter in the registry.")


def write_mac(guid, mac):
    """Store the new address, or go back to the built-in one when mac is None."""
    path = registry_path(guid)
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path, 0, winreg.KEY_SET_VALUE) as key:
        if mac:
            winreg.SetValueEx(key, "NetworkAddress", 0, winreg.REG_SZ, mac)
        else:
            try:
                winreg.DeleteValue(key, "NetworkAddress")
            except FileNotFoundError:
                pass  # it already uses the built-in address


def restart_adapter(guid):
    powershell(f"Get-NetAdapter -Physical | Where-Object InterfaceGuid -eq '{guid}' | Restart-NetAdapter")


def current_mac(guid):
    for adapter in list_adapters():
        if adapter["InterfaceGuid"] == guid:
            return re.sub(r"\W", "", adapter["MacAddress"] or "")
    return ""


def wait_for_mac(guid, mac, seconds=15):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if current_mac(guid) == mac:
            return True
        time.sleep(1)
    return False


def main():
    adapters = list_adapters()
    if not adapters:
        print("No physical network adapters found.")
        return
    for number, adapter in enumerate(adapters, 1):
        print(f"{number}. {adapter['Name']}: {adapter['InterfaceDescription']} ({adapter['MacAddress']})")
    choice = input("\nAdapter number: ").strip()
    if not choice.isdecimal() or not 1 <= int(choice) <= len(adapters):
        print("That is not one of the numbers above.")
        return
    adapter = adapters[int(choice) - 1]
    guid = adapter["InterfaceGuid"]

    answer = input("New MAC address, 'random' or 'restore': ").strip().lower()
    if answer == "restore":
        mac = None
    elif answer == "random":
        mac = random_mac()
    else:
        mac = normalise_mac(answer)
        if "802.11" in (adapter["PhysicalMediaType"] or "") and mac != make_local(mac):
            mac = make_local(mac)
            print(f"Windows needs a locally administered address on Wi-Fi, so this uses {mac}.")

    write_mac(guid, mac)
    print("Restarting the adapter. The connection drops for a moment.")
    restart_adapter(guid)
    if mac is None:
        time.sleep(5)
        print(f"Restored. The address is now {current_mac(guid)}.")
    elif wait_for_mac(guid, mac):
        print(f"Done. The address is now {mac}.")
    else:
        print("Windows still reports another address. The driver may not allow the change.")
        print("Run this again and choose 'restore' to undo the setting.")


if __name__ == "__main__":
    if not ctypes.windll.shell32.IsUserAnAdmin():
        script = f'"{os.path.abspath(__file__)}"'
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, script, None, 1)
        sys.exit()
    try:
        main()
    except (ValueError, OSError, RuntimeError) as error:
        print(f"Error: {error}")
    input("\nPress Enter to close.")
