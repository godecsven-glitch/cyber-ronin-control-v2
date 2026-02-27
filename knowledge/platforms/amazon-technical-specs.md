# Amazon Prime Video — Technical Delivery Specifications

> **Sources:** [Amazon Video Central](https://videocentral.amazon.com/), [Prime Video Direct](https://videodirect.amazon.com/), [Amazon Studios Portal](https://portal.amazonstudios.com/)
> **Confidence:** HIGH — Official Amazon documentation + Global Content Guide v6.0
> **Last Updated:** 2026-02-08

---

## Overview

Amazon operates two distinct delivery paths:
1. **Amazon Studios** — Original/commissioned content (highest spec requirements)
2. **Prime Video Direct (PVD)** — Self-service content distribution (more flexible specs)

---

## Video Specifications

### Resolution Requirements

| Tier | Minimum Resolution | Notes |
|------|--------------------|-------|
| **HD** | 1920 x 1080 | Minimum 1280px horizontal or 720px vertical |
| **SD** | 720 x 480 (NTSC) / 720 x 576 (PAL) | Min 640px horizontal, 260px vertical |
| **4K UHD** | 3840 x 2160 | Amazon Studios originals |

**Note:** Prime Video Direct currently supports up to 1920x1080p. 4K UHD is available through Amazon Studios path.

### Accepted Codecs

| Codec | Container | Notes |
|-------|-----------|-------|
| **Apple ProRes** (422 HQ preferred) | .mov | Primary recommended format |
| **AVC / H.264** | .mov, .mp4 | Widely supported |
| **MPEG-2** | .mpg, .ts | Legacy support |
| **DNxHD / DNxHR** | .mxf | Professional format |
| ~~ProRes 444XQ~~ | — | **No longer supported** |

### Frame Rate Requirements

| Requirement | Details |
|------------|---------|
| **Native Frame Rate** | Must match original production frame rate |
| **Scan Type** | Progressive ONLY — deinterlace before delivery |
| **Telecine** | Content at 23.976/24/25fps telecined to 29.97i must be inverse-telecined |
| **Supported Rates** | 23.976, 24, 25, 29.97, 30fps (progressive) |

### HDR Specifications

| Parameter | Specification |
|-----------|--------------|
| **Format** | HDR-10 (Open HDR Format) — MANDATORY for HDR content |
| **SDR Companion** | ALL HDR deliveries must include separate SDR source at same resolution |
| **Color Space** | Rec. 2020 |
| **Transfer Function** | SMPTE ST 2084 (PQ) |
| **Metadata** | Static metadata (MaxCLL, MaxFALL, mastering display) |

---

## Audio Specifications

### General Requirements

| Parameter | Specification |
|-----------|--------------|
| **Codec** | Uncompressed PCM |
| **Sample Rate** | 48 kHz |
| **Bit Depth** | 24-bit |
| **Duration** | Must match video duration exactly |
| **Language** | All tracks in single source must be same language |
| **Multiple Languages** | Separate source files per language |

### Channel Configurations

| Format | Channels | Notes |
|--------|----------|-------|
| **5.1 Surround** | 6 channels (L, R, C, LFE, Ls, Rs) | Preferred for originals |
| **Stereo 2.0** | 2 channels (L, R) | Minimum requirement |
| **Dolby Atmos** | Object-based | Amazon Studios originals |

### Loudness Standards

| Parameter | Specification |
|-----------|--------------|
| **Dialogue Loudness** | -24 LKFS (±2 LU) per ITU-R BS.1770 |
| **True Peak** | -2 dBTP maximum |

---

## Amazon Studios — Original Content (Higher Tier)

### Camera Requirements

- True 4K UHD sensor (3840 x 2160 minimum)
- RAW or high-quality intraframe codec capture
- Similar to Netflix: approved camera list maintained internally
- Camera selection discussed during pre-production with Amazon technical team

### Delivery Format — IMF

| Parameter | Specification |
|-----------|--------------|
| **Package** | IMF (Interoperable Master Format) |
| **Compliance** | SMPTE ST 2067-21 |
| **Video Codec** | JPEG 2000 |
| **Resolution** | 3840 x 2160 (UHD) or 1920 x 1080 (HD) |
| **Color Space (HDR)** | Rec. 2020 / PQ |
| **Color Space (SDR)** | Rec. 709 |
| **Audio** | PCM 24-bit / 48kHz in MXF tracks |

### Required Deliverables

| Deliverable | Format |
|-------------|--------|
| UHD HDR Master | IMF package (Dolby Vision or HDR-10) |
| UHD SDR Master | IMF package |
| HD SDR Master | IMF package |
| 5.1 Audio | PCM 24-bit/48kHz |
| Stereo Audio | PCM 24-bit/48kHz |
| Atmos Audio | IAB in IMF (where applicable) |
| Subtitles / CC | TTML or SRT |
| Metadata | Amazon XML format |

---

## Prime Video Direct — Self-Service

### Accepted File Formats
- .mov, .mp4, .mpg, .ts, .mxf
- Maximum resolution: 1920 x 1080
- Minimum resolution: 640 x 480 (SD)

### Metadata Requirements
- Video title, series info, ratings
- Sunrise/sunset dates (availability windows)
- Ad segment timecodes
- Filename references for all elements
- **Recommended:** Submit via Hulu Content Portal or CMS — hand-coded XML discouraged

---

## Quality Control

### Approved QC Tools
| Tool | Vendor |
|------|--------|
| BATON | Interra Systems |
| Aurora | Telestream |
| Vidchecker | Telestream |
| Pulsar | Venera Technologies |
| Originals QC / Content QC | Testronic |

### Rejection Criteria
- Obvious artifacting or quality loss from improper processing
- Incorrect frame rate or telecine artifacts
- Audio/video duration mismatch
- Multiple languages in single audio track
- Interlaced content (must be progressive)
- Resolution below minimum thresholds

---

## Key Differences: Amazon vs. Netflix

| Specification | Amazon | Netflix |
|--------------|--------|---------|
| **HDR Format** | HDR-10 mandatory | Dolby Vision mandatory (derives HDR10+/10) |
| **Camera List** | Internal/flexible | Published approved list (51+ cameras) |
| **90% Rule** | Not publicly documented | 90% runtime on approved cameras |
| **Self-Service Path** | Yes (Prime Video Direct) | No |
| **Loudness** | -24 LKFS | -27 LKFS |
| **Max Self-Service Res** | 1080p | N/A (no self-service) |
| **IMF Compliance** | SMPTE ST 2067-21 | SMPTE ST 2067-21 (2016/2020/2023) |
