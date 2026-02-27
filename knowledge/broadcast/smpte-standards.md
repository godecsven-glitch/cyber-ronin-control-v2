# SMPTE Standards — Broadcast & Production Technical Specifications

> **Source:** [SMPTE (smpte.org)](https://www.smpte.org/), Wikipedia, industry documentation
> **Confidence:** HIGH — Official SMPTE standards documentation + industry references
> **Last Updated:** 2026-02-08

---

## Overview

The Society of Motion Picture and Television Engineers (SMPTE), founded in 1916, develops the foundational technical standards for the motion picture and television industry worldwide. SMPTE standards govern everything from timecode and video formats to IP-based production and HDR delivery. In 2025, SMPTE received a **Television Academy Engineering Emmy** for the ST 2110 suite.

---

## Critical SMPTE Standards for Production

### ST 2110 — Professional Media Over IP

The successor to SDI (Serial Digital Interface), ST 2110 is the standard for IP-based live production infrastructure.

| Sub-Standard | Function |
|-------------|----------|
| **ST 2110-10** | System timing and synchronization (PTP clocks) |
| **ST 2110-20** | Uncompressed video over IP |
| **ST 2110-30** | PCM audio over IP (AES 67 compatible) |
| **ST 2110-40** | Ancillary data over IP |

**Key Technical Details:**

| Parameter | Specification |
|-----------|--------------|
| **Transport** | IP multicast over managed networks |
| **Bandwidth** | Requires 10Gbps+ network infrastructure |
| **Synchronization** | PTP (Precision Time Protocol) — IEEE 1588 |
| **Bandwidth Savings** | 15–30% vs. SDI and ST 2022-6 |
| **Architecture** | Separate elementary streams (video, audio, data independent) |
| **Use Case** | Live production, playout, studio infrastructure |
| **Limitation** | Cannot be used over public internet (multicast only) |

**Why It Matters:** ST 2110 replaces physical SDI cabling with IP networking, enabling flexible routing, remote production, and scalable infrastructure.

### ST 2022 — SDI over IP (Legacy)

| Sub-Standard | Function |
|-------------|----------|
| **ST 2022-1/2** | FEC (Forward Error Correction) for IP transport |
| **ST 2022-5/6** | Full SDI signal mapped onto IP (single stream) |
| **ST 2022-7** | Seamless protection switching (redundancy) |

**Note:** ST 2022-6 was the first-generation SDI-over-IP standard. ST 2110 supersedes it with more flexible, bandwidth-efficient separate-stream architecture.

---

### ST 12M — SMPTE Timecode

The universal standard for labeling individual frames of video or film.

| Parameter | Specification |
|-----------|--------------|
| **Format** | HH:MM:SS:FF (hours:minutes:seconds:frames) |
| **Encoding** | 32-bit binary-coded decimal |
| **Parts** | ST 12M-1 (linear timecode), ST 12M-2 (vertical interval) |
| **Types** | Drop-frame (29.97fps), Non-drop-frame (24/25/30fps) |
| **Synchronization** | Supports external jamming and cross-reference |

**Timecode Frame Rates:**

| Standard | Frame Rate | Drop/Non-Drop |
|----------|-----------|---------------|
| Film | 24fps | Non-drop |
| PAL | 25fps | Non-drop |
| NTSC | 29.97fps | Drop-frame (;) |
| True 30 | 30fps | Non-drop |
| HFR | 48, 50, 59.94, 60fps | Varies |

---

### ST 2084 — Perceptual Quantizer (PQ) — HDR

The foundational HDR transfer function developed by Dolby and standardized by SMPTE.

| Parameter | Specification |
|-----------|--------------|
| **Purpose** | Electro-Optical Transfer Function (EOTF) for HDR displays |
| **Peak Luminance** | Up to 10,000 nits (cd/m²) |
| **Bit Allocation** | Perceptually optimized — more bits in visible range |
| **Used By** | Dolby Vision, HDR10, HDR10+ |
| **Advantage** | Allocates bits based on human visual perception of light |

**PQ vs. Gamma:**
```
Traditional Gamma (BT.1886): Fixed 2.4 power curve, ~100 nits peak
PQ (ST 2084): Perceptual curve, up to 10,000 nits peak
```

---

### ST 2086 — Mastering Display Color Volume Metadata

Static metadata describing the mastering environment for HDR content.

| Metadata Field | Description |
|---------------|-------------|
| **RGB Primaries** | CIE 1931 xy coordinates of mastering display primaries |
| **White Point** | CIE 1931 xy coordinate of white point |
| **Max Luminance** | Maximum light level of mastering display (nits) |
| **Min Luminance** | Minimum light level of mastering display (nits) |

**Used By:** HDR10 (mandatory), Dolby Vision (incorporated), HDR10+

---

### ST 274M — HD Video Standard

| Parameter | Specification |
|-----------|--------------|
| **Resolution** | 1920 x 1080 |
| **Frame Rates** | 23.976, 24, 25, 29.97, 30, 50, 59.94, 60 |
| **Scan Types** | Progressive (p) and Interlaced (i) |
| **Aspect Ratio** | 16:9 (1.78:1) |
| **Color Space** | BT.709 |

---

### ST 2067 — Interoperable Master Format (IMF)

The delivery standard used by all major streaming platforms.

| Sub-Standard | Function |
|-------------|----------|
| **ST 2067-2** | Core constraints |
| **ST 2067-20** | Application #2 (basic) |
| **ST 2067-21** | Application #2E (extended — streaming platform standard) |
| **ST 2067-201** | Immersive Audio Bitstream (IAB) plug-in for Dolby Atmos |

**IMF Package Contents:**

| Component | Function |
|-----------|----------|
| Asset Map (XML) | Lists all assets in the package |
| Packing List (XML) | Describes all assets with checksums |
| Composition Playlist (CPL) | Defines assembly of video, audio, subtitle tracks |
| MXF Track Files | Video (JPEG 2000), audio (PCM), subtitles (TTML) |

---

## Additional Key SMPTE Standards

### Video & Image

| Standard | Description |
|----------|-------------|
| **ST 2048** | DCI (Digital Cinema) specifications |
| **ST 428** | Digital Cinema mastering and distribution |
| **ST 2065** | ACES (Academy Color Encoding System) |
| **ST 2094** | Dynamic HDR metadata (Dolby Vision, HDR10+) |
| **ST 372** | Dual-link HD-SDI |
| **ST 424** | 3G-SDI (single link HD) |
| **ST 2081** | 12G-SDI (4K single link) |
| **ST 292** | HD-SDI (1.485 Gbps) |

### Audio

| Standard | Description |
|----------|-------------|
| **ST 299** | AES audio embedded in SDI |
| **ST 2110-30** | PCM audio over IP |
| **ST 2067-201** | Immersive Audio Bitstream (IAB) — Atmos in IMF |

### Metadata & Ancillary

| Standard | Description |
|----------|-------------|
| **ST 2110-40** | Ancillary data over IP |
| **ST 334** | Closed captions in SDI |
| **ST 2086** | HDR mastering display metadata |
| **ST 2094** | Dynamic HDR metadata |
| **RP 2073** | Camera metadata dictionary |

---

## SDI Signal Standards

| Standard | Data Rate | Resolution | Use Case |
|----------|-----------|-----------|----------|
| **SD-SDI (ST 259)** | 270 Mbps | 480i/576i | Legacy SD |
| **HD-SDI (ST 292)** | 1.485 Gbps | 1080i/720p | HD broadcast |
| **3G-SDI (ST 424)** | 2.97 Gbps | 1080p | HD progressive |
| **6G-SDI (ST 2081)** | 6 Gbps | 2160p30 | 4K (limited) |
| **12G-SDI (ST 2082)** | 12 Gbps | 2160p60 | 4K full frame rate |
| **24G-SDI** | 24 Gbps | 4K HFR / 8K | Next-generation |

---

## SMPTE Standards in Production Workflow

```
CAPTURE                    PRODUCTION                 DELIVERY
─────────                  ──────────                 ────────
ST 12M (Timecode)    →    ST 2110 (IP Production)  → ST 2067 (IMF)
ST 2065 (ACES)       →    ST 292/424/2082 (SDI)    → ST 2084 (PQ/HDR)
RP 2073 (Camera Meta) →   ST 2086 (HDR Meta)       → ST 2094 (Dynamic HDR)
                           ST 2110-30 (Audio IP)     → ST 2048 (DCP/Cinema)
```

---

## Key Notes

1. **ST 2110** is replacing SDI as the backbone of live production infrastructure
2. **ST 2084 (PQ)** is the foundational HDR curve used by Dolby Vision, HDR10, and HDR10+
3. **ST 2067-21** (IMF) is THE delivery standard for all major streaming platforms
4. **ST 12M** timecode is universal — every production in the world uses it
5. **ST 2086** metadata is mandatory for all HDR content
6. **Emmy Award** in 2025 for ST 2110 — industry recognition of IP production transition
7. **12G-SDI** enables single-cable 4K, but IP (ST 2110) is the future
