# HBO / Max (Warner Bros. Discovery) — Technical Specifications

> **Sources:** [WBD Content Partner Hub](https://partnerhub.warnermediagroup.com/), HBO Camera Assessment Series, industry reporting
> **Confidence:** MEDIUM-HIGH — Partner Hub partially accessible; supplemented by Camera Assessment Series data and industry standards
> **Last Updated:** 2026-02-08

---

## Overview

HBO / Max (formerly HBO Max) is operated by Warner Bros. Discovery. WBD maintains a **Content Partner Hub** with detailed specifications for original and licensed content delivery. HBO is known for the **Camera Assessment Series (CAS)**, a decade-long initiative testing and evaluating cinema cameras for original productions.

---

## Camera Assessment Series (CAS)

The HBO Camera Assessment Series is an industry-leading project evaluating camera performance for HBO/Max productions. Now in its 10th+ year, CAS tests cameras under controlled conditions.

### Cameras Evaluated in Recent CAS

| Camera | Manufacturer | Notes |
|--------|-------------|-------|
| ALEXA 35 | ARRI | Current flagship evaluation |
| ALEXA Mini LF | ARRI | Large format |
| VENICE 2 | Sony | 8K full-frame |
| V-RAPTOR | RED | DSMC3 8K |
| URSA Mini Pro 12K | Blackmagic | 12K Super 35 |
| 35mm Film | Various | Film vs. digital comparison |

### CAS Evaluation Criteria
- Dynamic range performance
- Color science / skin tone accuracy
- Noise characteristics at various ISO
- Resolution / detail rendition
- Highlight and shadow rolloff
- Lens compatibility
- Workflow integration

---

## Video Delivery Specifications

### HDR Content — Original Productions

| Parameter | Specification |
|-----------|--------------|
| **Package Format** | IMF (Interoperable Master Format) |
| **Compliance** | SMPTE ST 2067-21 App 2E |
| **Video Codec** | JPEG 2000 with interleaved Dolby Vision metadata |
| **Resolution** | 3840 x 2160 (UHD) |
| **HDR Format** | Dolby Vision (primary) |
| **Color Space** | Rec. 2020 / P3 D65 |
| **Transfer Function** | SMPTE ST 2084 (PQ) |
| **Frame Rate** | Native — continuous and constant throughout |
| **Aspect Ratio** | Original aspect ratio preserved |

### SDR Content — Licensed

| Parameter | Specification |
|-----------|--------------|
| **Resolution (HD)** | 1920 x 1080 |
| **Color Space** | Rec. 709 |
| **Frame Rate** | Native frame rate |
| **Upconversion** | Native SD must be upconverted to HD (1920x1080) with pillar-box |

### General Video Rules

| Rule | Details |
|------|---------|
| **Native Frame Rate** | Must be maintained — no frame rate conversion |
| **Constant Frame Rate** | Must be continuous and constant throughout duration |
| **Original Aspect Ratio** | Must be preserved |
| **SD Content** | Must be upconverted and delivered as HD with pillar-box |
| **Version** | Seamless/continuous version required |

---

## Audio Specifications

### Supported Formats

| Format | Channels | Usage |
|--------|----------|-------|
| **Dolby Atmos** | Object-based | Original prestige content |
| **Dolby Digital Plus 5.1** | 6 channels | Standard surround |
| **AAC Stereo 2.0** | 2 channels | Base compatibility |

### Technical Parameters

| Parameter | Specification |
|-----------|--------------|
| **Sample Rate** | 48 kHz |
| **Bit Depth** | 24-bit |
| **Loudness** | -24 LKFS (±2 LU) per ATSC A/85 |
| **True Peak** | -2 dBTP |
| **Codec (delivery)** | PCM in MXF track files |

---

## Streaming Quality

### Max Platform Capabilities

| Tier | Resolution | HDR | Audio |
|------|-----------|-----|-------|
| **Ultimate AD Free** | 4K UHD | Dolby Vision, HDR10 | Dolby Atmos |
| **AD Free** | 1080p HD | No | 5.1 |
| **With Ads** | 1080p HD | No | Stereo |

---

## IMF Packaging Requirements

### HDR Package Structure

| Component | Requirement |
|-----------|-------------|
| **Asset Map** | 1 XML |
| **Packing List** | 1 XML |
| **Composition Playlist** | 1+ CPL XML |
| **Image Track** | JPEG 2000 with Dolby Vision metadata |
| **Audio Tracks** | PCM 24-bit/48kHz in MXF |
| **Subtitle Tracks** | TTML in MXF |

### Required Deliverables

| Deliverable | Format |
|-------------|--------|
| UHD HDR Master (Dolby Vision) | IMF package |
| HD SDR Master | IMF package |
| Dolby Atmos Audio | IAB in IMF |
| 5.1 Surround | PCM in MXF |
| Stereo 2.0 | PCM in MXF |
| Closed Captions | TTML |
| Subtitles (localized) | TTML |
| Metadata | WBD XML format |

---

## Quality Control

### WBD QC Standards

| Check | Requirement |
|-------|------------|
| **Video QC** | Automated + manual review |
| **Audio QC** | Channel mapping, loudness, sync |
| **HDR QC** | Dolby Vision metadata validation |
| **Subtitle QC** | Timing, accuracy, formatting |
| **Continuity** | Frame rate constancy verification |
| **Aspect Ratio** | Original AR preservation check |

### Contact
- **Technical Support:** WMContentAcquisitions@warnermedia.com

---

## Key Differentiators

1. **Camera Assessment Series:** HBO is the only platform with a public, ongoing camera evaluation program
2. **Film Heritage:** HBO still evaluates 35mm film alongside digital in CAS
3. **Dolby Vision IMF:** HDR content requires DV metadata interleaved in JPEG 2000
4. **SD Upconversion:** Legacy SD content must be upconverted to 1920x1080
5. **Constant Frame Rate:** Strict requirement for continuous, constant frame rate
6. **Creative Latitude:** No published "approved camera list" — CAS informs but doesn't restrict
