# Netflix — Technical Production & Delivery Specifications

> **Source:** [Netflix Partner Help Center](https://partnerhelp.netflixstudios.com/)
> **Confidence:** VERY HIGH — Extracted directly from official Netflix partner documentation
> **Last Updated:** 2026-02-08

---

## Camera & Image Capture Requirements

### Minimum Capture Standards

| Parameter | Requirement |
|-----------|-------------|
| **Sensor Resolution** | Minimum 3840 photosites across (spherical) |
| **Codec** | Lightly compressed / uncompressed RAW, or intraframe 4:2:2+ |
| **Bit Depth** | 10-bit or greater |
| **Data Rate** | Minimum 240 Mbps at 24fps |
| **Dynamic Range** | Minimum 14 stops |
| **Color Space** | Scene-referred (S.Gamut3, ALEXA Wide Gamut, REDWideGamut, etc.) |
| **Transfer Function** | Scene-referred (Slog3, Log C, Log3G10, VLog, etc.) |
| **Timecode** | Must support external jamming and metadata writing |

### Approval Rules

- **90% Rule:** 90% of final runtime must be captured on approved cameras
- **10% Exception:** Up to 10% from non-approved cameras for specialized shots (crash cams, aerials, underwater, etc.)
- **Non-Fiction:** More flexible approval criteria
- **Pre-Approval:** Non-approved camera use must be discussed with Netflix contact

### Netflix-Approved Camera List (2025/2026)

#### ARRI
| Model | Notes |
|-------|-------|
| ALEXA 35 | Current flagship |
| ALEXA LF | Large format |
| ALEXA Mini LF | Compact large format |
| ALEXA 65 | 65mm large format |

#### RED
| Model | Notes |
|-------|-------|
| V-RAPTOR [XL] 8K VV | Full-frame 8K |
| V-RAPTOR 8K VV | Full-frame 8K |
| V-RAPTOR [X] 8K VV | Extended model |
| RAPTOR 8K VV | DSMC3 |
| RANGER MONSTRO 8K VV | Full-frame 8K |
| RANGER HELIUM 8K S35 | Super 35 8K |
| RANGER GEMINI 5K S35 | Dual-sensitivity |
| MONSTRO 8K VV | Full-frame |
| HELIUM 8K S35 | Super 35 |
| KOMODO 6K | Compact 6K |

#### Sony
| Model | Notes |
|-------|-------|
| VENICE 2 (6K & 8K) | Dual-base ISO |
| VENICE | Full-frame |
| FX9 | 6K center scan mode |
| FX6 | 5K crop mode |
| FX3 | Compact cinema |

#### Canon
| Model | Notes |
|-------|-------|
| EOS C80 | Latest model |
| EOS C400 | RF mount cinema |
| EOS C700 FF | Full-frame |
| EOS C700 | Super 35 |
| EOS C500 Mark II | Full-frame 5.9K |
| EOS C300 Mark III | DGO sensor |
| EOS C300 Mark II | Legacy approved |
| EOS C70 | Compact RF mount |
| EOS R5 C | Hybrid cinema |

#### Panasonic
| Model | Notes |
|-------|-------|
| VariCam 35 | Cinema 4K |
| VariCam LT | Lightweight cinema |
| S1H | Full-frame mirrorless |
| BS1H | Box-style (specialty only) |
| BGH1 | Box-style (specialty only) |

#### Blackmagic Design
| Model | Notes |
|-------|-------|
| URSA Cine 12K LF | Large format 12K |
| URSA Mini Pro 12K | Super 35 12K |

#### Panavision
| Model | Notes |
|-------|-------|
| DXL2 | 8K Millennium |
| Millennium DXL | RED Monstro sensor |

#### DJI
| Model | Notes |
|-------|-------|
| Inspire 3 + Zenmuse X9-8K Air | Aerial — 8K CinemaDNG/ProRes RAW |

### Camera Best Practices
- Regular black balancing per manufacturer guidance
- Shoot framing charts before principal photography
- Avoid spanning clips across multiple cards
- Test color space transformations for pipeline compatibility
- Anamorphic lenses require additional resolution verification

---

## Post-Production Delivery Specifications

### Video — UHD (4K)

| Parameter | Specification |
|-----------|--------------|
| **Resolution** | 3840 x 2160 |
| **Color Space** | RGB 4:4:4 Full Range |
| **Frame Rates** | 23.976, 24, 25, 29.97, 30, 50, 59.94, 60fps |
| **Scan** | Progressive, Monoscopic |
| **Codec** | JPEG 2000 |
| **Profile (≤30fps)** | 4K IMF Single Tile Lossy, Mainlevel 6 Sublevel 3 |
| **Profile (>30fps)** | 4K IMF Single Tile Lossy, Mainlevel 7 Sublevel 4 |

### Video — HD (1080p)

| Parameter | Specification |
|-----------|--------------|
| **Resolution** | 1920 x 1080 |
| **Color Space** | RGB 4:4:4 Full Range |
| **Frame Rates** | 23.976, 24, 25, 29.97, 30, 50, 59.94, 60fps |
| **Codec** | JPEG 2000 |
| **Profile (≤30fps)** | 2K IMF Single Tile Lossy, Mainlevel 4 Sublevel 2 |
| **Profile (>30fps)** | 2K IMF Single Tile Lossy, Mainlevel 5 Sublevel 3 |

### HDR — Dolby Vision

| Parameter | Specification |
|-----------|--------------|
| **Colorimetry** | P3 D65 / SMPTE ST 2084 (PQ) |
| **Bit Depth** | 12-bit |
| **Metadata** | Dynamic metadata for color volume transformation |
| **Metadata Standard** | SMPTE ST-2086 |
| **XML Versions** | 4.0.2, 5.1.0 (CM v4) or 2.0.5 (CM v2.9) |
| **Mastering** | Netflix accepts ONLY Dolby Vision masters; downconverts to HDR10+, HDR10, SDR |

### SDR

| Parameter | Specification |
|-----------|--------------|
| **Colorimetry** | ITU-R BT.709 / D65 / ITU-R BT.1886 |
| **Bit Depth** | 10-bit |
| **Gamma** | 2.4 |

---

## Audio Specifications

### Immersive — Dolby Atmos

| Parameter | Specification |
|-----------|--------------|
| **Sample Rate** | 48 kHz |
| **Bit Depth** | 24-bit |
| **Format** | IAB (Interoperable Master Format) |
| **Bed Configurations** | All acceptable |
| **Monitoring** | 7.1.4 minimum, 79dB or 82dB SPL |

**Required Object Groups:** Dialog, Narration, Group ADR, Music, Effects, Backgrounds, Foley

### Surround — 5.1

| Parameter | Specification |
|-----------|--------------|
| **Sample Rate** | 48 kHz |
| **Bit Depth** | 24-bit |
| **Ch1** | Left |
| **Ch2** | Right |
| **Ch3** | Center |
| **Ch4** | LFE |
| **Ch5** | Left Surround |
| **Ch6** | Right Surround |

### Stereo — 2.0

| Parameter | Specification |
|-----------|--------------|
| **Sample Rate** | 48 kHz |
| **Bit Depth** | 24-bit |
| **Ch1** | Left |
| **Ch2** | Right |

### Loudness Standards

| Parameter | Specification |
|-----------|--------------|
| **Dialogue Loudness** | -27 LKFS (+/- 2 LU) per ITU-R BS.1770-1 |
| **True-Peak Limit** | -2.3 dBFS or lower on all beds/objects |
| **Maximum Level** | +18 dBu (-2 dBFS) true-peak over -20 dBFS reference |

### 5.1 → 2.0 Downmix Rules

| Channel | Adjustment |
|---------|-----------|
| Center | Lower by -3dB |
| Surrounds | Lower by minimum -3dB |
| LFE (optional) | -8dB to -12dB range, low-pass filtered at 200Hz |

---

## IMF Packaging

### Compliance Standards
- SMPTE ST 2067-21:2016, 2020, or 2023
- Immersive sound: SMPTE ST 2067-201:2019 IAB Level 0 Plug-in

### Required Components
- 1 Asset Map XML
- 1 Packing List XML
- 1+ Composition Playlist (CPL) XML files
- All referenced MXF track files

### CPL Configuration — Atmos
- 1 image virtual track
- 1 IAB virtual track
- 0–1 surround (6 channels)
- 0–1 stereo (2 channels)

### CPL Configuration — 5.1 Surround
- 1 image virtual track
- 1 surround (6 channels)
- 0–1 stereo (2 channels)

---

## Mezzanine Asset Specifications

| Dynamic Range | Format | Details |
|---------------|--------|---------|
| **HDR** | Uncompressed 16-bit TIFF (.tiff) | Resolution/AR matching final IMF |
| **SDR** | 10-bit or 16-bit DPX (.dpx) | Resolution/AR matching final IMF |

---

## VFX Specifications

### Final Shot Delivery

| Color Pipeline | Format |
|---------------|--------|
| ACES or linear | 16-bit EXR (.exr) |
| Camera Log | 16-bit DPX (.dpx) |
| 10-bit source | 10-bit DPX (.dpx) — ONLY if primary capture was 10-bit |

- Compression: Uncompressed or lossless (ZIP, PIZ)
- LOG EXRs will NOT be accepted
- Proxy: QT with color baked-in per shot

### Proxy Video Reference

| Parameter | Options |
|-----------|---------|
| **Format** | MP4, MOV |
| **Codec** | H.264, ProRes 422 HQ, ProRes 4444, DNxHD |
| **Resolution** | 640x480 to 4096x2160 |
| **Color Space** | Rec. 709 |
| **Audio** | PCM 48kHz (ProRes/DNx) or HE-AAC (H.264) |

---

## General Delivery Rules

- Native frame rates required (original capture rate)
- Original aspect ratio mandatory
- Content delivered as single asset — cannot be split
- No pulldown flags
- Uncensored source material only
- 1 second black/silence at head and tail
- All animated content requires **PSE (Photo-Sensitive Epilepsy) compliance testing**
- Netflix accepts ONLY Dolby Vision; auto-derives HDR10+, HDR10, and SDR
