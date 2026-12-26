# MAC Address Changer

A command-line tool that changes the MAC address of a network adapter on Windows, written in Python.

It lists the physical adapters, writes the new address to the adapter's `NetworkAddress` registry value, restarts the adapter and checks that the change took effect. For wireless adapters it sets the locally administered bit, which Windows requires.

## Requirements

- Windows
- Python 3 with the `wmi` package
- Administrator rights (the script asks for them)

## Usage

```bash
git clone https://github.com/PeterBredell/MacAddressChanger.git
cd MacAddressChanger
pip install wmi
python src/python/macchanger.py
```

Choose an adapter, then enter the new address as 12 hexadecimal digits without separators, for example `02A1B2C3D4E5`. The connection drops briefly while the adapter restarts.

## Limitations

- Some adapters and drivers do not allow the address to be changed.
- There is no restore command. Note the original address before changing it. To undo a change, clear the "Network Address" setting in the adapter's advanced properties.
- The C++ version in `src/cpp` is a placeholder that does not change anything yet. See [docs/cpp_setup.md](docs/cpp_setup.md) to build it.

## Responsible use

Use this only on devices you own or have permission to configure, and follow the rules of the network you connect to.

## License

[MIT](LICENSE)
