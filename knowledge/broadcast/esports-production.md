# E-Sports Production Standards

> **Source:** SVG (sportsvideo.org), IEEE, Deloitte, industry reporting
> **Confidence:** HIGH — Major tournament production documentation + industry standards
> **Last Updated:** 2026-02-08

---

## Overview

E-sports production has evolved from simple screen captures to broadcast-scale operations rivaling traditional sports. Major tournaments like the Esports World Cup, League of Legends Worlds, and The International deploy hundreds of cameras, IP-based infrastructure, and massive crew teams. IEEE is developing formal broadcast standards (P2947) specifically for e-sports events.

---

## Production Scale — Major Tournaments

### Esports World Cup 2025 (Benchmark Production)

| Parameter | Specification |
|-----------|--------------|
| **Broadcast Cameras** | 80 (GV LDX150, LDX86N, Sony Venice, PTZs) |
| **POV Cameras** | 160 OBSBOT Tail 2 (player/coach close-ups) |
| **PTZ Cameras** | 50 Panasonic UE150 (analyst/caster studios) |
| **Total Video Signals** | ~1,500 managed across production |
| **Replay Servers** | 32 EVS XT3 and VIA servers |
| **Time-Delay Units** | 15 EVS XT3/XT4K |
| **Vision Mixers** | Grass Valley K-Frame XP + EVS DYVI |
| **Encoders** | 85 encoders in 14 flight packs |
| **Unique Encodes** | 220+ at peak |
| **Live Data** | 25+ TB delivered across feeds |
| **Crew** | 300-400 daily / ~1,200 total professionals |
| **Distribution** | 100+ platforms globally |

### Network Architecture

| Parameter | Specification |
|-----------|--------------|
| **IP Standard** | SMPTE ST 2110 (hybrid with baseband) |
| **Network Fabric** | Cisco spine architecture |
| **Network Switches** | 53 distributed throughout venue |
| **Feed Variations** | 4 (supporting regional commercial obligations) |
| **Languages** | 3 primary (English, Arabic, Chinese) |
| **Studios** | 15 analyst studios, 18 caster studios |

### Communications Infrastructure

| Parameter | Specification |
|-----------|--------------|
| **Comms Frames** | 5x Riedel Artist-1024 (~990 ports) |
| **RF Antennas** | 90 Riedel Bolero |
| **Beltpacks** | 315 active Bolero |
| **SmartPanels** | 270 (mix of 2300/1200 series) |
| **Expansion Keypanels** | 20 |

---

## IEEE E-Sports Standards (In Development)

### P2947 — Guide for Broadcasting E-Sports Events

| Parameter | Details |
|-----------|---------|
| **Standard** | IEEE P2947 |
| **Purpose** | Improve broadcast efficiency, lower costs, enhance immersive viewing |
| **Scope** | Event production workflows, audience experience, technical requirements |
| **Status** | In development |

### Related IEEE Gaming Standards

| Standard | Purpose |
|----------|---------|
| **P2945** | Recommendations for online game QoS assessment |
| **P2946** | QoE framework for gaming applications |
| **P2947** | Broadcasting e-sports events guide |
| **P2948** | E-sports and online gaming accreditation/certification |

---

## Video Specifications

### Broadcast Output Standards

| Parameter | Specification |
|-----------|--------------|
| **Resolution** | 1080p60 (standard), 4K UHD (premium events) |
| **Frame Rate** | 60fps minimum (gameplay), 30fps (analysis/studio) |
| **Codec (Stream)** | H.264 / H.265 (HEVC) |
| **Codec (Production)** | Uncompressed / ProRes (internal) |
| **HDR** | HDR10 / HLG (emerging for premium events) |
| **Color Space** | Rec. 709 (standard), Rec. 2020 (HDR events) |

### In-Game Capture

| Parameter | Specification |
|-----------|--------------|
| **Source** | Game observer client (direct game engine output) |
| **Resolution** | Native game resolution (typically 1080p or 4K) |
| **Frame Rate** | Game-native (typically 60fps, some 120fps) |
| **Latency** | <100ms observer delay (competitive requirement) |
| **Overlay** | Real-time stats, player cams, team info |

### Multi-Feed Architecture

| Feed Type | Purpose |
|-----------|---------|
| **Main Broadcast** | Primary observer + caster commentary |
| **Player POV** | Individual player perspective streams |
| **Map/Overview** | Top-down strategic view |
| **Arena Feed** | Stage, audience, player reactions |
| **Analysis Desk** | Studio segments between matches |
| **Co-Stream** | Creator overlay with personality commentary |

---

## Audio Standards

| Parameter | Specification |
|-----------|--------------|
| **Caster Audio** | Stereo or 5.1, broadcast-quality microphones |
| **Game Audio** | Mixed from game engine, balanced with commentary |
| **Arena Audio** | Crowd ambiance mics for atmosphere |
| **Loudness Target** | -24 LKFS (ATSC A/85) for US broadcast |
| **Loudness Target** | -23 LUFS (EBU R 128) for European broadcast |
| **Streaming Target** | -14 to -16 LUFS (platform-dependent) |
| **True Peak** | -1 dBTP to -2 dBTP (per delivery platform) |

### Audio Challenges Unique to E-Sports

| Challenge | Solution |
|-----------|---------|
| **Player comms bleed** | Noise-canceling headsets + soundproof booths |
| **Crowd noise in-game** | Isolated audio feeds, booth monitoring |
| **Dynamic range** | Heavy compression for streaming; lighter for broadcast |
| **Multiple language casters** | Separate audio buses per language |

---

## Streaming Distribution

### Platform Specifications

| Platform | Resolution | Bitrate | Latency |
|----------|-----------|---------|---------|
| **Twitch** | Up to 1080p60 | 6-8 Mbps (transcoded) | 2-5 seconds (low-latency) |
| **YouTube Gaming** | Up to 4K60 | Up to 51 Mbps | 3-5 seconds |
| **Kick** | Up to 1080p60 | Up to 8 Mbps | ~2 seconds |
| **AfreecaTV** | Up to 1080p60 | Varies | Regional (Korea) |
| **Bilibili** | Up to 4K | Varies | Regional (China) |

### Encoding Pipeline

```
Game Observer → Capture Card → Production Switcher
                                      ↓
Caster Audio → Audio Mixer ─────→ Master Feed
                                      ↓
Graphics (real-time stats) ─────→ Encoder Farm (85+ encoders)
                                      ↓
                              ┌───────┴───────┐
                         Broadcast          Streaming
                         (SDI/IP)          (RTMP/SRT)
                              ↓                ↓
                         TV Networks      Twitch/YouTube/
                                         100+ platforms
```

---

## Graphics & Real-Time Data

### Overlay Systems

| Element | Technology |
|---------|-----------|
| **Player Stats** | Real-time API from game servers |
| **Team Info** | Pre-built templates + live data |
| **Match Score** | Automated scoring integration |
| **Kill Feed** | Direct game engine data |
| **Map Overview** | Custom observer tools per game |
| **Augmented Reality** | AR graphics on stage (premium events) |
| **LED Stage** | Massive LED walls with game-reactive content |

### Graphics Engines

| System | Use Case |
|--------|----------|
| **Vizrt** | Broadcast-grade AR and overlays |
| **Ross Video XPression** | Real-time graphics |
| **Singular.live** | Cloud-based overlays |
| **Custom Solutions** | Game-specific observer tools |

---

## Production Crew Roles (E-Sports Specific)

| Role | Function |
|------|----------|
| **Observer/Spectator** | Controls in-game camera (highly specialized) |
| **Game Director** | Calls shots between gameplay/replays/analysis |
| **Technical Director** | Vision mixing across all feeds |
| **Stats Producer** | Manages real-time data overlays |
| **Replay Operator** | EVS operator for instant replays |
| **Caster/Commentator** | Play-by-play and color commentary |
| **Analyst** | Expert game analysis between matches |
| **Stage Manager** | Coordinates player movement and timing |
| **Network Engineer** | Manages game server and broadcast network |

---

## Venue Technical Requirements

### Network

| Parameter | Specification |
|-----------|--------------|
| **Player Network** | Dedicated, isolated LAN (zero outside traffic) |
| **Broadcast Network** | Separate IP fabric (ST 2110 or baseband) |
| **Internet Uplink** | Redundant 10Gbps+ for streaming |
| **Latency Requirement** | <5ms player-to-server |
| **Backup** | Full redundant ISP + cellular failover |

### Stage

| Element | Specification |
|---------|--------------|
| **LED Main Screen** | 8K+ resolution, high refresh rate |
| **Player Monitors** | 240Hz+ gaming monitors (tournament standard) |
| **Player Booths** | Sound-isolated with individual HVAC |
| **Lighting** | Programmable LED, DMX-controlled |
| **Audio** | Line array PA + separate caster monitors |

---

## Comparison: E-Sports vs. Traditional Sports Production

| Feature | Traditional Sports | E-Sports |
|---------|-------------------|----------|
| **Primary Feed** | Camera operators | In-game observer software |
| **Replay Source** | Camera recordings | Game engine + cameras |
| **Stats Source** | Manual + sensors | Direct game server API |
| **Graphics** | Overlay on video | Integrated with game UI |
| **Venues** | Stadiums/arenas | Arenas + online (hybrid) |
| **Distribution** | TV primary, stream secondary | Stream primary, TV secondary |
| **Audience** | Primarily linear TV | Primarily digital/streaming |
| **Crew Size** | 100-500+ | 300-1,200 (major events) |

---

## Key Notes

1. **SMPTE ST 2110** is now used for major e-sports productions (hybrid with baseband)
2. **IEEE P2947** is developing formal broadcast standards specifically for e-sports
3. **Esports World Cup 2025** set the benchmark: 290+ cameras, 1,500 video signals, 100+ platforms
4. **In-game observer** is the most critical and specialized role in e-sports production
5. **60fps minimum** for gameplay broadcast — 30fps is unacceptable for competitive content
6. **Streaming-first distribution** — unlike traditional sports, digital platforms are primary
7. **Player network isolation** is mandatory — broadcast network must never touch competitive LAN
8. **Multi-language** support is standard — major events produce in 3+ languages simultaneously
