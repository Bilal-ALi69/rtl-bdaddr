# rtl-bdaddr

A small Linux CLI that gives a **Realtek Bluetooth chip a different Bluetooth address on Linux** than it has on Windows — without touching the chip's eFuse or the stock firmware files.

## Why I Built It

On a dual-boot laptop (Linux + Windows) both OSes share the same Bluetooth chip and therefore the same address. Earbuds pair with one OS, then the other OS's stored pairing key no longer works, so you have to re-pair every time you switch. Giving Linux its own address makes the headphones treat the two OSes as separate devices, so each keeps its own pairing.

## How It Works

The kernel's `btrtl` driver uploads `rtl_bt/<chip>_config.bin` into the chip's RAM along with the firmware at every boot. `rtl-bdaddr` reads the stock config (plain, `.zst` or `.xz`), adds an address entry at the chip's address offset, strictly re-validates the result, and installs it to `/usr/lib/firmware/updates/rtl_bt/`, which takes priority over the stock file. Reverting simply deletes the override.

- Nothing is written to the chip's permanent storage
- Stock firmware files are never modified; a copy of the stock config is saved under `/var/lib/rtl-bdaddr/backups`
- The default new address flips the *locally administered* bit of the real address, so it can't clash with any vendor-assigned address

## Features

- `status` — chip, current/real address, and whether the override is active
- `dump` — list config entries (stock, installed override, or any file)
- `apply [ADDR]` — install an override (`--dry-run`, `--offset`, `--msb-first`)
- `revert` — remove the override and go back to stock
- Chip autodetection from the kernel log; known offsets for RTL8723A/B/D, RTL8821A/C, RTL8822B, RTL8761A

## Tech Stack

- Python 3 (standard library only), single-file script
- pytest for unit tests

## Setup & Run

```bash
git clone https://github.com/Bilal-ALi69/rtl-bdaddr.git
cd rtl-bdaddr
chmod +x rtl-bdaddr

./rtl-bdaddr status
./rtl-bdaddr apply --dry-run        # preview, writes nothing
sudo ./rtl-bdaddr apply             # install override
# then do a FULL shutdown (not a restart), power on, and check:
./rtl-bdaddr status

sudo ./rtl-bdaddr revert            # undo
```

If your distro uses an initramfs that bundles firmware, regenerate it after `apply`/`revert` (e.g. `sudo mkinitcpio -P`).

### Tests

```bash
pip install -r requirements-dev.txt
pytest
```

Tested on an RTL8821C (offset `0x44`, address stored LSB-first).

## Screenshots

> _Screenshots coming soon._

![status output](screenshots/status.png)

## Project Status

**Work in progress** — confirmed working on RTL8821C; other chips use offsets from Realtek's out-of-tree driver and are unverified.

## Disclaimer

This changes how your Bluetooth adapter identifies itself. Use at your own risk; `revert` restores stock behaviour.

## License

[MIT](LICENSE)
