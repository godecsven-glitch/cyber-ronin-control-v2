# ARRI Camera Systems — Technical Specifications

> **Source:** [ARRI (arri.com)](https://www.arri.com/en/camera-systems/cameras)
> **Confidence:** VERY HIGH — Official ARRI specs + industry knowledge
> **Last Updated:** 2026-02-08

---

## Overview

ARRI (Arnold & Richter Cine Technik) is the industry's most trusted cinema camera manufacturer, founded in Munich, Germany in 1917. ARRI cameras are the most used cameras on Academy Award-winning films and are the gold standard for color science and skin tone rendition. The ALEXA family dominates high-end narrative production worldwide.

---

## ALEXA 35 (Current Flagship — Super 35)

| Parameter | Specification |
|-----------|--------------|
| **Sensor** | ALEV 4 CMOS, Super 35 format, Bayer pattern |
| **Sensor Size** | 27.99 x 19.22 mm |
| **Photosite Pitch** | 6.075 μm |
| **Max Resolution** | 4.6K — 4608 x 3164 (Open Gate 3:2) |
| **Dynamic Range** | **17 stops** (industry-leading) |
| **Color Science** | REVEAL Color Science |
| **Recording Formats** | MXF/ARRIRAW, MXF/ARRICORE (new RGB), MXF/Apple ProRes (4444 XQ, 4444, 422 HQ) |
| **Max Frame Rate** | 330fps (full DR), 660fps (Sensor Overdrive, reduced DR) |
| **Media** | Codex Compact Drive (1TB / 2TB) or Compact Drive Express (1TB) |
| **Lens Mounts** | LPL (LBUS), PL, EF (LBUS), Leitz M — interchangeable |
| **Body Weight** | ~3.0 kg |
| **Body Dimensions** | 147 x 152.5 x 203 mm |
| **Power** | ~81W (body + viewfinder) |
| **White Balance** | 2000K–11000K |
| **Connectivity** | Dual 12G SDI, LBUS, Ethernet, WiFi 5GHz, Timecode |
| **Special Features** | ARRI Textures (in-camera look control) |
| **Netflix Approved** | Yes |

### ALEXA 35 Recording Resolutions

| Resolution | Aspect Ratio | Use Case |
|-----------|-------------|----------|
| 4.6K 3:2 Open Gate | 3:2 (4608x3164) | Maximum resolution, reframing flexibility |
| 4.6K 16:9 | 16:9 (4608x2592) | Standard widescreen |
| 4K 16:9 | 16:9 (4096x2304) | 4K DCI standard |
| 3.8K 16:9 | 16:9 (3840x2160) | UHD standard |
| 2K / HD | Various | Proxy, monitoring |

---

## ALEXA Mini LF (Compact Large Format)

| Parameter | Specification |
|-----------|--------------|
| **Sensor** | ALEV III, Large Format |
| **Sensor Size** | 36.70 x 25.54 mm |
| **Max Resolution** | 4.5K — 4448 x 3096 (Open Gate) |
| **Dynamic Range** | 14+ stops |
| **Color Science** | ARRI Wide Gamut / Log C |
| **Recording Formats** | ARRIRAW, Apple ProRes (4444 XQ, 4444, 422 HQ, 422) |
| **Max Frame Rate** | Up to 90fps (Open Gate), higher at reduced resolution |
| **Media** | Codex Compact Drive |
| **Lens Mount** | LPL (native), PL via adapter |
| **Body Weight** | ~2.6 kg |
| **Netflix Approved** | Yes |
| **Key Advantage** | Compact form factor with LF sensor — ideal for gimbals, Steadicam, confined spaces |

### ALEXA Mini LF Sensor Modes

| Mode | Resolution | Aspect Ratio |
|------|-----------|-------------|
| LF Open Gate | 4448 x 3096 | 1.44:1 |
| LF 16:9 | 4448 x 2502 | 1.78:1 |
| LF 2.39:1 | 4448 x 1856 | 2.39:1 |

---

## ALEXA LF (Large Format)

| Parameter | Specification |
|-----------|--------------|
| **Sensor** | ALEV III, Large Format |
| **Sensor Size** | 36.70 x 25.54 mm |
| **Max Resolution** | 4.5K — 4448 x 3096 |
| **Dynamic Range** | 14+ stops |
| **Color Science** | ARRI Wide Gamut / Log C |
| **Recording Formats** | ARRIRAW, Apple ProRes |
| **Lens Mount** | LPL (native), PL via adapter |
| **Body Weight** | ~6.5 kg (body only) |
| **Netflix Approved** | Yes |
| **Key Advantage** | Full-size large format body for studio / stage work |

---

## ALEXA 65 (65mm Large Format)

| Parameter | Specification |
|-----------|--------------|
| **Sensor** | A3X, 65mm format |
| **Sensor Size** | 54.12 x 25.59 mm |
| **Max Resolution** | 6.5K — 6560 x 3100 |
| **Dynamic Range** | 14+ stops |
| **Color Science** | ARRI Wide Gamut / Log C |
| **Recording Formats** | ARRIRAW (uncompressed) |
| **Lens Mount** | XPL (65mm) |
| **Netflix Approved** | Yes |
| **Key Advantage** | Largest ARRI sensor, extreme shallow DOF, highest resolution ARRI |
| **Availability** | **Rental only through ARRI Rental** |

---

## ARRI Color Science

### REVEAL Color Science (ALEXA 35)

- Next-generation color processing
- Enhanced skin tone rendition
- Improved handling of challenging color combinations (neon, mixed lighting)
- ARRI Textures: customizable in-camera looks

### ARRI Wide Gamut / Log C (ALEXA LF / Mini LF / 65)

| Color Space | Description |
|------------|-------------|
| **ARRI Wide Gamut** | Scene-referred wide color gamut |
| **Log C** | Logarithmic encoding for maximum dynamic range preservation |
| **Log C4** | Updated log curve for ALEXA 35 |

### ARRI Look File (.aml)

- Custom look files can be loaded for on-set monitoring
- Non-destructive — baked into proxy, NOT into RAW/log footage
- Shareable across departments (DIT, editorial, VFX)

---

## ARRIRAW Workflow

```
Camera (ARRIRAW/ARRICORE) → DIT Station → Dailies (Rec. 709 + LUT)
         ↓                                        ↓
    Archive (original RAW)                    Editorial (proxy)
         ↓                                        ↓
    VFX (EXR from RAW)                      Conform
         ↓                                        ↓
    Color Grade (DaVinci / Baselight) ← Online Assembly
         ↓
    HDR Master (Dolby Vision / HDR-10)
         ↓
    SDR Master (Rec. 709)
         ↓
    Delivery (IMF Package)
```

---

## ARRI Camera Comparison

| Feature | ALEXA 35 | Mini LF | ALEXA LF | ALEXA 65 |
|---------|----------|---------|----------|----------|
| **Sensor Format** | Super 35 | Large Format | Large Format | 65mm |
| **Max Resolution** | 4.6K | 4.5K | 4.5K | 6.5K |
| **Dynamic Range** | 17 stops | 14+ stops | 14+ stops | 14+ stops |
| **Color Science** | REVEAL | Wide Gamut/LogC | Wide Gamut/LogC | Wide Gamut/LogC |
| **Max FPS** | 330/660 | ~90 | ~90 | ~60 |
| **Weight** | 3.0 kg | 2.6 kg | 6.5 kg | ~10 kg |
| **Lens Mount** | LPL/PL/EF | LPL | LPL | XPL |
| **Best For** | All-around flagship | Gimbal/Steadicam | Studio | Prestige/IMAX |
| **Purchase** | Yes | Yes | Yes | **Rental only** |
| **Netflix** | Yes | Yes | Yes | Yes |

---

## Key Notes

1. **ARRI is #1 for narrative** — most Academy Award-winning cinematography shot on ARRI
2. **ALEXA 35 is the current flagship** — 17 stops DR is industry-leading
3. **REVEAL color science** is a generational leap for the ALEXA 35
4. **ALEXA 65 is rental-only** through ARRI Rental
5. **LPL mount** is ARRI's native large-format mount; PL adapters available
6. **ARRIRAW is uncompressed** — highest quality but largest file sizes
7. **ARRICORE** is a new compressed RGB codec exclusive to ALEXA 35
8. **All current ARRI cameras are Netflix approved**
