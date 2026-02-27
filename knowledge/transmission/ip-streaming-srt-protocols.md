# IP Streaming & SRT Protocols for Broadcast
## Quick Reference
| Protocol | Latency | Use Case | Reliability | Bandwidth |
|----------|---------|----------|-------------|-----------|
| SRT (Secure Reliable Transport) | 0.5-4 seconds | Remote production, contribution | Very high (packet recovery) | Adaptive |
| RTMP (Real-Time Messaging Protocol) | 3-10 seconds | Social streaming (YouTube, Facebook) | Moderate | 3-10 Mbps |
| WebRTC | <0.5 seconds | Video conferencing, low-latency | Moderate | Adaptive |
| RIST (Reliable Internet Stream Transport) | 0.5-5 seconds | Professional broadcast | Very high | Adaptive |

## Use this knowledge when:
- Planning remote production workflows (REMI - Remote Integration)
- Selecting transmission protocol for live broadcasts
- Troubleshooting IP streaming quality issues
- Designing redundant transmission paths

---

## SRT (Secure Reliable Transport)

**Developed by:** Haivision (open-source protocol, widely adopted)

**Key Features:**
- Packet loss recovery (retransmission)
- Encryption (AES-128/256)
- Low latency (0.5-4 seconds configurable)
- Works over unreliable networks (public internet, cellular)

**Use Cases:**
- Remote camera feeds (stadium to broadcast center)
- Contribution feeds (field to studio)
- Disaster recovery (backup transmission path)

**Equipment:**
- **Encoders:** Haivision Makito X, TVU One, LiveU Solo
- **Decoders:** Haivision Play Pro, Makito X (dual mode)
- **Software:** OBS Studio (free, supports SRT), vMix, Wirecast

**Configuration:**
- Mode: Caller (encoder) → Listener (decoder)
- Latency: 500-2000ms typical (balance quality vs delay)
- Bandwidth: 5-20 Mbps (HD), 20-50 Mbps (4K UHD)

**Cost (Australia):**
- Haivision Makito X encoder: AUD $8,000-15,000
- TVU One (with cellular bonding): AUD $12,000-20,000
- Software encoders (OBS/vMix): AUD $0-1,200 (vMix 4K)

---

## RTMP (Legacy but Still Used)

**Common For:**
- Social media streaming (YouTube Live, Facebook Live)
- CDN ingest (Akamai, Cloudflare)

**Limitations:**
- Higher latency (3-10 seconds)
- No built-in error correction (packet loss = quality drop)
- Unencrypted (unless RTMPS variant)

**When to Use:**
- Social media simulcast (multi-platform streaming)
- CDN delivery (not mission-critical)

**When NOT to Use:**
- Professional broadcast transmission (SRT/RIST better)
- Low-latency requirements (<2 seconds)

---

## Bonded Cellular (TVU/LiveU)

**Technology:**
- Combines multiple cellular connections (4G/5G)
- Aggregates bandwidth (4× 20 Mbps = 80 Mbps total)
- Redundancy (if one carrier fails, others continue)

**Use Cases:**
- News gathering (breaking news, remote locations)
- Sports (golf, marathons, large venues)
- Anywhere wired connection unavailable

**Vendors:**
- **TVU Networks:** TVU One, TVU Anywhere
- **LiveU:** LU800, Solo backpack units
- **Dejero:** EnGo mobile transmitter

**Cost:**
- Hardware: AUD $12,000-25,000
- Monthly service: AUD $500-2,000 (data plans for 4-8 SIMs)

**Latency:**
- 2-5 seconds typical (acceptable for news, not sports replay)

---

## Bandwidth Requirements

**HD (1920×1080, 25/30fps):**
- Low quality: 5 Mbps (H.264, high compression)
- Broadcast quality: 10-15 Mbps (H.264)
- High quality: 15-25 Mbps (H.265/HEVC)

**4K UHD (3840×2160):**
- Broadcast quality: 25-40 Mbps (H.265)
- Premium: 50-80 Mbps (low compression)

**Audio:**
- Stereo: 256 kbps (AAC)
- 5.1 Surround: 640 kbps

---

## Redundancy Strategies

**Dual Path Transmission:**
- Primary: SRT over fiber/dedicated link
- Backup: SRT over public internet or cellular bonding
- Automatic failover (if primary drops, switch to backup)

**Diversity:**
- Different ISPs (avoid single point of failure)
- Different physical routes (fiber + wireless)

**Cost:**
- Dual transmission: +80-100% of single path cost
- Worth it for mission-critical broadcasts (Grand Finals, live news)

---

## Related Knowledge Files
- `multi-camera-sports-broadcast.md` - Live production integration
- `wireless-frequency-licensing.md` - RF vs IP transmission
- `live-workflows/remote-production-remi.md` - REMI workflows
