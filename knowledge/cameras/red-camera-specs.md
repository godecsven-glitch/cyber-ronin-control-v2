# RED Digital Cinema — Camera System Specifications

> **Source:** [RED (red.com)](https://www.red.com/), B&H Photo specs, RED documentation
> **Confidence:** HIGH — Official specs + authorized retailer documentation
> **Last Updated:** 2026-02-08

---

## Overview

RED Digital Cinema (now part of Nikon) is a pioneer in high-resolution digital cinema, known for their proprietary REDCODE RAW (R3D) compression, modular DSMC (Digital Still and Motion Camera) architecture, and industry-leading resolution capabilities. RED cameras are used extensively in major film, television, and commercial production worldwide.

---

## Current Camera Lineup (DSMC3 Platform)

### V-RAPTOR [XL] 8K VV (Flagship — Studio)

| Parameter | Specification |
|-----------|--------------|
| **Sensor** | VV (VistaVision) Full-Frame |
| **Sensor Size** | 40.96 x 21.60 mm |
| **Max Resolution** | 8K — 8192 x 4320 |
| **Dynamic Range** | 17+ stops (highest of any RED) |
| **Recording** | REDCODE RAW (R3D) 16-bit, Apple ProRes |
| **Max Frame Rate** | 8K @ 120fps, 6K @ 160fps, 2K @ 600fps |
| **Data Rate** | Up to 800 MB/s |
| **Lens Mount** | RF or PL (interchangeable) |
| **Media** | RED CFexpress (mini-mag compatible) |
| **Body** | XL form factor (studio/shoulder mount) |
| **Netflix Approved** | Yes |

### V-RAPTOR 8K VV (Flagship — Compact)

| Parameter | Specification |
|-----------|--------------|
| **Sensor** | VV Full-Frame |
| **Max Resolution** | 8K — 8192 x 4320 |
| **Dynamic Range** | 17+ stops |
| **Recording** | REDCODE RAW 16-bit, Apple ProRes |
| **Max Frame Rate** | 8K @ 120fps |
| **Lens Mount** | RF or PL |
| **Weight** | ~4 lbs (body only) |
| **Netflix Approved** | Yes |
| **Key Advantage** | Compact form factor for gimbal/handheld with full 8K VV |

### V-RAPTOR [X] 8K VV (Extended Dynamic Range)

| Parameter | Specification |
|-----------|--------------|
| **Sensor** | VV Full-Frame (enhanced) |
| **Max Resolution** | 8K — 8192 x 4320 |
| **Dynamic Range** | 17+ stops |
| **Recording** | REDCODE RAW 16-bit, Apple ProRes |
| **Max Frame Rate** | 8K @ 120fps |
| **Special Features** | Extended highlight handling, improved low-light |
| **Netflix Approved** | Yes |

### KOMODO 6K (Compact Cinema)

| Parameter | Specification |
|-----------|--------------|
| **Sensor** | Super 35 |
| **Max Resolution** | 6K — 6144 x 3240 |
| **Dynamic Range** | 16+ stops |
| **Recording** | REDCODE RAW 16-bit |
| **Max Frame Rate** | 6K @ 40fps, 4K @ 60fps, 2K @ 120fps |
| **Lens Mount** | Canon RF (native) |
| **Weight** | ~2.1 lbs (body only) |
| **Media** | CFast 2.0 |
| **Netflix Approved** | Yes |
| **Key Advantage** | Smallest/lightest RED, RF lens ecosystem, most affordable |

---

## Legacy Models (Still Netflix-Approved)

### DSMC2 Platform

| Model | Sensor | Resolution | Format | Mount | Notes |
|-------|--------|-----------|--------|-------|-------|
| MONSTRO 8K VV | Full-Frame | 8K (8192x4320) | REDCODE RAW | PL | Full-frame DSMC2 |
| HELIUM 8K S35 | Super 35 | 8K (8192x4320) | REDCODE RAW | PL | S35 high-resolution |
| RANGER MONSTRO 8K VV | Full-Frame | 8K | REDCODE RAW | PL | Studio body, MONSTRO sensor |
| RANGER HELIUM 8K S35 | Super 35 | 8K | REDCODE RAW | PL | Studio body, HELIUM sensor |
| RANGER GEMINI 5K S35 | Super 35 | 5K (5120x2700) | REDCODE RAW | PL | Dual-sensitivity sensor |

---

## REDCODE RAW (R3D) — Proprietary Codec

### How It Works

REDCODE RAW is a visually lossless, wavelet-based compression codec that captures full sensor data in RED's proprietary R3D file format. It records 16-bit RAW data with adjustable compression ratios.

### Compression Ratios

| Setting | Ratio | Quality | Data Rate (8K 24fps) |
|---------|-------|---------|---------------------|
| **REDCODE HQ** | ~5:1 | Highest quality | ~500 MB/s |
| **REDCODE MQ** | ~8:1 | Very high quality | ~300 MB/s |
| **REDCODE LQ** | ~12:1 | High quality | ~200 MB/s |
| **REDCODE ELQ** | ~18:1 | Good quality | ~130 MB/s |

### R3D File Properties

| Property | Details |
|----------|---------|
| **Bit Depth** | 16-bit |
| **Color Space** | REDWideGamutRGB |
| **Transfer Function** | Log3G10 |
| **Debayer** | Non-destructive — adjustable in post |
| **Metadata** | Extensive (ISO, WB, exposure) adjustable in post |
| **Container** | .R3D |

---

## RED Color Science

### IPP2 (Image Processing Pipeline 2)

| Component | Details |
|-----------|---------|
| **Color Space** | REDWideGamutRGB (scene-referred) |
| **Log Curve** | Log3G10 |
| **Highlight Handling** | Improved rolloff and recovery |
| **Skin Tones** | Enhanced natural rendering |
| **LUT Support** | Standard 3D LUT pipeline |

### Color Pipeline

```
Sensor → REDWideGamutRGB / Log3G10 → R3D File
    ↓
Post-Production (REDCINE-X PRO / DaVinci / Premiere / etc.)
    ↓
Debayer to working space (ACES, Rec. 709, etc.)
    ↓
Color Grade → Delivery
```

---

## RED Camera Comparison

| Feature | V-RAPTOR XL 8K | V-RAPTOR 8K | KOMODO 6K |
|---------|---------------|-------------|-----------|
| **Sensor** | VV (Full-Frame) | VV (Full-Frame) | Super 35 |
| **Resolution** | 8K | 8K | 6K |
| **Dynamic Range** | 17+ stops | 17+ stops | 16+ stops |
| **Max FPS (max res)** | 120fps @ 8K | 120fps @ 8K | 40fps @ 6K |
| **Weight** | ~6+ lbs | ~4 lbs | ~2.1 lbs |
| **Mount** | RF/PL | RF/PL | RF |
| **Media** | CFexpress | CFexpress | CFast 2.0 |
| **Best For** | Studio/shoulder | Gimbal/handheld | Run-and-gun, B-cam |
| **Price Range** | $40,000+ | $25,000+ | $6,000+ |

---

## Post-Production Workflow

### Software Support

| Software | R3D Support | Notes |
|----------|------------|-------|
| **REDCINE-X PRO** | Full (free) | RED's native debayer tool |
| **DaVinci Resolve** | Full | Industry standard grading |
| **Adobe Premiere Pro** | Full | NLE support |
| **Avid Media Composer** | Full | Broadcast NLE |
| **Final Cut Pro** | Full | Apple ecosystem |
| **Nuke** | Full | VFX compositing |

### Recommended Workflow

```
1. Ingest R3D files → Verify checksums
2. Create dailies (Rec. 709 + show LUT)
3. Editorial (proxy or full-res R3D)
4. VFX (debayer to EXR 16-bit)
5. Online conform
6. Color grade (full-res R3D in DaVinci/Baselight)
7. Delivery (IMF / ProRes / DCP)
```

---

## Key Notes

1. **RED is now owned by Nikon** (acquired 2024) — future product integration expected
2. **REDCODE RAW** is non-destructive — ISO, white balance, exposure adjustable in post
3. **RF mount** on newer models opens access to Canon's extensive RF lens ecosystem
4. **8K resolution** provides significant reframing and crop flexibility in post
5. **KOMODO** is the most affordable Netflix-approved RED (~$6,000)
6. **V-RAPTOR** achieves 17+ stops DR — matching ARRI ALEXA 35
7. **All 10 RED models** currently on the Netflix approved list
8. **Dual-format** shooting (8K VV + 6K S35 crop) available on V-RAPTOR
