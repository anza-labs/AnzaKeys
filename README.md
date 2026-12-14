# AnzaKeys

AnzaKeys is an open-source design for low-profile USB security keys. Both variants use a Raspberry Pi RP2354A with 2 MB of built-in flash and a button to confirm user presence.

- [Type-A](Type-A/Type-A.kicad_pro) — USB-A KiCad project.
- [Type-C](Type-C/Type-C.kicad_pro) — USB-C KiCad project.
- [Shared](Shared/) — common schematic, symbols, and footprints.

The boards target three separate PicoKeys firmware builds: [PicoFIDO](https://github.com/polhenarejos/pico-fido) for FIDO2/U2F, [PicoOpenPGP](https://github.com/polhenarejos/pico-openpgp) for OpenPGP, and [PicoHSM](https://github.com/polhenarejos/pico-hsm) for cryptographic key storage and operations. Firmware validation is pending.

## Export fabrication files

Install KiCad (`kicad-cli`) and Python 3, then run `make`. It exports Gerbers, drill files, and BOMs for both boards to `_out/Type-A/` and `_out/Type-C/`. Use `make pcbs` for fabrication files only or `make sboms` for BOMs only.

## License

AnzaKeys hardware is [MIT-licensed](LICENSE). PicoKeys Community Edition firmware is licensed separately under AGPLv3.
