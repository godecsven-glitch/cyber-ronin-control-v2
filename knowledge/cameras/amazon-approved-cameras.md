# Amazon Studios — Camera Requirements & Approved Workflows

> **Source:** [Amazon Studios Portal](https://portal.amazonstudios.com/), [Amazon Video Central](https://videocentral.amazon.com/)
> **Confidence:** MEDIUM-HIGH — Amazon does not publish a public approved camera list; compiled from portal documentation and industry knowledge
> **Last Updated:** 2026-02-08

---

## Overview

Unlike Netflix, Amazon Studios does **not publish a public approved camera list**. Instead, all cameras must be **pre-approved by Amazon Studios** on a per-production basis. Productions must submit a workflow document covering capture resolution, recording format, aspect ratio, and color pipeline for all cameras used — finalized **before principal photography**.

---

## Minimum Camera Requirements

| Parameter | Requirement |
|-----------|-------------|
| **Resolution** | 4K UHD minimum (3840 x 2160) for originals |
| **HDR Format** | HDR-10 (Open HDR Format) |
| **Color Space** | Camera native or ACES recommended |
| **Bit Depth** | 10-bit minimum |
| **Recording** | RAW or high-quality intraframe codec preferred |
| **Exposure** | Sufficient luminance latitude to avoid crushed blacks and noise |

### HDR Delivery Rule
- ALL HDR deliveries must include a **separate SDR source** at the same resolution
- HDR format: HDR-10 (static metadata — MaxCLL, MaxFALL, mastering display)

---

## Pre-Approval Workflow

```
1. Production selects camera(s)
2. Submit workflow document to Amazon Studios Post Executive:
   ├── Capture resolution
   ├── Recording format / codec
   ├── Aspect ratio
   ├── Color pipeline (camera color space → working space → delivery)
   └── All cameras listed (primary + B-cam + specialty)
3. Amazon Studios reviews and approves
4. Finalize BEFORE principal photography begins
5. Any changes during production require re-approval
```

---

## Cameras Commonly Used on Amazon Originals

While no official public list exists, Amazon originals commonly use the same cameras approved by Netflix and other major streamers:

### Tier 1 — Premium Cinema Cameras

| Manufacturer | Models | Notes |
|-------------|--------|-------|
| **ARRI** | ALEXA 35, ALEXA Mini LF, ALEXA LF, ALEXA 65 | Most popular for prestige content |
| **Sony** | VENICE 2 (6K/8K), VENICE | Dual-base ISO popular for mixed lighting |
| **RED** | V-RAPTOR 8K VV, MONSTRO 8K | High-resolution options |

### Tier 2 — Professional Cinema Cameras

| Manufacturer | Models | Notes |
|-------------|--------|-------|
| **Canon** | C500 Mark II, C300 Mark III, C400 | Cinema EOS line |
| **Sony** | FX9, FX6 | E-mount versatility |
| **RED** | KOMODO 6K | Compact cinema |
| **Panasonic** | VariCam 35, VariCam LT | Dual-native ISO |

### Tier 3 — Specialty / B-Camera

| Manufacturer | Models | Notes |
|-------------|--------|-------|
| **Sony** | FX3 | Compact full-frame |
| **Canon** | C70, R5 C | Compact RF mount |
| **Blackmagic** | URSA Mini Pro 12K | High-resolution specialty |
| **DJI** | Inspire 3 + X9-8K | Aerial |

---

## Color Pipeline Recommendations

### Amazon's Preferred Approach

| Stage | Recommendation |
|-------|---------------|
| **Capture** | Camera native color space (S-Gamut3, ALEXA Wide Gamut, REDWideGamut, etc.) |
| **Working Space** | ACES (Academy Color Encoding System) highly recommended |
| **Dailies** | Rec. 709 with show LUT applied |
| **HDR Grade** | Rec. 2020 / PQ (ST 2084) for HDR-10 |
| **SDR Grade** | Rec. 709 / BT.1886 |
| **Delivery** | HDR-10 + separate SDR master |

### ACES Workflow

```
Camera Native → ACES (ACEScg working space) → Output Transform
                                                  ├── HDR-10 (Rec. 2020 / PQ)
                                                  └── SDR (Rec. 709 / BT.1886)
```

---

## Resolution Requirements by Content Type

| Content Type | Resolution | Notes |
|-------------|-----------|-------|
| **Amazon Studios Originals** | 3840 x 2160 (4K UHD) | Minimum for new productions |
| **Licensed Content (HD)** | 1920 x 1080 | Minimum HD |
| **Licensed Content (SD)** | 720 x 480 / 720 x 576 | NTSC/PAL minimum |
| **Prime Video Direct** | Up to 1920 x 1080 | Self-service maximum |

---

## Key Differences: Amazon vs. Netflix Camera Requirements

| Aspect | Amazon Studios | Netflix |
|--------|---------------|---------|
| **Public Camera List** | No — per-production approval | Yes — 51+ cameras published |
| **Approval Process** | Workflow doc to Post Executive | Listed cameras pre-approved |
| **HDR Standard** | HDR-10 (open format) | Dolby Vision (proprietary) |
| **Color Pipeline** | ACES recommended | Scene-referred required |
| **90% Rule** | Not formally published | 90% on approved cameras |
| **Loudness** | -24 LKFS | -27 LKFS |

---

## Key Notes

1. **No public camera list** — approval is production-specific
2. **Workflow document required** before principal photography
3. **HDR-10 only** — Amazon does not require Dolby Vision (unlike Netflix)
4. **ACES recommended** — Amazon favors standardized color management
5. **Contact Post Executive** for current approved cameras for your specific production
6. **SDR companion required** — every HDR delivery needs matching SDR
