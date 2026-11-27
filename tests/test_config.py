"""Unit tests for the pure config/address helpers in rtl-bdaddr (no root, no hardware)."""
import argparse
import importlib.machinery
import importlib.util
from pathlib import Path

import pytest

_path = Path(__file__).resolve().parent.parent / "rtl-bdaddr"
_loader = importlib.machinery.SourceFileLoader("rtl_bdaddr", str(_path))
_spec = importlib.util.spec_from_loader("rtl_bdaddr", _loader)
rb = importlib.util.module_from_spec(_spec)
_loader.exec_module(rb)

# Same shape as the stock rtl8821c config: one 1-byte entry at 0x00d9.
STOCK = bytes.fromhex("55ab2387" "0400" "d900" "01" "0f")


def test_parse_stock_config():
    assert rb.parse_config(STOCK) == [(0xD9, b"\x0f")]


def test_build_roundtrip():
    entries = [(0xD9, b"\x0f"), (0x44, bytes(range(1, 7)))]
    assert rb.parse_config(rb.build_config(entries)) == entries


@pytest.mark.parametrize("bad", [
    b"\x00\x01",                                    # too short
    bytes.fromhex("00000000" "0400" "d900010f"),    # bad signature
    bytes.fromhex("55ab2387" "0500" "d900010f"),    # wrong total_len
    bytes.fromhex("55ab2387" "0300" "d90000"),      # zero-length entry
    bytes.fromhex("55ab2387" "0400" "d900050f"),    # entry overruns file
])
def test_parse_rejects_malformed(bad):
    with pytest.raises(rb.ConfigError):
        rb.parse_config(bad)


def test_overlapping_entries_rejected():
    with pytest.raises(rb.ConfigError):
        rb.check_overlaps([(0x40, b"\x00" * 6), (0x44, b"\x00")])


def test_patch_address_adds_and_replaces():
    addr = b"\xaa\xbb\xcc\xdd\xee\xff"
    out = rb.patch_address([(0xD9, b"\x0f"), (0x44, b"\x00" * 6)], 0x44, addr)
    assert dict(out) == {0xD9: b"\x0f", 0x44: addr}


def test_patch_address_refuses_overlap():
    with pytest.raises(rb.ConfigError):
        rb.patch_address([(0x46, b"\x01")], 0x44, b"\x00" * 6)


def test_addr_byte_order():
    assert rb.addr_to_bytes("11:22:33:44:55:66", msb_first=True) == bytes.fromhex("112233445566")
    assert rb.addr_to_bytes("11:22:33:44:55:66", msb_first=False) == bytes.fromhex("665544332211")


def test_derive_fake_flips_locally_administered_bit():
    assert rb.derive_fake("00:11:22:33:44:55") == "02:11:22:33:44:55"
    assert rb.derive_fake(rb.derive_fake("00:11:22:33:44:55")) == "00:11:22:33:44:55"


def test_parse_addr_validation():
    assert rb.parse_addr("aa:bb:cc:dd:ee:ff") == "AA:BB:CC:DD:EE:FF"
    for bad in ["00:00:00:00:00:00", "FF:FF:FF:FF:FF:FF", "nope", "11:22:33:44:55"]:
        with pytest.raises(argparse.ArgumentTypeError):
            rb.parse_addr(bad)
