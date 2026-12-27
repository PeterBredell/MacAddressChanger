# MAC Address Changer

A command-line Python tool that changes the MAC address of a network adapter on Windows, and puts the original back.

It lists the physical adapters, writes the new address to the adapter's `NetworkAddress` registry value, restarts the adapter and checks that Windows reports the new address.

## Requirements

- Windows 10 or 11
- Python 3.10 or newer, with nothing else to install
- Administrator rights (the script asks for them)

## Usage

```bash
git clone https://github.com/PeterBredell/MacAddressChanger.git
cd MacAddressChanger
python macchanger.py
```

Choose an adapter, then enter one of these:

| Enter | Result |
| --- | --- |
| An address such as `02-A1-B2-C3-D4-E5` | Uses that address. Colons, dashes, dots or no separators all work. |
| `random` | Uses a random, locally administered address |
| `restore` | Goes back to the address built into the adapter |

The connection drops for a moment while the adapter restarts.

## Limitations

- Some adapters and drivers do not allow the address to be changed. The tool tells you when that happens, and `restore` removes the setting.
- On Wi-Fi, Windows accepts only locally administered addresses. The tool sets that bit for you and shows the address it used.

## Tests

```bash
python -m unittest
```

They cover the address handling and do not touch your adapters.

## Responsible use

Use this only on devices you own or have permission to configure, and follow the rules of the network you connect to.

## License

[MIT](LICENSE)
