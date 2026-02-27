# Paramount+ — Technical Production & Delivery Specifications

> **Sources:** [Paramount Production Hub](https://productionhub.uk.paramount.com/), Paramount+ Technical Specifications for Scripted Content (Sept 2025), industry sources
> **Confidence:** HIGH — Extracted from official Paramount technical specification documents
> **Last Updated:** 2026-02-08

---

## Overview

Paramount+ (part of Paramount Global) maintains detailed technical specifications for scripted original content through its Production Hub. Paramount publishes specific camera, resolution, codec, and delivery requirements for all scripted UHD projects.

---

## Camera Requirements

### Scripted UHD Content

| Parameter | Requirement |
|-----------|-------------|
| **Sensor Resolution** | True 4K sensor — native 4096 x 2160 pixel resolution or greater |
| **Capture Codec** | Highest possible bit rate for camera's codec |
| **Recording Format** | RAW preferred; high-quality intraframe codec acceptable |

### Camera Selection
- Camera selection discussed during pre-production with Paramount post team
- No publicly published "approved camera list" like Netflix
- Cameras must meet true 4K native sensor requirement

---

## Video Delivery Specifications

### Supported Resolutions

| Category | Resolutions |
|----------|------------|
| **3.8K UHD** | 3840 x 2160, 3840 x 2076, 3840 x 2021, 3840 x 1920 |
| **4K** | 4096 x 2304, 4096 x 2214, 4096 x 2160, 4096 x 2048 |
| **6K** | Supported (camera-dependent) |
| **8K** | Supported (camera-dependent) |

### Aspect Ratios & Delivery Resolution

| Aspect Ratio | Delivery Resolution |
|-------------|-------------------|
| 1.78:1 (16:9) full frame | 3.8K (3840 x 2160) |
| 1.85:1 letterbox | 3.8K (3840 x 2076) |
| 2.00:1 | 3.8K (3840 x 1920) |
| 2.39:1 scope | 3.8K (3840 x 1607) |

### Timecode

| Parameter | Specification |
|-----------|--------------|
| **Start of Program (SOP)** | **MUST be 01:00:00:00** (Hour 1) |
| **Timecode Type** | Drop-frame for 29.97fps, non-drop for 23.976/24/25fps |

### Frame Rates

| Rate | Usage |
|------|-------|
| 23.976fps | Film standard |
| 24fps | True 24 |
| 25fps | PAL territories |
| 29.97fps | NTSC standard |

---

## Audio Specifications

### Technical Parameters

| Parameter | Specification |
|-----------|--------------|
| **Format** | 24-bit uncompressed PCM digital audio |
| **Sample Rate** | 48 kHz |
| **True Peak** | Never exceed **-2 dBTP** in any track |
| **Loudness** | -24 LKFS (±2 LU) per ATSC A/85 |

### Channel Configurations

| Format | Configuration |
|--------|--------------|
| **Dolby Atmos** | Object-based (7.1.4 bed) — for prestige content |
| **5.1 Surround** | L, R, C, LFE, Ls, Rs |
| **Stereo 2.0** | L, R |

### Required Audio Deliverables

| Element | Format |
|---------|--------|
| Full Mix 5.1 | PCM 24-bit/48kHz |
| Full Mix 2.0 | PCM 24-bit/48kHz |
| Music & Effects (M&E) 5.1 | PCM 24-bit/48kHz |
| Dolby Atmos (if applicable) | ADM BWF or IAB |
| Audio Description | PCM 24-bit/48kHz, Stereo |

---

## HDR Specifications

### Dolby Vision

| Parameter | Specification |
|-----------|--------------|
| **Format** | Dolby Vision (Profile 5 or 8.1) |
| **Color Space** | Rec. 2020 / P3 D65 |
| **Transfer Function** | SMPTE ST 2084 (PQ) |
| **Metadata** | Dynamic Dolby Vision metadata per frame |
| **Mastering** | 1000 nit or 4000 nit target (production-specific) |

### HDR10

| Parameter | Specification |
|-----------|--------------|
| **Color Space** | Rec. 2020 |
| **Transfer Function** | SMPTE ST 2084 (PQ) |
| **Metadata** | Static (MaxCLL, MaxFALL, mastering display) |

### SDR Companion

| Parameter | Specification |
|-----------|--------------|
| **Color Space** | Rec. 709 |
| **Transfer Function** | BT.1886 (Gamma 2.4) |
| **Delivery** | Separate SDR master required |

---

## Delivery Format

### IMF Package

| Component | Requirement |
|-----------|-------------|
| **Standard** | SMPTE ST 2067-21 |
| **Video Codec** | JPEG 2000 |
| **Audio** | PCM in MXF track files |
| **Subtitles** | TTML in MXF |
| **Packaging** | Asset Map, Packing List, CPL, MXF tracks |

### Required Masters

| Master | Resolution | Dynamic Range |
|--------|-----------|---------------|
| UHD HDR (Dolby Vision) | 3840 x 2160 | Dolby Vision |
| UHD SDR | 3840 x 2160 | SDR (Rec. 709) |
| HD SDR | 1920 x 1080 | SDR (Rec. 709) |

---

## Streaming Quality

### Paramount+ Plan Tiers

| Tier | Resolution | HDR | Audio |
|------|-----------|-----|-------|
| **Paramount+ with SHOWTIME** | 4K UHD | Dolby Vision, HDR10 | Dolby Atmos (select) |
| **Paramount+ Essential** | 1080p HD | No | 5.1 (select) |

---

## Post-Production Guidelines

### Episode Delivery Procedures

| Phase | Requirements |
|-------|-------------|
| **Rough Cut** | QuickTime H.264, stereo audio |
| **Fine Cut** | ProRes 422 HQ, 5.1 temp mix |
| **Final Delivery** | IMF package per specifications |
| **Textless Elements** | Clean backgrounds for all text/graphics |

### Required Deliverables Checklist

| Element | Format |
|---------|--------|
| Final IMF Package (HDR + SDR) | SMPTE ST 2067-21 |
| Dolby Atmos Mix (if applicable) | ADM BWF or IAB |
| 5.1 Surround Mix | PCM 24-bit/48kHz |
| Stereo Mix | PCM 24-bit/48kHz |
| M&E 5.1 | PCM 24-bit/48kHz |
| Audio Description | PCM Stereo |
| Closed Captions | SCC (CEA-608) or TTML |
| Subtitles | TTML |
| Textless Elements | Matching resolution/format |
| Key Art / Stills | Per marketing spec |
| Metadata | Paramount XML format |

---

## Key Notes

1. **True 4K Sensor Required:** Paramount explicitly requires native 4096x2160+ sensor — no upscaled cameras
2. **SOP at 01:00:00:00:** Program must start at Hour 1 timecode — this is mandatory
3. **True Peak -2 dBTP:** Strict true peak limit across all audio tracks
4. **Highest Bit Rate:** Must use maximum bit rate available for chosen camera codec
5. **Multiple Aspect Ratios:** Paramount supports various deliverable resolutions per aspect ratio
