# Disney+ — Production & Technical Delivery Specifications

> **Sources:** [Disney Digital Supply Chain](https://disneymasteringspecs.s3.amazonaws.com/), Disney Advertising specs, industry reporting
> **Confidence:** MEDIUM — Disney production specs are largely under NDA; compiled from public sources, advertising specs, and industry knowledge
> **Last Updated:** 2026-02-08

---

## Overview

Disney+ (part of The Walt Disney Company) maintains production and delivery specifications for original content across Disney+, Hulu (now merged), Star, and Hotstar. Unlike Netflix, Disney does **not publish** a comprehensive public-facing technical specification. Production partners receive specs under NDA.

The information below is compiled from publicly available sources, advertising documentation, and industry-standard practices known to apply to Disney productions.

---

## Streaming Quality Tiers

| Plan | Max Resolution | HDR | Audio |
|------|---------------|-----|-------|
| **Premium** | 4K UHD (3840x2160) | HDR10, Dolby Vision, HDR10+ | Dolby Atmos |
| **Standard** | 1080p Full HD | No | 5.1 Surround |
| **Basic with Ads** | 1080p Full HD | No | Stereo |

---

## Video Specifications (Inferred from Industry Standards)

### Original Content — Camera Requirements

| Parameter | Requirement (Industry Standard) |
|-----------|-------------------------------|
| **Minimum Resolution** | 4K UHD (3840 x 2160) for prestige content |
| **Codec Capture** | RAW or high-quality intraframe (similar to Netflix) |
| **Bit Depth** | 10-bit minimum, 12-bit preferred for HDR |
| **Color Space** | Wide gamut (ACES, ARRI Wide Gamut, etc.) |
| **Camera Selection** | Discussed with Disney post-production team during pre-production |

### Delivery Format

| Parameter | Specification |
|-----------|--------------|
| **Package Format** | IMF (Interoperable Master Format) |
| **Video Codec** | JPEG 2000 |
| **Compliance** | SMPTE ST 2067-21 |
| **UHD Resolution** | 3840 x 2160 |
| **HD Resolution** | 1920 x 1080 |

### HDR Delivery

| Parameter | Specification |
|-----------|--------------|
| **Primary HDR** | Dolby Vision (Profile 5 / Profile 8.1) |
| **Secondary HDR** | HDR10 (static metadata) |
| **HDR10+** | Recently added support (2026) |
| **Color Space** | Rec. 2020 / P3 D65 |
| **Transfer Function** | SMPTE ST 2084 (PQ) |
| **SDR Companion** | Required for all HDR deliveries |
| **SDR Color Space** | Rec. 709 |

### Aspect Ratios

| Content Type | Aspect Ratio |
|-------------|-------------|
| Film (theatrical) | 2.39:1 or 1.85:1 |
| Television | 1.78:1 (16:9) |
| IMAX Enhanced | 1.43:1 or 1.90:1 (expanded ratio) |
| Legacy content | Original aspect ratio preserved |

---

## Audio Specifications

### Supported Formats

| Format | Channels | Notes |
|--------|----------|-------|
| **Dolby Atmos** | Object-based | Premium tier |
| **Dolby Digital Plus 7.1** | 8 channels | Surround expansion |
| **Dolby Digital Plus 5.1** | 6 channels | Standard surround |
| **AAC Stereo 2.0** | 2 channels | Base compatibility |

### Technical Parameters

| Parameter | Specification |
|-----------|--------------|
| **Sample Rate** | 48 kHz |
| **Bit Depth** | 24-bit (delivery) |
| **Loudness** | -24 LKFS (±2 LU) — Disney standard |
| **True Peak** | -2 dBTP |
| **Codec (ads)** | PCM or AAC, minimum 192 Kbps |

---

## Dub Card / Title Card Specifications

From Disney Digital Supply Chain Dub Card Style Guide:

| Element | Requirement |
|---------|-------------|
| **Duration** | Per Disney spec (varies by content type) |
| **Resolution** | Match program resolution |
| **Branding** | Disney+ original branding where applicable |
| **Language** | Localized per territory |
| **Format** | Delivered as part of program master or separately |

---

## Disney Content Ecosystem

Disney+ originals may also require delivery specs for:

| Platform | Additional Requirements |
|----------|----------------------|
| **Disney+ Hotstar** | Regional codec/bandwidth optimization |
| **Hulu** | Now merged with Disney+ (see Hulu specs) |
| **Star** | International Disney+ brand |
| **ESPN+** | Sports-specific live production standards |
| **Disney Channels** | Traditional broadcast specs |
| **Theatrical (DCP)** | DCI-compliant Digital Cinema Package |

---

## Quality Control

| Aspect | Requirement |
|--------|-------------|
| **QC Standard** | Full automated + manual QC review |
| **PSE Testing** | Required for all animated/VFX-heavy content |
| **Subtitle QC** | Timing, accuracy, formatting review |
| **Audio QC** | Channel mapping, loudness, sync verification |
| **Color QC** | HDR/SDR trim pass verification |

---

## Key Notes

1. **NDA-Restricted:** Full Disney+ production technical specifications are provided to partners under NDA — this document reflects publicly available information
2. **Camera Selection:** Disney does not publish an "approved camera list" like Netflix — camera selection is production-specific, approved by Disney post-production
3. **IMAX Enhanced:** Select Disney+ originals support IMAX Enhanced aspect ratios (1.43:1)
4. **HDR10+ Added 2026:** Disney+ began supporting HDR10+ delivery alongside Dolby Vision and HDR10
5. **DCI Standards:** Disney theatrical releases follow full DCI (Digital Cinema Initiatives) specifications
6. **Contact:** For specific production specs, contact Disney Content Operations directly
