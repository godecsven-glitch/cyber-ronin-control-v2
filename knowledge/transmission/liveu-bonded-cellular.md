# LiveU Bonded Cellular Transmission
## Quick Reference
| Need | Solution |
|------|----------|
| News gathering | LiveU Solo, LU200 |
| Sports broadcast | LU600, LU800 |
| Multi-camera production | LU2000 server |
| Smartphone transmission | LiveU Solo app |
| Low budget live streaming | LiveU Solo PRO |
## Use this knowledge when:
- News gathering and breaking news coverage
- Sports events requiring mobile transmission
- Live events without fiber infrastructure
- Multi-camera remote production (budget alternative to TVU)
- Social media live streaming with broadcast quality
## DON'T use this knowledge when:
- Studio production with wired infrastructure → use SDI/fiber
- Ultra-low latency critical (sub-500ms) → LiveU has ~1-2 sec latency
- 4K HDR broadcast primary requirement → LiveU 4K support limited vs TVU
- Consumer streaming only → use RTMP encoders or platform apps
---
## LiveU Solo (Entry-Level)
### Overview
Compact HDMI encoder for solo journalists, small productions, and social streaming. Most affordable LiveU option.
### Specifications
- **Video Input:** HDMI only
- **Resolution:** Up to 1080p30
- **Bonding:** Internal 4G modem + WiFi + Ethernet
- **Latency:** 2-4 seconds glass-to-glass
- **Battery:** 2-3 hours (USB-C rechargeable)
- **Weight:** 200g
- **Cost:** ~AUD $1,500-2,500
### Use Cases
- Sports sideline interviews
- News reporter standups
- Social media live broadcasts
- Low-stakes live events
- Backup transmission for primary feeds
### Australian Availability
- **Hitachi Kokusai (Australia)** - AUD $1,800
- **Broadcast Rental** (Melbourne) - AUD $150/day rental
- **JB Hi-Fi Commercial** - Occasional stock
---
## LiveU Solo PRO
### Overview
Professional version of Solo with SDI input and better encoding. Bridge between Solo and LU series.
### Specifications
- **Video Input:** 3G-SDI + HDMI
- **Resolution:** 1080p60
- **Bonding:** Dual internal modems + WiFi + Ethernet + external USB modems (up to 4 total)
- **Latency:** 1.5-3 seconds
- **Battery:** 4 hours hot-swappable
- **Cost:** ~AUD $4,500-6,000
### Upgrade from Solo
- SDI input (broadcast cameras)
- Better video quality (higher bitrate encoding)
- More bonding options (4 total modems)
- Longer battery life
---
## LU200 (Compact Professional)
### Overview
Compact professional unit for news and sports. Workhorse for mobile journalism.
### Specifications
- **Video Input:** 3G-SDI, HDMI
- **Resolution:** 1080p60
- **Bonding:** 4× internal modems + WiFi + Ethernet + 2× external USB (6 total)
- **Latency:** 1-2 seconds
- **Battery:** 5-6 hours (hot-swappable dual batteries)
- **Weight:** 1.2 kg
- **Cost:** ~AUD $15,000-20,000 purchase, ~AUD $400/day rental
### Australian Providers
- **Hitachi Kokusai** - Purchase AUD $18,000
- **NEP Australia** - Rental AUD $450/day
- **Global Television** - Rental with support
---
## LU600 (Professional Broadcast)
### Overview
Full-featured professional broadcast unit. Most popular LiveU for sports and news.
### Specifications
- **Video Input:** Dual 3G-SDI (ISO record both), HDMI
- **Resolution:** 1080p60, 4K30 (LU600 HEVC)
- **Bonding:** 8× internal modems + WiFi + Ethernet + 6× external USB (14 total bonding)
- **Latency:** 0.7-1.5 seconds
- **Battery:** 8+ hours (quad hot-swappable batteries)
- **Recording:** Internal SSD ISO recording
- **Weight:** 2.5 kg
- **Cost:** ~AUD $30,000-40,000 purchase, ~AUD $700/day rental
### Key Advantages
- **Dual ISO Recording:** Record both SDI inputs independently (camera + program feed)
- **14 Modem Bonding:** Maximum reliability
- **Longest Battery Life:** All-day operation without AC power
- **Return Video:** Confidence monitoring, IFB audio return from studio
---
## LU800 (Flagship)
### Overview
Top-tier LiveU unit with advanced features. Overkill for most sports, ideal for mission-critical broadcast.
### Specifications
- **Video Input:** Quad 3G-SDI inputs
- **Resolution:** 1080p60, 4K60 (HEVC)
- **Bonding:** 16+ modems maximum
- **Advanced Features:** Multi-camera switching, graphics overlay, built-in multiviewer
- **Cost:** ~AUD $50,000-65,000
### When to Use LU800 vs LU600
- **LU800:** Multi-camera switching at source, 4K 60fps requirement, absolute maximum reliability
- **LU600:** Single camera per unit, 1080p60 sufficient, standard sports broadcast
**For Fox Australia:** LU600 recommended (LU800 overkill for most use cases).
---
## LU2000 (Multi-Camera Production Server)
### Overview
Rack-mounted server receiving multiple LiveU units. Central production hub for remote workflows.
### Specifications
- **Capacity:** Up to 20 simultaneous LiveU feeds
- **Output:** SDI, HDMI, IP streaming
- **Recording:** ISO record all inputs + program
- **Rack Mount:** 4RU
- **Cost:** ~AUD $50,000-70,000
### Remote Production Workflow
```
Camera 1 + LU600 ┐
Camera 2 + LU600 ├→ [LU2000 Server at HQ] → [Switcher] → [Broadcast]
Camera 3 + LU600 ┘
```
### Alternative to LU2000
- **LiveU Cloud:** SaaS alternative, no hardware purchase required
- **Cost:** ~USD $500-1,500/month subscription
- **Advantage:** No upfront capex, scale up/down per event
---
## LiveU Cloud Production
### Overview
Cloud-based video routing, similar to TVU Grid. Receive LiveU feeds anywhere, route globally, cloud collaboration.
### Features
- **Global Distribution:** Send feeds to multiple locations
- **Cloud Recording:** 30-day retention
- **Multi-Destination:** Broadcast + social media simultaneously
- **Collaboration Tools:** Remote director review feeds
### Pricing
- **Subscription:** ~USD $600-1,200/month (usage-based)
- **Data Transfer:** Additional fees for high bandwidth
- **Receiver Software:** Included (PC/Mac application)
---
## LiveU Reliable Transport (LRT) Protocol
### Technical Overview
Proprietary protocol optimizing video over unreliable networks. Key to LiveU's performance.
### How It Works
- **Adaptive Bitrate:** Automatically adjusts quality based on available bandwidth
- **Forward Error Correction:** Recovers lost packets without retransmission
- **Multi-Path Bonding:** Combines cellular, WiFi, Ethernet intelligently
- **Jitter Buffer:** Smooths inconsistent latency
### Practical Impact
- Maintains video quality even when individual modems drop
- Seamless failover between connection types
- Better performance than standard RTMP over cellular
---
## Network Requirements & SIM Strategy
### Cellular Providers (Australia)
- **Primary:** Telstra 5G (best sports venue coverage, premium cost)
- **Secondary:** Optus 4G/5G (good urban coverage, lower cost)
- **Tertiary:** Vodafone 4G (budget option, spotty rural coverage)
### SIM Card Plans
- **Business Unlimited Data:** Essential (avoid consumer plans with throttling)
- **Cost:** ~AUD $80-150/month per SIM
- **Multi-Unit Setup:** 4-6 SIMs per LU600 = AUD $320-900/month SIM costs
### Modem Configuration Best Practice
```
LU600 with 8 modems:
- Slot 1-3: Telstra 5G SIMs
- Slot 4-6: Optus 4G/5G SIMs
- Slot 7-8: External USB modems (backup carriers or WiFi dongles)
```
---
## LiveU vs TVU: Decision Matrix
| Factor | LiveU | TVU |
|--------|-------|-----|
| **Purchase Cost** | Lower (LU600 ~$35K) | Higher (TVU One ~$30K but needs accessories) |
| **Rental Cost** | Lower ($400-700/day) | Higher ($800-1,200/day) |
| **Latency** | 1-2 seconds | 0.5-1.5 seconds (slightly better) |
| **Ease of Use** | Simpler interface | More complex setup |
| **Market Share (News)** | Dominant | Growing |
| **Market Share (Sports)** | Strong | Strong |
| **4K Support** | Limited (LU800 only) | Better (TVU One 4K) |
| **Battery Life** | Excellent (8+ hours LU600) | Good (4-6 hours TVU One) |
### Recommendation for Fox Australia
- **Tier-1 Sports (AFL Grand Final, NRL State of Origin):** TVU (proven at highest level)
- **Tier-2 Sports (Regular season, multi-venue):** LiveU (cost-effective, reliable)
- **News Gathering:** LiveU (industry standard for news)
- **Multi-Camera Remote Production:** Either (both have server options)
---
## Integration with Broadcast Infrastructure
### Typical Setup
```
[Camera] → [LU600] → [Cellular] → [LiveU Server/Cloud] → [SDI Output] → [Switcher] → [Broadcast]
```
### Return Feed (IFB/Monitoring)
- LiveU supports return video and audio (director comms, program monitoring)
- Requires bidirectional data connection
- Adds ~500ms latency overhead
### Multi-Destination Streaming
```
[LU600] → [LiveU Cloud] → [Broadcast Output]
                        → [YouTube/Facebook RTMP]
                        → [Archive Recording]
```
---
## Cost Analysis: Event Example
### Fox Australia Rugby Match (3 Cameras)
**Equipment (Rental):**
- 3× LU600 units: 3 × AUD $700 = **AUD $2,100/day**
- LU2000 server (if not owned): **AUD $1,500/day**
- **Subtotal:** AUD $3,600/day
**Connectivity:**
- 18 SIM cards (3 units × 6 modems): 18 × $10/day = **AUD $180/day** (data only)
**Crew:**
- 3× Camera operators with LiveU training: Included in camera crew rates
- 1× Transmission engineer (troubleshooting): **AUD $800/day**
**Total Transmission Cost:** ~AUD $4,580/day
**Alternative (Fiber/Satellite):**
- Fiber installation at venue: AUD $5,000-15,000 (if not existing)
- Satellite truck: AUD $8,000-12,000/day
**LiveU = Cost savings for non-permanent venues**
---
## Troubleshooting Common Issues
### Video Freezing/Stuttering
- **Cause:** Insufficient cellular bandwidth, network congestion
- **Solution:** Add more modems, switch to different carriers, reduce resolution temporarily
### High Latency (4+ seconds)
- **Cause:** Receiver buffering too aggressively, network routing inefficiency
- **Solution:** Adjust receiver buffer settings, use LiveU Cloud for optimized routing
### Dropouts During Movement
- **Cause:** Cellular handoffs between towers, modem antenna positioning
- **Solution:** Use omnidirectional antennas, avoid moving during critical moments, increase bonding diversity
### Audio/Video Sync Drift
- **Cause:** Genlock not configured, cellular jitter
- **Solution:** Use camera genlock, enable LiveU's sync compensation
---
## Australian Regulatory & Licensing
### Spectrum Usage
- LiveU operates on licensed cellular spectrum (Telstra/Optus/Vodafone)
- No additional ACMA license required (covered by SIM carrier agreements)
- Operating in licensed broadcast spectrum: Requires Fox's broadcast license (already held)
### Encrypted Transmission
- LiveU supports AES-256 encryption
- Recommended for sensitive content (pre-release sports, exclusive news)
- Negligible performance overhead
---
## Training & Support
### LiveU Training (Australia)
- **Hitachi Kokusai:** Offers hands-on training (Melbourne, Sydney)
- **Cost:** ~AUD $500-800/day per person
- **Duration:** 1-day basic, 2-day advanced
### 24/7 Support
- **LiveU Global Support:** Email/phone support included with units
- **Australian Hours:** Business hours only (no 24/7 local support)
- **Emergency:** International support available (English-speaking)
---
## Contact Information
### LiveU (Australia/NZ via Hitachi)
- **Hitachi Kokusai Australia:** 1300 552 947
- **Email:** sales.au@hitachikokusai.com
- **Website:** liveu.tv
### Rental Providers (Australia)
- **NEP Australia:** (02) 9906 4266
- **Global Television:** (03) 9208 9000
- **Broadcast Rental (Melbourne):** (03) 9555 4000
---
## Related Knowledge Files
- `tvu-transmission-systems.md` - Alternative/competitor system
- `transmission-redundancy-planning.md` - Backup strategies
- `multi-camera-sports-broadcast.md` - Production workflows
- `wireless-frequency-licensing.md` - RF spectrum regulations
