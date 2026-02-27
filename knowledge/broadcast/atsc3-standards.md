# ATSC 3.0 (NextGen TV) — Broadcast Standards

> **Source:** [ATSC (atsc.org)](https://www.atsc.org/nextgen-tv/), Wikipedia, NAB, industry sources
> **Confidence:** HIGH — Official ATSC documentation + industry reporting
> **Last Updated:** 2026-02-08

---

## Overview

ATSC 3.0 (marketed as **NextGen TV**) is the next-generation terrestrial television broadcast standard developed by the Advanced Television Systems Committee. It represents the most significant upgrade to over-the-air TV since the digital transition, enabling 4K HDR, immersive audio, IP-based delivery, and interactive services over broadcast spectrum.

**Current Status (2025–2026):** Signals reach ~76% of US TV households across 80 markets. South Korea has ~80% national coverage. Mandatory US transition proposed for 2028–2030.

---

## Video Specifications

| Parameter | ATSC 3.0 Specification |
|-----------|----------------------|
| **Codec** | HEVC (H.265) — mandatory |
| **Max Resolution** | 4K UHD (3840 x 2160) |
| **Max Frame Rate** | 120fps |
| **HDR** | HDR10, HLG, Dolby Vision supported |
| **Wide Color Gamut** | BT.2020 |
| **Bit Depth** | 10-bit |
| **Transfer Function** | PQ (ST 2084) and HLG (Hybrid Log-Gamma) |

### Supported Video Formats

| Resolution | Frame Rates | Scan |
|-----------|-------------|------|
| 2160p (4K UHD) | 23.976, 24, 25, 29.97, 30, 50, 59.94, 60, 120fps | Progressive |
| 1080p (Full HD) | All standard rates up to 120fps | Progressive |
| 1080i | 29.97, 30fps (field rate 59.94/60) | Interlaced |
| 720p | Up to 120fps | Progressive |

### HDR Broadcast

| Format | Support | Notes |
|--------|---------|-------|
| **HDR10** | Supported | Static metadata (ST 2086) |
| **HLG** | Supported | Backward-compatible, preferred for live |
| **Dolby Vision** | Supported | Dynamic metadata |
| **HDR10+** | Supported | Dynamic metadata (Samsung) |
| **SL-HDR** | Supported | Single-layer HDR (Technicolor) |

**HLG is preferred for live broadcast** because it's backward-compatible with SDR displays.

---

## Audio Specifications (A/342)

### Supported Audio Codecs

| Codec | Developer | Channels | Notes |
|-------|-----------|----------|-------|
| **Dolby AC-4** | Dolby | Up to 7.1.4 | Immersive object-based audio |
| **MPEG-H 3D Audio** | Fraunhofer/MPEG | Up to 7.1.4 | Height-enabled surround |

### Audio Capabilities

| Feature | Specification |
|---------|--------------|
| **Max Configuration** | 7.1.4 (height-enabled surround sound) |
| **Object-Based Audio** | Yes — both AC-4 and MPEG-H |
| **Personalization** | Viewer-adjustable dialog level |
| **Accessibility** | Audio description, multiple language tracks |
| **Immersive** | Full 3D audio with height channels |
| **Backward Compatible** | Downmix to 5.1 / stereo automatically |

---

## IP-Based Transport Layer

Unlike ATSC 1.0 (MPEG-2 transport stream), ATSC 3.0 uses IP-based delivery.

| Parameter | Specification |
|-----------|--------------|
| **Physical Layer** | OFDM (Orthogonal Frequency-Division Multiplexing) |
| **Transport** | IP-based (ROUTE/DASH for broadcast, MMTP alternative) |
| **Modulation** | LDPC + BCH coding with multiple modulation options |
| **Bandwidth** | 6 MHz channel (US), configurable bit rate |
| **Throughput** | Up to ~57 Mbps per 6 MHz channel |
| **Mobile Reception** | Yes — designed for mobile/portable devices |
| **Interactive** | Two-way communication via broadband return channel |

---

## Key Differences: ATSC 3.0 vs. ATSC 1.0

| Feature | ATSC 1.0 (Current) | ATSC 3.0 (NextGen) |
|---------|--------------------|--------------------|
| **Video Codec** | MPEG-2 | HEVC (H.265) |
| **Max Resolution** | 1080i / 720p | 4K UHD / 2160p |
| **HDR** | No | Yes (HDR10, HLG, DV) |
| **Audio** | AC-3 (Dolby Digital 5.1) | AC-4, MPEG-H (7.1.4) |
| **Transport** | MPEG-2 TS | IP-based |
| **Mobile** | Not designed for mobile | Native mobile support |
| **Interactive** | No | Yes (broadband return) |
| **Max Bitrate** | ~19.4 Mbps | ~57 Mbps |
| **Robustness** | Single PLP | Multiple PLP |

---

## Deployment Timeline

| Date | Milestone |
|------|-----------|
| **2017** | ATSC 3.0 standard finalized |
| **2019** | FCC authorizes voluntary deployment |
| **2020** | First US stations go live |
| **2022** | South Korea begins national rollout |
| **2024** | ~60 US markets active |
| **2025** | ~76% US household reach, 80 markets, South Korea ~80% |
| **2026** | Brazil targets deployment for FIFA World Cup |
| **2028** | Proposed mandatory transition (top 55 US markets) |
| **2030** | Proposed mandatory transition (all remaining US markets) |

---

## Production Implications

### What ATSC 3.0 Means for Content Creators

| Impact | Details |
|--------|---------|
| **4K HDR Broadcast** | Live 4K HDR over-the-air becomes standard |
| **HLG for Live** | HLG preferred for live production (SDR backward-compatible) |
| **Immersive Audio** | 7.1.4 Atmos/MPEG-H becomes broadcast standard |
| **Personalization** | Viewers can adjust dialog level — mix must support this |
| **Interactive** | Enhanced content, targeted advertising, data overlays |
| **Mobile** | Content must be viewable on mobile devices |

### Live Production Workflow for ATSC 3.0

```
Camera (4K HDR) → Production Switcher → HEVC Encoder
                                              ↓
Audio (Dolby AC-4 / MPEG-H) → Audio Encoder → Multiplexer
                                              ↓
                                       IP Packaging (ROUTE/DASH)
                                              ↓
                                       ATSC 3.0 Transmitter
                                              ↓
                                    Over-the-Air Broadcast (6 MHz)
```

---

## Key Notes

1. **HEVC mandatory** — all ATSC 3.0 content uses H.265, not MPEG-2
2. **HLG preferred for live** — backward-compatible with SDR displays
3. **~57 Mbps throughput** — 3x more capacity than ATSC 1.0
4. **IP-based** — fundamentally different transport from ATSC 1.0
5. **Mandatory transition proposed** — 2028 (top 55 markets), 2030 (remainder)
6. **76% US reach** already achieved as of January 2025
7. **Viewer-adjustable dialog** — productions must deliver audio that supports personalization
8. **Mobile-native** — content must work on portable devices without degradation
