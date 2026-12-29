# Trawl :: WiFi Adapter Notes

The adapter is the single piece of hardware that decides whether the wireless
half of Trawl works. You need **monitor mode + packet injection**. Most
built-in laptop cards manage monitor mode at best and fail injection, so a
dedicated USB adapter with a known-good chipset is the reliable path.

## Pick list (budget → solid, late-2026)

| Pick | Model | Chipset | Bands | Driver on Kali | Notes |
|---|---|---|---|---|---|
| **Best beginner / guaranteed injection** | Alfa AWUS036NHA | Atheros **AR9271** | 2.4 GHz only | in-kernel (`ath9k_htc`), zero setup | The most-documented injection chipset. If you want "it just works," start here. 2.4 GHz only is its one limit. |
| **Best all-around** | Alfa AWUS036ACM | MediaTek **MT7612U** | 2.4 + 5 GHz | in-kernel (`mt76`), no DKMS | Dual-band, reliable monitor + injection, the common 2026 community pick. |
| **Plug-and-play dual-band** | Alfa AWUS036ACHM | MediaTek **MT7610U** | 2.4 + 5 GHz | in-kernel (`mt76`) | Low-profile, dependable, slightly lower throughput than the ACM. |
| **Budget** | Panda PAU09 (N600) | Ralink **RT5572** | 2.4 + 5 GHz | in-kernel (`rt2800usb`) | Cheap, dual-band, works out of the box; bulkier. |
| **High power / range** | Alfa AWUS036ACH | Realtek **RTL8812AU** | 2.4 + 5 GHz | **DKMS** (`rtl8812au-dkms`) | Strong signal, but needs an out-of-kernel driver — more setup, can break on kernel updates. |

## Chipset guidance

**Prefer in-kernel chipsets** — AR9271 (`ath9k_htc`), MT7612U / MT7610U
(`mt76`), RT5572 (`rt2800usb`). They need no driver install and don't break
when Kali's kernel updates.

**Realtek RTL8812AU / RTL8814AU** are powerful but use a DKMS driver:
```bash
sudo apt install -y realtek-rtl88xxau-dkms   # or rtl8812au-dkms
```
> **This may require a reboot** before monitor mode works, and the driver can
> need rebuilding after a kernel upgrade. Avoid if you want zero fuss.

**Avoid for now:** MediaTek **MT7921U** — monitor mode has been broken in
recent kernels (≈6.18) per the morrownr/USB-WiFi tracker. Don't buy an adapter
on that chipset for wireless auditing until it's confirmed fixed.

## Verify it works (the one command that proves injection)

After plugging in and enabling monitor mode:
```bash
sudo airmon-ng start wlan0                 # -> wlan0mon (airgeddon does this for you)
sudo aireplay-ng --test wlan0mon           # look for: "Injection is working!"
```
Or with hcxdumptool:
```bash
sudo hcxdumptool --rcascan=active -i wlan0mon   # should capture packets
```
If injection fails: check you're using the external adapter (not the built-in
card), confirm the chipset/driver, and make sure no power-management is putting
the USB device to sleep.

## Your setup

You said your laptop's built-in card is capable and you already have an
adapter — good. Run the `aireplay-ng --test` above once to confirm injection on
whatever you're using; if the built-in card passes the injection test, you may
not need the external adapter at all for 2.4 GHz work. For 5 GHz / WPA3-era
testing, a dual-band external (MT7612U) is still the safer bet.
