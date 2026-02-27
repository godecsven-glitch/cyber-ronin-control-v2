# Peacock (NBCUniversal) — Technical Specifications

> **Sources:** [NBCU Digital Guidelines](https://together.nbcuni.com/), NBCUniversal press releases, Dolby partnership announcements, industry sources
> **Confidence:** MEDIUM — Peacock production specs not publicly detailed; compiled from public NBCU documentation, Dolby announcements, and industry standards
> **Last Updated:** 2026-02-08

---

## Overview

Peacock is NBCUniversal's streaming platform, part of the Comcast/NBCUniversal family. Peacock made headlines in 2026 as the **first streaming platform to integrate Dolby's full suite of innovations**, including Dolby Vision 2 and Dolby AC-4. Production specifications follow NBCU's broader content operations standards.

---

## Dolby Technology Integration (2026)

### Industry First: Full Dolby Suite

Peacock is the first streamer to deploy:

| Technology | Description |
|-----------|-------------|
| **Dolby Vision 2** | Next-generation HDR with enhanced metadata and wider device support |
| **Dolby AC-4** | Most advanced audio codec — 50% more efficient than traditional codecs |
| **Dolby Atmos** | Immersive object-based audio |

### Live Sports in Dolby

Peacock is expanding Dolby Vision + Atmos to live sports (2026):
- Sunday Night Football
- NBA broadcasts
- MLB broadcasts

---

## Video Delivery Specifications

### Original Content

| Parameter | Specification |
|-----------|--------------|
| **Resolution** | 4K UHD (3840 x 2160) for prestige originals |
| **Standard** | 1920 x 1080 (HD) for most content |
| **Frame Rate** | Native production frame rate |
| **Scan** | Progressive only |
| **Aspect Ratio** | Original aspect ratio preserved |

### Accepted Codecs (from NBCU guidelines)

| Codec | Container | Usage |
|-------|-----------|-------|
| **Apple ProRes 422 HQ** | .mov | Preferred — minimum 800 Kbps |
| **H.264** | .mp4, .mov | Accepted — 50 Mbps bitrate |
| **DVCPro DV25** | .mxf | NTSC legacy |
| **DVCPro DV50** | .mxf | NTSC legacy |

### HDR Specifications

| Parameter | Specification |
|-----------|--------------|
| **Primary HDR** | Dolby Vision (now Dolby Vision 2) |
| **HDR10** | Supported |
| **Color Space** | Rec. 2020 / P3 D65 |
| **Transfer Function** | SMPTE ST 2084 (PQ) |
| **SDR Companion** | Required for all HDR deliveries |

---

## Audio Specifications

### Technical Parameters

| Parameter | Specification |
|-----------|--------------|
| **Codec** | Dolby AC-4 (streaming), PCM (delivery) |
| **Sample Rate** | 48 kHz |
| **Bit Depth** | 24-bit |
| **Loudness** | -24 LKFS (±2 LU) per ATSC A/85 |
| **True Peak** | -2 dBTP |

### Supported Audio Formats

| Format | Channels | Notes |
|--------|----------|-------|
| **Dolby Atmos** | Object-based | Via Dolby AC-4 encoding |
| **Dolby Digital Plus 5.1** | 6 channels | Standard surround |
| **AAC Stereo 2.0** | 2 channels | Base compatibility |

### Dolby AC-4 Advantages

| Feature | Benefit |
|---------|---------|
| **Efficiency** | 50% more efficient than Dolby Digital Plus |
| **Atmos Support** | Native Dolby Atmos carrying capability |
| **Personalization** | Dialog enhancement built into codec |
| **Loudness** | Intelligent loudness management |

---

## NBCU Content Delivery Standards

### Required Deliverables (Originals)

| Element | Format |
|---------|--------|
| UHD HDR Master | IMF package (Dolby Vision) |
| HD SDR Master | ProRes 422 HQ or IMF |
| Dolby Atmos Audio | ADM BWF or IAB |
| 5.1 Surround | PCM 24-bit/48kHz |
| Stereo 2.0 | PCM 24-bit/48kHz |
| Closed Captions | SCC or TTML |
| Subtitles | TTML or SRT |
| Audio Description | PCM Stereo 24-bit/48kHz |
| Metadata | NBCU XML format |

### Licensed Content

| Element | Format |
|---------|--------|
| Video Master | ProRes 422 HQ minimum |
| Audio | PCM 24-bit/48kHz, 5.1 + 2.0 |
| Captions | SCC or TTML |
| Metadata | NBCU XML format |

---

## Streaming Quality

### Peacock Plan Tiers

| Tier | Resolution | HDR | Audio |
|------|-----------|-----|-------|
| **Premium Plus** | 4K UHD | Dolby Vision 2, HDR10 | Dolby Atmos (AC-4) |
| **Premium** | 1080p HD | Limited | 5.1 |
| **Free (select content)** | 720p–1080p | No | Stereo |

---

## NBCU Sustainability

NBCUniversal holds the record for most **EMA Green Seals** in a single year:
- **59 Green Seals** awarded in one year
- Active participant in sustainable production initiatives
- Green production practices integrated into NBCU original content

---

## Quality Control

| Check | Requirement |
|-------|------------|
| **Video QC** | Automated + manual review per NBCU standards |
| **Audio QC** | Loudness, channel mapping, Atmos object validation |
| **HDR QC** | Dolby Vision metadata verification |
| **Caption QC** | Timing, accuracy, ADA compliance |
| **AC-4 QC** | Dolby AC-4 encode verification (new for 2026) |

---

## Key Differentiators

1. **Dolby Vision 2 First:** Peacock is the first platform to deploy next-gen Dolby Vision 2
2. **Dolby AC-4 First:** First streamer with Dolby's most efficient audio codec
3. **Live Sports HDR:** Expanding Dolby Vision + Atmos to live sports (NFL, NBA, MLB)
4. **NBCU Ecosystem:** Content flows across Peacock, NBC, Bravo, USA, Syfy, E!, MSNBC
5. **EMA Green Leader:** NBCU holds record for most EMA Green Seals
6. **Dialog Enhancement:** Dolby AC-4 enables viewer-controlled dialog level adjustment
