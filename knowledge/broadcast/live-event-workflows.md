# Live Event Multi-Camera Workflows

> **Source:** SVG, Links Broadcast, BlendVision, industry sources, production best practices
> **Confidence:** HIGH — Industry-standard production methodologies + professional documentation
> **Last Updated:** 2026-02-08

---

## Overview

Multi-camera live production is the backbone of broadcast events — from sports and concerts to corporate conferences and awards shows. The workflow encompasses camera placement strategy, switching methodology, audio management, graphics integration, and distribution. Modern productions are transitioning from SDI-based to IP-based (SMPTE ST 2110) infrastructure, with cloud and remote production emerging as standard practice.

---

## Production Categories & Scale

### Event Types by Complexity

| Category | Cameras | Crew | Infrastructure | Examples |
|----------|---------|------|---------------|----------|
| **Small** | 2-4 | 5-15 | Portable switcher, SDI | Corporate events, webinars, small concerts |
| **Medium** | 5-12 | 15-40 | Production truck or flypack | Conferences, mid-tier concerts, local sports |
| **Large** | 12-30 | 40-150 | OB truck(s), dedicated infrastructure | Major concerts, regional sports, awards shows |
| **Mega** | 30-100+ | 150-500+ | Multiple OB trucks, IP backbone | Super Bowl, Olympics, World Cup, major tours |

---

## Camera Positions — Standard Configurations

### Concert / Music Production

| Position | Camera Type | Lens | Purpose |
|----------|-----------|------|---------|
| **Center FOH** | Manned on tripod | Long telephoto | Lead performer close-ups (primary) |
| **Stage Left** | Manned handheld/tripod | Mid-range zoom | Side angle, musicians, instruments |
| **Stage Right** | Manned handheld/tripod | Mid-range zoom | Complementary side angle |
| **Pit Camera** | Manned handheld | Wide-angle | Low-angle hero shots, performer energy |
| **On-Stage** | Manned steadicam/handheld | Wide | Performer POV, behind-the-scenes feel |
| **Jib/Crane** | Operated crane arm | Wide zoom | Sweeping shots, stage-to-crowd reveals |
| **Crowd Cam** | Manned roving | Mid-range | Audience reactions, atmosphere |
| **High Wide** | Locked/remote | Ultra-wide | Safety shot — full stage overview |
| **Rail Cam** | Robotic/tracked | Varies | Smooth lateral movement along stage |
| **Drone** | UAV | Wide | Aerial establishing, venue scale |

### Sports Production

| Position | Camera Type | Purpose |
|----------|-----------|---------|
| **Center High (Main)** | Manned on platform | Primary game camera, wide shot |
| **Tight Center** | Manned on platform | Close-up action, player detail |
| **18-Yard / Baseline** | Manned | End zone/goal area coverage |
| **Reverse Angle** | Manned | Opposite side for replays, alternate view |
| **Handheld Sideline** | Manned roving | Player reactions, bench, interviews |
| **High End Zone** | Manned/remote | Plays toward camera, review angles |
| **Super Slo-Mo** | Specialized (240fps+) | Replay detail — key moments |
| **Skycam / Cablecam** | Robotic/cable-suspended | Overhead dynamic shots |
| **Robotic POV** | Remote PTZ/mini | Goal-mouth, net-cam, stump-cam |
| **Beauty / Establishing** | Locked | Venue exterior, cityscape, atmosphere |

### Corporate / Conference

| Position | Camera Type | Purpose |
|----------|-----------|---------|
| **Center Wide** | Manned/locked on tripod | Full stage — safety shot |
| **Speaker Close-Up** | Manned on tripod | Presenter head-and-shoulders |
| **Presentation Cam** | Locked/remote | Screen/slides capture |
| **Audience Cam** | Manned/roving | Reactions, Q&A participants |
| **Jib (optional)** | Operated crane | Opening/closing sweeps |

---

## Production Control Room (PCR) Workflow

### Signal Flow

```
CAMERAS (SDI/IP)
    ↓
Camera Control Units (CCUs) — exposure, color balance, shading
    ↓
ROUTER / IP FABRIC (Cisco, Arista, Evertz)
    ↓
┌─────────────────────────────────────────────────┐
│              PRODUCTION SWITCHER                 │
│  (Grass Valley K-Frame, Sony MVS, Ross Carbonite│
│   Blackmagic ATEM, EVS DYVI)                    │
│                                                  │
│  Inputs: Cameras + Graphics + Replay + Remote    │
│  Program Out: Main broadcast feed                │
│  Preview: Next source selection                  │
│  Aux Buses: Confidence monitors, records, feeds  │
└─────────────────────────────────────────────────┘
    ↓
DOWNSTREAM KEY (graphics overlay, bugs, lower thirds)
    ↓
MASTER CONTROL → Transmission / Streaming Encoder
```

### Key PCR Positions

| Role | Function |
|------|----------|
| **Director** | Calls all shots — "Ready 2, take 2, ready 3..." |
| **Technical Director (TD)** | Operates production switcher, executes director's calls |
| **Vision Engineer (Shader)** | Controls CCUs — camera exposure, iris, color match |
| **Audio Mixer (A1)** | Manages all audio sources, maintains loudness targets |
| **Graphics Operator** | Triggers lower thirds, scores, titles, AR elements |
| **Replay/EVS Operator** | Captures and plays back highlights/replays |
| **Producer** | Overall editorial control, timing, rundown management |
| **Script Supervisor** | Tracks rundown, calls upcoming segments |
| **Tape Operator** | Records all ISO feeds and program output |
| **Comms Engineer** | Manages intercom system (Riedel, Clear-Com) |

---

## Video Standards for Live Events

### Resolution & Frame Rate

| Event Type | Standard Resolution | Frame Rate | Notes |
|------------|-------------------|-----------|-------|
| **Broadcast Sports** | 1080i or 1080p | 50i/59.94i or 50p/59.94p | HFR (120fps) emerging |
| **Broadcast Entertainment** | 1080p | 23.976, 29.97, 59.94 | Progressive preferred |
| **UHD/4K Events** | 3840 x 2160 | 50p/59.94p | Premium tier, growing |
| **Streaming Only** | 1080p (min) | 30 or 60fps | H.264/H.265 delivery |
| **IMAG (In-Venue)** | 1080p or 4K | 60fps | LED wall display |

### HDR for Live Events

| Parameter | Specification |
|-----------|--------------|
| **Preferred Format** | HLG (Hybrid Log-Gamma) — backward-compatible with SDR |
| **Alternative** | PQ (ST 2084) for premium/cinematic events |
| **Color Space** | BT.2020 container, P3 D65 mastering typical |
| **Simultaneous Output** | HDR + SDR (parallel production or down-conversion) |
| **Key Challenge** | Matching cameras from multiple manufacturers in HDR |

---

## Audio Workflow — Live Events

### Signal Chain

```
SOURCES
├── Microphones (wireless/wired) → Stage Box
├── Line inputs (playback, comms)
├── Audience mics (ambience)
└── Music/walk-on playback
    ↓
FOH AUDIO CONSOLE (Yamaha CL/QL, DiGiCo SD, Avid S6L)
    ↓
BROADCAST AUDIO SPLIT (isolated split from FOH)
    ↓
BROADCAST AUDIO CONSOLE (Calrec, Lawo, Studer)
    ↓
┌─────────────────────────────┐
│  LOUDNESS PROCESSING        │
│  Target: -24 LKFS (US)     │
│          -23 LUFS (Europe)  │
│  True Peak: -2 dBTP / -1   │
│  Metering: EBU Mode (M/S/I)│
└─────────────────────────────┘
    ↓
EMBEDDER → SDI/IP to Production Switcher
```

### Audio Standards by Event Type

| Event Type | Loudness Target | True Peak | Format |
|------------|----------------|-----------|--------|
| **US Broadcast** | -24 LKFS | -2 dBTP | ATSC A/85 |
| **European Broadcast** | -23 LUFS | -1 dBTP | EBU R 128 |
| **Streaming** | -14 to -16 LUFS | -1 dBTP | Platform-specific |
| **Immersive (Atmos)** | -24 LKFS | -2 dBTP | Dolby Atmos 7.1.4 |
| **IMAG (In-Venue)** | N/A (venue SPL) | N/A | Stereo or 5.1 PA |

### Live Tolerance

| Standard | Tolerance |
|----------|-----------|
| **EBU R 128** | ±1.0 LU (live programmes) |
| **ATSC A/85** | Dialogue anchor -24 LKFS ±2 LU |

---

## Graphics & Data Integration

### Graphics Systems

| System | Use Case |
|--------|----------|
| **Vizrt (Viz Engine)** | Premium broadcast — AR, data-driven, real-time 3D |
| **Ross Video XPression** | Mid-tier broadcast graphics |
| **Chyron PRIME** | Sports graphics and scoring |
| **Singular.live** | Cloud-based overlays, remote production |
| **CasparCG** | Open-source broadcast graphics |
| **Blackmagic ATEM** | Built-in graphics for smaller productions |

### Standard Graphics Elements

| Element | Trigger |
|---------|---------|
| **Lower Third** | Name/title identification |
| **Score Bug** | Persistent game score overlay |
| **Clock/Timer** | Match time, countdown |
| **Full-Screen** | Standings, stats, replays |
| **Bumper** | Transition to/from commercial |
| **Bug/Watermark** | Network/event logo (persistent) |
| **Ticker** | Scrolling information bar |

---

## Replay & Slow-Motion Systems

| System | Capabilities |
|--------|-------------|
| **EVS XT-VIA / XT4K** | Industry standard — 4K, super slo-mo, multi-channel |
| **EVS LSM-VIA** | Remote replay control panels |
| **Grass Valley K2 Dyno** | Replay and highlight system |
| **Blackmagic HyperDeck** | Record/playback (budget tier) |
| **Sony PWS-4500** | Production server with slo-mo |

### Super Slow-Motion Cameras

| Camera | Frame Rate | Use Case |
|--------|-----------|----------|
| **Sony HDC-5500** | Up to 8x slo-mo (480fps at 1080p) | Premium sports |
| **Grass Valley LDX 150** | Up to 6x slo-mo | Sports broadcast |
| **Vision Research Phantom** | 1,000+ fps | Ultra slo-mo replays |
| **Blackmagic URSA 12K** | 240fps at 4K | High-res slo-mo |

---

## IP-Based Production (Modern Workflow)

### SMPTE ST 2110 Live Deployment

```
CAMERAS → CCU → ST 2110-20 (Video) ─┐
                                      ├──→ IP FABRIC (Spine-Leaf)
AUDIO → ST 2110-30 (Audio) ──────────┤    (10GbE / 25GbE / 100GbE)
                                      │         ↓
ANCILLARY → ST 2110-40 (Data) ───────┘    PRODUCTION SWITCHER
                                              ↓
PTP GRANDMASTER (IEEE 1588) ──────→ All devices synchronized
                                              ↓
                                    PROGRAM OUTPUT → Encoders
```

### IP vs. SDI Comparison

| Feature | SDI (Legacy) | IP (ST 2110) |
|---------|-------------|-------------|
| **Cabling** | Dedicated coax per signal | Shared network infrastructure |
| **Routing** | Hardware router (Evertz, Grass Valley) | Software-defined (NMOS) |
| **Scalability** | Fixed port count | Virtually unlimited |
| **Bandwidth** | Fixed per cable (1.5G/3G/12G) | Shared, flexible allocation |
| **Remote Production** | Limited (fiber backhaul) | Native (JPEG XS, SRT) |
| **Cost** | High (dedicated infrastructure) | Lower long-term (shared IT) |
| **Synchronization** | Black burst / tri-level sync | PTP (IEEE 1588) |

---

## Remote Production (REMI / At-Home)

### Architecture

```
VENUE                              PRODUCTION CENTER
──────                             ─────────────────
Cameras → CCUs                     Production Switcher
    ↓                                    ↓
Local Encoding                     Graphics, Replay
(JPEG XS / SRT)                    Audio Mixing
    ↓                                    ↓
──── WAN / Dedicated Fiber ────→  Program Output
                                         ↓
                                   Distribution
```

### Remote Production Benefits

| Benefit | Details |
|---------|---------|
| **Cost Reduction** | 30-60% savings (no truck, reduced travel) |
| **Crew Efficiency** | One crew can cover multiple venues in a day |
| **Scalability** | Add events without proportional crew increase |
| **Talent Access** | Best operators always available regardless of venue |
| **Sustainability** | Reduced carbon footprint (less travel, fewer trucks) |

### Transport Protocols for Remote Production

| Protocol | Latency | Quality | Use Case |
|----------|---------|---------|----------|
| **JPEG XS (ST 2110-22)** | <1ms | Visually lossless | Premium remote production |
| **SRT** | ~120ms+ | Good (configurable) | Contribution over internet |
| **RIST** | Similar to SRT | Good | Alternative to SRT |
| **NDI** | <1 frame | Good | LAN-based production |
| **Zixi** | Configurable | Broadcast-grade | Cloud distribution |

---

## Communications (Comms)

### Intercom Systems

| System | Use Case |
|--------|----------|
| **Riedel Artist** | Large-scale matrix intercom |
| **Clear-Com Eclipse** | Large-scale matrix intercom |
| **Riedel Bolero** | Wireless beltpacks (DECT) |
| **Clear-Com FreeSpeak** | Wireless beltpacks |
| **Unity Intercom** | IP-based cloud intercom |

### Standard Comms Channels

| Channel | Who |
|---------|-----|
| **Program** | Director → all camera operators, TD |
| **Production** | Producer → director, graphics, audio |
| **Stage** | Stage manager → talent, floor crew |
| **Engineering** | Chief engineer → technical crew |
| **ISO/Private** | Director → individual camera operators |

---

## Pre-Production Checklist

### Technical Survey

| Item | Check |
|------|-------|
| **Power** | Available amperage, distribution, backup generator |
| **Connectivity** | Internet uplink, fiber availability, cellular coverage |
| **Cable Runs** | Camera positions to PCR distances, cable management |
| **Rigging** | Truss/rigging points for jibs, suspended cameras |
| **Comms** | RF scan for wireless, clear frequencies |
| **Lighting** | Existing vs. supplemental, color temperature |
| **Audio** | FOH split availability, broadcast audio position |
| **Sight Lines** | Camera positions clear of obstructions |
| **Weather** | Outdoor contingency plans |
| **Safety** | Cable covers, barriers, emergency access |

### Show Rundown

| Column | Purpose |
|--------|---------|
| **Item** | Segment name |
| **Duration** | Segment length |
| **In/Out Time** | Planned timecode |
| **Video Source** | Camera, VT, graphic |
| **Audio Source** | Mic, playback, mix |
| **Graphics** | Triggered elements |
| **Notes** | Special instructions |

---

## Key Notes

1. **Director calls the show** — every camera cut is a deliberate editorial decision
2. **Safety shot is mandatory** — always have a wide "bail-out" camera
3. **Camera match is critical** — all cameras must be color-matched by the shader/vision engineer
4. **Audio split** — broadcast audio MUST be isolated from FOH (never share the same console)
5. **Redundancy is non-negotiable** — duplicate critical paths (power, signal, comms, uplink)
6. **SMPTE ST 2110** is replacing SDI for large-scale live production
7. **REMI/remote production** reduces costs 30-60% and is now standard for many events
8. **HLG is preferred** for live HDR — backward-compatible with SDR displays
9. **PTP synchronization** replaces black burst/tri-level sync in IP environments
10. **Pre-production tech survey** prevents 90% of show-day problems
