# Apple TV+ — Production & Technical Delivery Specifications

> **Sources:** [Apple TV Partners](https://tvpartners.apple.com/), [iTunes Asset Guide](https://help.apple.com/itc/videoaudioassetguide/), industry reporting
> **Confidence:** MEDIUM — Apple production specs are NDA-restricted; compiled from partner portal references, public Apple documentation, and industry knowledge
> **Last Updated:** 2026-02-08

---

## Overview

Apple TV+ is known for maintaining the **highest visual and audio quality standards** among streaming platforms. Apple does not publish detailed production specifications publicly — partners receive requirements under NDA. Apple's emphasis on premium quality is evident in their consistent use of Dolby Vision, Dolby Atmos, and high-bitrate 4K streaming.

---

## Camera & Production Requirements

### Known Camera Standards (from Apple TV+ Productions)

| Parameter | Requirement (Inferred) |
|-----------|----------------------|
| **Minimum Resolution** | 4K UHD (3840 x 2160) |
| **Preferred Capture** | RAW or high-quality log codec |
| **Bit Depth** | 10-bit minimum, 12-bit preferred |
| **Color Space** | Wide gamut (ACES workflow common) |
| **Dynamic Range** | HDR capture mandatory for originals |

### Cameras Used on Apple TV+ Productions (Examples)

| Production | Camera | DP |
|-----------|--------|-----|
| The Studio | ARRI ALEXA 35 | Single-camera, single-lens approach |
| Severance | ARRI ALEXA Mini LF | — |
| Killers of the Flower Moon | ARRI ALEXA LF | Rodrigo Prieto |
| Foundation | RED V-RAPTOR | — |
| Napoleon | ARRI ALEXA LF / 65 | Dariusz Wolski |

**Note:** Apple allows creative freedom in camera selection but all productions deliver in 4K Dolby Vision.

---

## Video Delivery Specifications

### Originals — IMF Delivery

| Parameter | Specification |
|-----------|--------------|
| **Package Format** | IMF (Interoperable Master Format) |
| **Video Codec** | JPEG 2000 |
| **Compliance** | SMPTE ST 2067-21 |
| **UHD Resolution** | 3840 x 2160 |
| **HD Resolution** | 1920 x 1080 |
| **Frame Rates** | 23.976, 24, 25, 29.97fps (native) |
| **Scan** | Progressive only |

### HDR Specifications

| Parameter | Specification |
|-----------|--------------|
| **Primary HDR** | Dolby Vision (mandatory for originals) |
| **Profile** | Profile 5 (dual-layer) / Profile 8.1 (single-layer) |
| **HDR10** | Derived from Dolby Vision master |
| **HDR10+** | Now supported on compatible devices |
| **Color Volume** | P3 D65 container, Rec. 2020 gamut |
| **Transfer Function** | SMPTE ST 2084 (PQ) |
| **Peak Luminance** | Up to 4000 nits mastering target |

### SDR Specifications

| Parameter | Specification |
|-----------|--------------|
| **Color Space** | Rec. 709 |
| **Transfer Function** | BT.1886 (Gamma 2.4) |
| **Bit Depth** | 10-bit |
| **Delivery** | Separate SDR master required |

---

## Audio Specifications

### Apple's Audio Emphasis

Apple TV+ is the most audio-forward streaming platform, emphasizing:
- **Dolby Atmos** as default for all originals
- **Spatial Audio** with head tracking support
- **Lossless audio** support on Apple devices

### Supported Formats

| Format | Channels | Notes |
|--------|----------|-------|
| **Dolby Atmos** | Object-based (7.1.4 bed minimum) | Default for originals |
| **Spatial Audio** | Binaural rendering from Atmos | AirPods / Apple devices |
| **Dolby Digital Plus 7.1** | 8 channels | Surround fallback |
| **Dolby Digital Plus 5.1** | 6 channels | Standard surround |
| **AAC Stereo 2.0** | 2 channels | Base compatibility |

### Technical Parameters

| Parameter | Specification |
|-----------|--------------|
| **Sample Rate** | 48 kHz (delivery); supports 44.1–192 kHz playback |
| **Bit Depth** | 24-bit |
| **Loudness** | -24 LKFS (±2 LU) — Apple standard |
| **True Peak** | -2 dBTP |
| **Lossless** | Apple Lossless (ALAC) — 16-bit/44.1kHz to 24-bit/48kHz |

### Dolby Atmos Mixing Requirements

| Parameter | Specification |
|-----------|--------------|
| **Monitoring** | 7.1.4 minimum mix room |
| **SPL Calibration** | 79dB or 82dB per channel |
| **Bed Channels** | 7.1.4 standard |
| **Objects** | Dynamic objects for dialogue, effects, music elements |
| **Near-Field Mix** | Stereo near-field QC required |
| **Spatial Audio QC** | Binaural render verification on AirPods |

---

## iTunes / Apple TV Store — Licensed Content

### Video Asset Requirements

| Parameter | Specification |
|-----------|--------------|
| **Codec** | Apple ProRes 422 HQ (minimum) or ProRes 4444 |
| **Resolution** | 3840 x 2160 (4K), 1920 x 1080 (HD) |
| **Frame Rate** | Native to production |
| **Color Space (SDR)** | Rec. 709 |
| **Color Space (HDR)** | Rec. 2020 / P3 D65 |

### Audio Asset Requirements

| Parameter | Specification |
|-----------|--------------|
| **Codec** | PCM or AAC |
| **Sample Rate** | 48 kHz standard |
| **Bit Depth** | 24-bit (PCM delivery) |
| **Channels** | 5.1 preferred, stereo 2.0 required |
| **Atmos** | Dolby Atmos ADM BWF or IAB |

---

## Apple TV Channels — Third-Party

For Apple TV Channels partners:

| Deliverable | Requirement |
|-------------|-------------|
| Video | ProRes 422 HQ or IMF |
| Audio | PCM 24-bit/48kHz, 5.1 + 2.0 |
| Subtitles | TTML |
| Metadata | Apple XML format |
| Key Art | Per Apple Channels spec |

---

## Quality Standards

| Aspect | Apple Standard |
|--------|---------------|
| **Streaming Bitrate** | Among highest in industry (~40+ Mbps for 4K DV) |
| **Compression** | HEVC with Dolby Vision metadata |
| **QC** | Rigorous manual + automated review |
| **Color Accuracy** | P3 wide color gamut display targeting |
| **Audio QC** | Atmos → 5.1 → 2.0 downmix verification |
| **Spatial Audio** | AirPods binaural rendering verification |

---

## Key Differentiators

1. **Highest Audio Standard:** Apple is the only platform requiring Spatial Audio QC with binaural rendering
2. **Dolby Atmos Default:** Every Apple original ships in Atmos — not optional
3. **Streaming Bitrate:** Apple consistently delivers the highest bitrate among streamers
4. **Lossless Support:** ALAC lossless audio available on Apple devices
5. **HDR10+ Added:** Apple now supports HDR10+ alongside Dolby Vision
6. **Creative Freedom:** No published "approved camera list" — DP has significant latitude
7. **NDA Specs:** Detailed production specifications provided only to contracted partners
