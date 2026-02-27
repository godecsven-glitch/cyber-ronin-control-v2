# EBU — European Broadcasting Union Standards

> **Source:** [EBU Technology & Innovation (tech.ebu.ch)](https://tech.ebu.ch/), EBU R 128 documentation
> **Confidence:** HIGH — Official EBU standards documentation
> **Last Updated:** 2026-02-08

---

## Overview

The European Broadcasting Union (EBU) is the world's largest alliance of public service media organizations, with members in 56 countries. EBU develops technical standards for European broadcasting, with **EBU R 128** being the most widely adopted loudness standard globally. EBU also co-developed SMPTE ST 2110 (IP production) and coordinates European broadcast technology initiatives.

---

## EBU R 128 — Loudness Normalization Standard

### The Core Standard

| Parameter | Specification |
|-----------|--------------|
| **Target Loudness** | **-23 LUFS** (Integrated) |
| **Measurement** | ITU-R BS.1770 |
| **Unit** | LUFS (Loudness Units Full Scale) / LU (Loudness Units) |
| **First Issued** | August 2010 |
| **Current Version** | v5.0 (November 2023) |

### Tolerances

| Content Type | Tolerance |
|-------------|-----------|
| **Live programmes** | ±1.0 LU |
| **Pre-recorded / file-based** | ±0.5 LU |

### Measurement Modes (EBU Mode)

| Mode | Window | Purpose |
|------|--------|---------|
| **Momentary (M)** | 400 ms sliding window | Instantaneous loudness |
| **Short-term (S)** | 3 second sliding window | Averaged recent loudness |
| **Integrated (I)** | Start to finish | Whole programme loudness |

### True Peak Limiting

| Parameter | Specification |
|-----------|--------------|
| **Maximum True Peak** | -1 dBTP |
| **Measurement** | ITU-R BS.1770 true peak metering |

---

## R 128 Supplements

### R 128 s1 — Loudness Parameters for Short-Form Content

| Parameter | Specification |
|-----------|--------------|
| **Target** | -23 LUFS (same as long-form) |
| **Application** | Commercials, promos, trailers, interstitials |

### R 128 s2 — Loudness in Streaming

| Parameter | Specification |
|-----------|--------------|
| **Standard Target** | -23 LUFS (broadcaster-controlled) |
| **Streaming Interim Target** | **-18 LUFS** (if broadcaster chooses) |
| **Music-Predominant Content** | -16 LUFS permitted |
| **PLR (Peak-to-Loudness Ratio)** | No greater than 15 dB |
| **Context** | Streaming recognized as increasingly important distribution |

### R 128 s3 — Loudness Metering

| Parameter | Specification |
|-----------|--------------|
| **Meter Specification** | EBU Mode meter display requirements |
| **Scale** | Relative scale (-23 LUFS = 0 LU) or absolute (LUFS) |
| **Display** | Momentary, Short-term, Integrated simultaneously |

### R 128 s4 — Dialog Intelligibility (2023 — NEW)

| Parameter | Specification |
|-----------|--------------|
| **Issue Addressed** | Dialog drowned by music/effects in cinematic content |
| **Loudness-to-Dialog Ratio** | Must not exceed **5 LU** |
| **Application** | Cinematic content delivered to broadcast/streaming |
| **Purpose** | Ensure dialog clarity without viewer volume adjustments |

---

## Loudness Standards Comparison: EBU vs. Others

| Standard | Target | Peak | Region | Used By |
|----------|--------|------|--------|---------|
| **EBU R 128** | -23 LUFS | -1 dBTP | Europe | BBC, ITV, ARD, ZDF, RAI, etc. |
| **ATSC A/85** | -24 LKFS | -2 dBTP | US | NBC, CBS, ABC, Fox |
| **Netflix** | -27 LKFS | -2 dBTP | Global | Netflix streaming |
| **Amazon** | -24 LKFS | -2 dBTP | Global | Amazon streaming |
| **Red Bull** | -23 LUFS | -8 dBTP | Global | Red Bull Media House |
| **ARIB TR-B32** | -24 LKFS | -1 dBTP | Japan | NHK, Japanese broadcasters |
| **FreeTV OP-59** | -24 LKFS | -2 dBTP | Australia | Australian broadcasters |

**Note:** LUFS and LKFS are identical measurements — different naming conventions (EBU uses LUFS, ATSC uses LKFS).

---

## EBU Technical Recommendations for Production

### Video Standards

| Recommendation | Topic |
|---------------|-------|
| **R 137** | HDTV production standards |
| **R 138** | UHDTV production standards |
| **R 143** | HDR production and programme exchange |
| **R 148** | HFR (High Frame Rate) for live production |

### Audio Standards

| Recommendation | Topic |
|---------------|-------|
| **R 128** | Loudness normalization (detailed above) |
| **R 68** | Alignment level in digital audio production |
| **R 123** | Audio levels for broadcast |

### Live Production

| Recommendation | Topic |
|---------------|-------|
| **R 148** | HFR (High Frame Rate) for live sports |
| **Tech 3357** | EBU Live IP Software Toolkit (LISTS) |
| **Tech 3371** | Media nodes and media flows in IP production |

---

## EBU Role in IP Production (ST 2110)

EBU co-developed SMPTE ST 2110 alongside SMPTE and VSF:

| Contribution | Details |
|-------------|---------|
| **Co-development** | EBU engineers contributed to ST 2110 suite design |
| **Emmy Award** | 2025 Engineering Emmy shared by SMPTE, EBU, VSF |
| **LISTS** | EBU Live IP Software Toolkit for testing ST 2110 |
| **Deployment** | EBU members leading IP production adoption across Europe |

---

## EBU Content Exchange Standards

### Eurovision Technical Standards

| Standard | Application |
|----------|-------------|
| **N1** | HD video exchange format (1080i/50) |
| **N19** | Subtitle exchange format |
| **N20** | Audio description exchange |
| **STL** | Subtitle format (EBU Tech 3264) |

### File-Based Exchange

| Format | Specification |
|--------|--------------|
| **MXF** | Material Exchange Format — primary file-based exchange |
| **IMF** | Interoperable Master Format — aligned with SMPTE ST 2067 |
| **BWF** | Broadcast Wave Format — standard broadcast audio file |

---

## Live Production Loudness Management

### For Live Broadcasts

```
Audio Source → Loudness Meter (EBU Mode)
    ↓
AGC (Automatic Gain Controller)
    ├── Momentary (400ms) feedback loop
    ├── Short-term (3s) monitoring
    └── Integrated (programme) tracking
    ↓
Limiter → True Peak ceiling (-1 dBTP)
    ↓
Broadcast Output (-23 LUFS ±1 LU)
```

### For File-Based Content

```
Final Mix → Loudness Measurement (Integrated)
    ↓
Normalize to -23 LUFS (±0.5 LU)
    ↓
True Peak Check (-1 dBTP max)
    ↓
Dialog Intelligibility Check (R 128 s4: ≤5 LU ratio)
    ↓
Delivery
```

---

## Key Notes

1. **-23 LUFS** is the European broadcast standard (vs. -24 LKFS in US)
2. **LUFS = LKFS** — identical measurement, different naming convention
3. **R 128 s4 (2023)** is new — addresses the #1 viewer complaint: "can't hear the dialog"
4. **Streaming target** can be raised to -18 LUFS or -16 LUFS (music) per R 128 s2
5. **Live tolerance** is wider (±1.0 LU) than pre-recorded (±0.5 LU)
6. **True Peak limit** is -1 dBTP in EBU (stricter than ATSC's -2 dBTP)
7. **EBU co-developed ST 2110** — the future of IP-based live production
