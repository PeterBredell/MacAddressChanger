import unittest
from unittest.mock import patch

import macchanger as mc


class MacChangerTest(unittest.TestCase):
    def test_accepts_common_formats(self):
        for text in ("02-a1-b2-c3-d4-e5", "02:A1:B2:C3:D4:E5", "02a1.b2c3.d4e5", " 02A1B2C3D4E5 "):
            self.assertEqual(mc.normalise_mac(text), "02A1B2C3D4E5")

    def test_rejects_unusable_addresses(self):
        for text in ("", "02A1B2C3D4", "02A1B2C3D4EG", "03A1B2C3D4E5", "000000000000"):
            with self.assertRaises(ValueError):
                mc.normalise_mac(text)

    def test_make_local_changes_only_one_bit(self):
        self.assertEqual(mc.make_local("00A1B2C3D4E5"), "02A1B2C3D4E5")
        self.assertEqual(mc.make_local("02A1B2C3D4E5"), "02A1B2C3D4E5")

    def test_random_addresses_are_local_and_valid(self):
        for _ in range(500):
            mac = mc.random_mac()
            self.assertEqual(mc.normalise_mac(mac), mc.make_local(mac))

    def test_bad_input_changes_nothing(self):
        adapter = {"Name": "Wi-Fi", "InterfaceDescription": "x", "InterfaceGuid": "{1}",
                   "MacAddress": "00-00-00-00-00-01", "PhysicalMediaType": "Native 802.11"}
        for answers in (["0"], ["2"], ["x"], ["1", "nonsense"]):
            with (patch.object(mc, "list_adapters", return_value=[adapter]), patch("builtins.print"),
                  patch("builtins.input", side_effect=answers), patch.object(mc, "write_mac") as write):
                try:
                    mc.main()
                except ValueError:
                    pass
                write.assert_not_called()


if __name__ == "__main__":
    unittest.main()
