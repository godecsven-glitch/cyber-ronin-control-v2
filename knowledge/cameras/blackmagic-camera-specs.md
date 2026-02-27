# Blackmagic Design — Cinema Camera Specifications

> **Source:** [Blackmagic Design (blackmagicdesign.com)](https://www.blackmagicdesign.com/products/blackmagicursacine)
> **Confidence:** HIGH — Official Blackmagic specs
> **Last Updated:** 2026-02-08

---

## Overview

Blackmagic Design disrupted the cinema camera market with affordable, high-quality cameras that include DaVinci Resolve Studio software for free. Their proprietary Blackmagic RAW (BRAW) codec offers excellent quality at manageable file sizes. Blackmagic's URSA line ranges from compact Pocket Cinema Cameras to the flagship URSA Cine 17K 65mm system. Two models are currently Netflix-approved.

---

## URSA Cine 12K LF (Large Format — Netflix Approved)

| Parameter | Specification |
|-----------|--------------|
| **Sensor** | Large Format RGBW, 36 x 24 mm |
| **Max Resolution** | 12K — 12288 x 8040 (Open Gate 3:2) |
| **Dynamic Range** | **16 stops** |
| **Recording** | Blackmagic RAW (BRAW) |
| **Max Frame Rate** | 12K 3:2 @ 80fps, 12K DCI @ 100fps, 8K @ up to 224fps |
| **Lens Mounts** | PL, LPL, EF, Hasselblad (interchangeable) |
| **Media** | 8TB Media Module (expandable to 16TB), CFexpress optional |
| **Built-in ND** | 2, 4, 6 stops (color-balanced) |
| **Display** | Dual 5" HDR touchscreens |
| **Connectivity** | 10G Ethernet, 12G-SDI, WiFi (SRT/RTMP streaming) |
| **Cloud** | Blackmagic Cloud for on-set media sync |
| **Included Software** | DaVinci Resolve Studio |
| **Netflix Approved** | Yes |

### URSA Cine 12K LF — Sensor Modes

| Mode | Resolution | Aspect Ratio | Max FPS |
|------|-----------|-------------|---------|
| Open Gate 3:2 | 12288 x 8040 | 3:2 | 80fps |
| 16:9 | 12288 x 6912 | 16:9 | 90fps |
| 17:9 DCI | 12288 x 6480 | 17:9 | 100fps |
| 2.4:1 | 12288 x 5120 | 2.4:1 | ~120fps |
| 6:5 Anamorphic | — | 6:5 | Varies |
| S35 Crop (9K) | ~9K | Various | Higher FPS |
| 8K | 8192 x varies | Various | Up to 224fps |
| 4K | 4096 x varies | Various | Up to 180fps |

---

## URSA Cine 17K 65 (65mm Format)

| Parameter | Specification |
|-----------|--------------|
| **Sensor** | 65mm RGBW, 51 x 24 mm |
| **Max Resolution** | 17.5K — 17520 x 8040 |
| **Dynamic Range** | 16 stops |
| **Recording** | Blackmagic RAW (BRAW) |
| **Lens Mounts** | PL, LPL, Hasselblad (interchangeable) |
| **Media** | 8TB Media Module |
| **Key Advantage** | Highest resolution cinema camera ever made |

### 17K 65 Sensor Modes

| Mode | Resolution | Aspect Ratio |
|------|-----------|-------------|
| 2.2:1 | 17520 x 8040 | 2.2:1 |
| 2:1 | 17520 x 8760 | 2:1 |
| 3:2 | 12048 x 8040 | 3:2 |
| 17:9 DCI | 17520 x 9288 | 17:9 |
| 16:9 | 17520 x 9852 | 16:9 |
| 2.4:1 | 17520 x 7296 | 2.4:1 |

---

## URSA Mini Pro 12K (Super 35 — Netflix Approved)

| Parameter | Specification |
|-----------|--------------|
| **Sensor** | Super 35 RGBW, 27.03 x 14.25 mm |
| **Max Resolution** | 12K — 12288 x 6480 |
| **Dynamic Range** | 14 stops |
| **Recording** | Blackmagic RAW (BRAW) |
| **Max Frame Rate** | 12K @ 75fps, 8K @ 120fps, 4K @ 240fps |
| **Lens Mount** | PL (interchangeable to EF) |
| **Media** | CFast 2.0, SD UHS-II, USB-C SSD |
| **Built-in ND** | 2, 4, 6 stops |
| **Included Software** | DaVinci Resolve Studio |
| **Netflix Approved** | Yes |

---

## Pocket Cinema Camera Line (NOT Netflix Approved)

| Model | Sensor | Resolution | Format | Mount | Price |
|-------|--------|-----------|--------|-------|-------|
| Pocket 6K G2 | S35 | 6K | BRAW, ProRes | EF | ~$1,995 |
| Pocket 6K Pro | S35 | 6K | BRAW, ProRes | EF | ~$2,495 |
| Pocket 4K | M4/3 | 4K | BRAW, ProRes | M4/3 | ~$1,295 |

*Popular for independent filmmakers and B-camera use but not on Netflix approved list.*

---

## Blackmagic RAW (BRAW) — Codec Details

### How It Works
BRAW is a partially debayered RAW format — the initial processing happens in-camera, with final debayer in post. This hybrid approach delivers RAW flexibility at compressed file sizes with GPU-accelerated decoding.

### Quality Settings

**Constant Quality (CQ) — Variable Bitrate:**

| Setting | Quality | File Size |
|---------|---------|-----------|
| **Q0** | Highest quality, near-lossless | Largest |
| **Q1** | Very high quality | Large |
| **Q3** | High quality (default) | Medium |
| **Q5** | Good quality | Smallest |

**Constant Bitrate (CB) — Fixed Data Rate:**

| Setting | Compression | Use Case |
|---------|------------|----------|
| **1:1** | Uncompressed | Maximum quality archive |
| **3:1** | Light compression | High-quality production |
| **5:1** | Medium compression | General production |
| **8:1** | Higher compression | Storage-efficient |
| **12:1** | High compression | Proxy-level |
| **18:1** | Maximum compression | Review/dailies |

### BRAW Properties

| Property | Details |
|----------|---------|
| **Bit Depth** | 12-bit RAW |
| **Color Space** | Blackmagic Design Film / Blackmagic Design Video |
| **Generation 5 Color Science** | Latest color pipeline |
| **Debayer** | GPU-accelerated in post (DaVinci, Premiere, FCPX) |
| **Metadata** | ISO, WB, tint, exposure all adjustable non-destructively |
| **Container** | .braw |

---

## Post-Production Workflow

### BRAW Software Support

| Software | Support | Notes |
|----------|---------|-------|
| **DaVinci Resolve** | Full (native) | Included free with every camera |
| **Adobe Premiere Pro** | Full | Via BRAW plugin |
| **Final Cut Pro** | Full | Native support |
| **Avid Media Composer** | Via plugin | Broadcast NLE |
| **Nuke** | Supported | VFX compositing |

### DaVinci Resolve Integration

Blackmagic cameras integrate tightly with DaVinci Resolve:
- BRAW files open natively — no transcoding
- RAW parameters adjustable in Camera RAW panel
- Color management via DaVinci YRGB or ACES
- Cloud collaboration via Blackmagic Cloud
- Direct render to IMF, ProRes, H.265, and all major delivery formats

---

## Blackmagic Camera Comparison

| Feature | URSA Cine 12K LF | URSA Cine 17K 65 | URSA Mini Pro 12K |
|---------|------------------|-------------------|-------------------|
| **Sensor** | LF 36x24mm | 65mm 51x24mm | S35 27x14mm |
| **Max Resolution** | 12K | 17.5K | 12K |
| **Dynamic Range** | 16 stops | 16 stops | 14 stops |
| **Codec** | BRAW | BRAW | BRAW |
| **Media** | 8TB Module | 8TB Module | CFast/SD/SSD |
| **Mounts** | PL/LPL/EF/HB | PL/LPL/HB | PL/EF |
| **10G Ethernet** | Yes | Yes | No |
| **Cloud Sync** | Yes | Yes | No |
| **Netflix** | Yes | Pending | Yes |
| **Price** | ~$15,000 | ~$20,000 | ~$10,000 |

---

## Key Notes

1. **Best value in cinema** — professional cameras at a fraction of competitors' prices
2. **DaVinci Resolve Studio included free** with every camera (~$295 value)
3. **BRAW is GPU-accelerated** — fast decoding even at 12K resolution
4. **URSA Cine 17K 65** is the highest resolution cinema camera ever made
5. **10G Ethernet** on URSA Cine enables direct-to-server recording on set
6. **Blackmagic Cloud** integration enables global collaboration during production
7. **RGBW sensor** captures more light per pixel than traditional RGB Bayer sensors
8. **Two models Netflix-approved** — URSA Cine 12K LF and URSA Mini Pro 12K
