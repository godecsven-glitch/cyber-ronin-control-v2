# Hulu — Technical Delivery Specifications

> **Sources:** [Hulu Content Partner Guidebook v5.0](https://assets.hulu.com/portaldocuments/ContentPartnerGuidebook_v5.0.pdf), Hulu ad specs, industry sources
> **Confidence:** MEDIUM — Hulu partner docs are partially restricted; now merged with Disney+
> **Last Updated:** 2026-02-08

---

## Overview

Hulu is now part of the Disney+ ecosystem following the Disney/Hulu merger. Hulu operates two distinct delivery paths:
1. **Hulu SVOD** — Subscription video-on-demand content
2. **Hulu DMVPD** — Digital multichannel video programming distributor (live TV)

Partners delivering to both services must follow specifications for each section. As of 2026, Hulu content is increasingly delivered through Disney+ infrastructure.

---

## Video Specifications

### Resolution & Format

| Parameter | Specification |
|-----------|--------------|
| **Maximum Resolution** | 4K UHD (3840 x 2160) — select titles |
| **Standard Resolution** | 1920 x 1080 (Full HD) |
| **Minimum Resolution** | 1280 x 720 (HD) |
| **Scan Type** | Progressive only |
| **Aspect Ratio** | 16:9 (1.78:1) standard; letterbox for wider ratios |

### Accepted Codecs

| Codec | Container | Preference |
|-------|-----------|-----------|
| **Apple ProRes 422 HQ** | .mov | Preferred |
| **Apple ProRes 4444** | .mov | Accepted |
| **DNxHD / DNxHR** | .mxf | Accepted |
| **AVC / H.264** | .mp4, .mov | Accepted |
| **MPEG-2** | .mpg, .ts | Legacy |

### Frame Rates

| Rate | Notes |
|------|-------|
| 23.976fps | Film standard |
| 24fps | True 24 |
| 25fps | PAL territories |
| 29.97fps | NTSC standard |
| 30fps | Accepted |
| 59.94fps | Sports / live events |

### HDR Support

| Parameter | Specification |
|-----------|--------------|
| **HDR10** | Supported on select titles |
| **Dolby Vision** | Supported on select titles |
| **HDR10+** | Added via Disney+ integration (2026) |
| **SDR Companion** | Required for all HDR content |

---

## Audio Specifications

### Supported Formats

| Format | Channels | Availability |
|--------|----------|-------------|
| **Dolby Digital Plus 5.1** | 6 channels | Hulu originals, select titles |
| **Dolby Atmos** | Object-based | Select titles via Disney+ |
| **AAC Stereo 2.0** | 2 channels | Universal fallback |

### Technical Parameters

| Parameter | Specification |
|-----------|--------------|
| **Codec** | PCM (delivery), Dolby Digital Plus (streaming) |
| **Sample Rate** | 48 kHz |
| **Bit Depth** | 24-bit (mezzanine), 16-bit minimum |
| **Loudness** | -24 LKFS (±2 LU) per ATSC A/85 |
| **True Peak** | -2 dBTP |
| **Sync** | Audio/video must match exactly in duration |

---

## Metadata Requirements

### Required Metadata Fields

| Field | Description |
|-------|-------------|
| **Title** | Full video title |
| **Series / Season** | Series name and season number |
| **Episode** | Episode number and title |
| **Rating** | Content rating (TV-MA, TV-14, etc.) |
| **Genre** | Primary and secondary genres |
| **Synopsis** | Short and long descriptions |
| **Sunrise / Sunset** | Availability start and end dates |
| **Ad Segments** | Timecodes for ad insertion points (AVOD) |
| **Filename References** | Links to all delivered elements |

### Metadata Delivery

| Method | Recommendation |
|--------|---------------|
| **Hulu Content Portal** | Preferred — automated validation |
| **CMS XML Export** | Accepted — structured format |
| **Hand-coded XML** | **NOT recommended** — prone to errors |

---

## Delivery Structure

### SVOD Deliverables

| Element | Format |
|---------|--------|
| Video Master | ProRes 422 HQ in .mov |
| Audio (Primary) | PCM 24-bit/48kHz — 5.1 preferred |
| Audio (Stereo) | PCM 24-bit/48kHz — 2.0 |
| Closed Captions | SCC or SRT |
| Subtitles | TTML or SRT |
| Metadata | XML via Content Portal |
| Key Art | JPEG/PNG per spec |

### DMVPD Deliverables (Live TV)

| Element | Format |
|---------|--------|
| Linear Feed | Per network specifications |
| VOD Master | Same as SVOD specs |
| Metadata | Additional linear scheduling metadata |

---

## Quality Standards

| Check | Requirement |
|-------|------------|
| **Video Quality** | No visible compression artifacts |
| **Audio Sync** | Lip-sync within ±1 frame |
| **Duration Match** | Audio and video must be identical duration |
| **Caption Timing** | Synchronized to dialogue within 1 second |
| **Color Accuracy** | Verified Rec. 709 (SDR) or Rec. 2020 (HDR) |
| **Black/Silence** | Per content type specifications |

---

## Key Notes

1. **Disney+ Merger:** Hulu is now a hub within Disney+ — technical specs are converging
2. **Dual Delivery:** Partners may need separate SVOD and DMVPD deliverables
3. **Ad-Supported:** AVOD content requires ad insertion timecodes in metadata
4. **No Public Camera List:** Unlike Netflix, no published approved camera list
5. **Content Portal:** Primary delivery interface — automated validation preferred
