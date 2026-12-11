<div align="center">

# 🇧🇩 Bangladesh GRUB Theme

**জাতীয় স্মৃতিসৌধ** — a GRUB boot menu theme inspired by the National Martyrs' Memorial
(Jatiyo Smriti Soudho) in Savar, set against the red sun of the flag of Bangladesh.

![preview](screenshots/preview.png)

</div>

## Features

- 1920×1080 artwork that scales to any resolution. The layout uses percentages, and the background is cropped instead of stretched.
- Green and red colors from the flag of Bangladesh, with a translucent menu and a red highlight bar.
- Icons for 30+ GRUB entry classes, including Debian, Ubuntu, Fedora, Arch, **Omarchy**, Mint, Manjaro, openSUSE, Pop!_OS, NixOS and Windows.
- Works on Debian/Ubuntu (`update-grub`), Arch (`grub-mkconfig`) and Fedora/openSUSE (`grub2-mkconfig`).
- A helper that adds a menu entry for an OS that `os-prober` can't detect, such as Omarchy or Arch with LUKS and systemd-boot.

## Install

```sh
git clone https://github.com/<your-user>/bangladesh-grub-theme.git
cd bangladesh-grub-theme
sudo ./install.sh
```

Options:

| Option | What it does |
|---|---|
| `-r, --resolution 2560x1440` | Sets `GRUB_GFXMODE` to your screen resolution |
| `-t, --timeout 10` | Sets the menu timeout in seconds |

The installer backs up `/etc/default/grub` as `grub.bak-<date>`, copies the theme to `/boot/grub*/themes/bangladesh`, sets `GRUB_THEME`, and regenerates `grub.cfg`. It does **not** change your default boot entry.

### Uninstall

```sh
sudo ./uninstall.sh
```

## Add an entry for Omarchy (or any systemd-boot OS)

An encrypted Omarchy or Arch install boots through its own systemd-boot, so `os-prober` doesn't find it. This helper adds a GRUB entry that chainloads it:

```sh
sudo extras/add-chainload-entry.sh --name Omarchy --class omarchy
```

It searches the other EFI partitions for `/EFI/systemd/systemd-bootx64.efi`. To choose one yourself, pass `--uuid XXXX-XXXX` (find it with `lsblk -f`) and/or `--efi /EFI/…/loader.efi`. `--class` chooses the icon; see `theme/bangladesh/icons/`.

## Customise / rebuild

The artwork is drawn procedurally. No photographs are used, so the whole theme can be shared freely.

```sh
sudo apt install python3-pil fonts-noto-core   # or your distro's equivalent
python3 tools/build.py          # regenerate background, widgets and icons
python3 tools/build.py --fonts  # also regenerate .pf2 fonts (needs grub-mkfont)
python3 tools/preview.py        # render screenshots/preview.png
```

Change the colours, the sun, the memorial geometry or the caption in `tools/build.py`. Change the layout in `theme/bangladesh/theme.txt`.

## Troubleshooting

- **The theme doesn't show:** make sure `GRUB_TERMINAL=console` is not set in `/etc/default/grub` (the installer comments it out), and that you booted through GRUB in UEFI or graphical mode.
- **Everything looks tiny or huge:** run `sudo ./install.sh -r <your WxH>`.
- **Secure Boot (Ubuntu, Fedora):** themes work with signed GRUB. The PNG and PF2 files are not code.

## License

The theme code and artwork are released under the [GPL-3.0](LICENSE). The bundled fonts are Noto Sans under the [SIL OFL 1.1](theme/bangladesh/LICENSE-fonts.txt). The National Martyrs' Memorial was designed by architect Syed Mainul Hossain; this theme is a stylised tribute to it.

> শহীদদের স্মরণে — In memory of the martyrs of 1971.
