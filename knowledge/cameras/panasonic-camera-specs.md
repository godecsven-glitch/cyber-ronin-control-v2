# Panasonic VariCam / Cinema Camera Specifications

> **Source:** [Panasonic Cinema Camera (pro-av.panasonic.net)](https://pro-av.panasonic.net/en/cinema_camera_varicam_eva/), B&H specs, industry sources
> **Confidence:** HIGH — Official Panasonic specs + authorized retailer documentation
> **Last Updated:** 2026-02-08

---

## Overview

Panasonic's cinema cameras pioneered **Dual Native ISO** technology, which was later adopted by Sony and others. The VariCam line is known for superb low-light performance, film-like V-Log gamma curve, and robust build quality. Panasonic's S1H made history as the **first mirrorless camera ever approved by Netflix** (2019). The V-Log / V-Gamut color science is revered for its film-like characteristics.

---

## VariCam 35 (Cinema 4K — Netflix Approved)

| Parameter | Specification |
|-----------|--------------|
| **Sensor** | Super 35mm MOS |
| **Max Resolution** | 4K DCI — 4096 x 2160 (17:9) |
| **Dynamic Range** | **14+ stops** (V-Log) |
| **Dual Native ISO** | ISO 800 / ISO 5000 |
| **Recording Formats** | AVC-Intra 4K, AVC-Intra 2K 444/422, Apple ProRes 4444/HQ |
| **Max Frame Rate** | 4K @ 60fps, 2K @ 240fps |
| **Color Space** | V-Gamut (wider than film) |
| **Transfer Function** | V-Log |
| **Lens Mount** | PL (native) |
| **Media** | expressP2 cards |
| **Netflix Approved** | Yes |
| **Key Advantage** | Near-identical noise at ISO 800 and ISO 5000 |

---

## VariCam LT (Lightweight Cinema — Netflix Approved)

| Parameter | Specification |
|-----------|--------------|
| **Sensor** | Super 35mm MOS (same as VariCam 35) |
| **Max Resolution** | 4K DCI — 4096 x 2160 |
| **Dynamic Range** | **14 stops** (V-Log) |
| **Dual Native ISO** | ISO 800 / ISO 5000 |
| **Recording Formats** | AVC-Intra 4K, AVC-Intra 2K 444/422/LT, Apple ProRes 4444/HQ |
| **Max Frame Rate** | 4K @ 60fps, 2K @ 240fps |
| **Color Space** | V-Gamut |
| **Transfer Function** | V-Log |
| **Lens Mount** | PL (native), EF via adapter |
| **Weight** | ~2.7 kg (6 lbs) — magnesium body |
| **Netflix Approved** | Yes |
| **Key Advantage** | VariCam 35 image quality in compact, lightweight body |

### VariCam LT Recording Modes

| Resolution | Codec Options |
|-----------|--------------|
| 4K DCI (4096x2160) | AVC-Intra 4K |
| UHD (3840x2160) | AVC-Intra 4K |
| 2K DCI | AVC-Intra 2K 444, 2K 422, 2K-LT |
| HD (1920x1080) | AVC-Intra 444, 422, 100, LT; Apple ProRes 4444, HQ |

---

## EVA1 (Compact Cinema — S35)

| Parameter | Specification |
|-----------|--------------|
| **Sensor** | 5.7K Super 35mm |
| **Effective Resolution** | 5720 x 3016 |
| **Output Resolution** | 4K DCI (4096 x 2160), UHD (3840 x 2160) |
| **Dynamic Range** | **14 stops** (V-Log) |
| **Dual Native ISO** | ISO 800 / ISO 2500 |
| **Recording** | 4K 10-bit 4:2:2 (internal) |
| **Max Frame Rate** | 4K @ 60fps, 2K @ 240fps |
| **Color Space** | V-Gamut |
| **Transfer Function** | V-Log |
| **Lens Mount** | EF (native) |
| **Weight** | ~1.2 kg (body only) |
| **Netflix Approved** | No (but widely used as B-camera) |
| **Key Advantage** | VariCam color science in compact EF-mount body |

---

## Lumix S1H (Mirrorless Cinema — Netflix Approved)

| Parameter | Specification |
|-----------|--------------|
| **Sensor** | Full-Frame CMOS, 24.2MP |
| **Video Resolution** | 6K (5952 x 3968), 4K DCI, UHD |
| **Dynamic Range** | **14+ stops** (V-Log) |
| **Dual Native ISO** | ISO 640 / ISO 4000 (V-Log) |
| **Recording** | 10-bit 4:2:2 internal (V-Log), RAW output via HDMI |
| **Max Frame Rate** | 4K @ 60fps |
| **Color Space** | V-Gamut |
| **Transfer Function** | V-Log/V-Gamut |
| **Lens Mount** | L-mount |
| **Weight** | ~1.16 kg (body + battery) |
| **Netflix Approved** | Yes — **first mirrorless camera ever approved** |
| **Key Advantage** | Full-frame 6K, unlimited record time, V-Log |

---

## BS1H / BGH1 (Box-Style — Specialty)

| Model | Sensor | Resolution | Mount | Netflix | Notes |
|-------|--------|-----------|-------|---------|-------|
| BS1H | Full-Frame | 6K | L-mount | Specialty only | Box-style S1H sensor |
| BGH1 | Micro 4/3 | 4K | M4/3 | Specialty only | Box-style, multi-cam |

*Netflix approved for specialty shots only (crash cam, POV, rigging).*

---

## Panasonic Color Science

### V-Log / V-Gamut

| Component | Details |
|-----------|---------|
| **V-Log** | Logarithmic curve with characteristics reminiscent of negative film |
| **V-Gamut** | Color space **wider than film** — exceeds BT.2020 |
| **VariCam Look** | Signature cinematic color rendering |
| **Skin Tones** | Natural, film-like rendering particularly of warm tones |

### V-Log Characteristics

- 14+ stops of dynamic range
- Smooth highlight rolloff similar to film
- Excellent shadow detail with minimal noise (at native ISO)
- Pairs naturally with DaVinci Resolve and Baselight grading

### Color Pipeline

```
V-Gamut / V-Log capture → DIT (show LUT applied)
    ↓
Dailies (Rec. 709 + LUT)
    ↓
Color Grade → V-Log to delivery space
    ├── HDR (Rec. 2020 / PQ)
    └── SDR (Rec. 709 / BT.1886)
```

---

## Panasonic Recording Codecs

### AVC-Intra Family

| Codec | Bit Depth | Chroma | Compression | Use Case |
|-------|-----------|--------|-------------|----------|
| **AVC-Intra 4K** | 10-bit | 4:2:2 | Intraframe | Highest quality 4K |
| **AVC-Intra 2K 444** | 12-bit | 4:4:4 | Intraframe | Full color, 2K |
| **AVC-Intra 2K 422** | 10-bit | 4:2:2 | Intraframe | Standard 2K |
| **AVC-Intra 100** | 10-bit | 4:2:2 | Intraframe | HD high-quality |
| **AVC-Intra LT** | 10-bit | 4:2:0 | Intraframe | HD lightweight |

### Apple ProRes (HD modes)

| Variant | Available On |
|---------|-------------|
| ProRes 4444 | VariCam 35, VariCam LT |
| ProRes 422 HQ | VariCam 35, VariCam LT |

---

## Panasonic Camera Comparison

| Feature | VariCam 35 | VariCam LT | EVA1 | S1H |
|---------|-----------|-----------|------|-----|
| **Sensor** | S35 | S35 | S35 5.7K | FF 24.2MP |
| **Max Res** | 4K DCI | 4K DCI | 4K DCI | 6K |
| **DR** | 14+ stops | 14 stops | 14 stops | 14+ stops |
| **Dual ISO** | 800/5000 | 800/5000 | 800/2500 | 640/4000 |
| **Mount** | PL | PL/EF | EF | L-mount |
| **Weight** | ~5.5 kg | ~2.7 kg | ~1.2 kg | ~1.16 kg |
| **Codec** | AVC-Intra | AVC-Intra | 10-bit int. | 10-bit int. |
| **Netflix** | Yes | Yes | No | Yes |
| **Price** | ~$40,000 | ~$18,000 | ~$5,000 | ~$4,000 |
| **Best For** | Studio cinema | Handheld/gimbal | Doc/commercial | Indie/compact |

---

## Dual Native ISO — How It Works

Panasonic pioneered Dual Native ISO, which provides **two clean signal paths** through the sensor:

```
Scene Light → Sensor Photosite
                    ↓
         ┌─────────┴─────────┐
    Low Native ISO        High Native ISO
    (ISO 800)             (ISO 5000)
         ↓                     ↓
    Clean signal           Clean signal
    (bright scenes)        (low-light scenes)
```

- NOT digital gain — truly separate analog circuits
- Both ISO values deliver near-identical noise levels
- Allows shooting in very low light without sacrificing image quality
- Revolutionized production lighting requirements

---

## Key Notes

1. **Dual Native ISO pioneer** — Panasonic developed the technology before Sony adopted it
2. **S1H made Netflix history** — first mirrorless camera approved (2019)
3. **V-Log is film-like** — log curve characteristics reminiscent of negative film
4. **V-Gamut exceeds film** — wider color space than physical film stock
5. **VariCam LT** delivers VariCam 35 quality at half the weight
6. **L-mount alliance** — Panasonic, Leica, Sigma share the L-mount standard
7. **EVA1** is not Netflix-approved but widely used as doc/commercial B-camera
8. **AVC-Intra 4K** is the primary 4K codec for VariCam cameras
