# TVU Transmission Systems
## Quick Reference
| Need | Solution |
|------|----------|
| Cellular bonding | TVU One, TVU Anywhere |
| Rack-mount broadcast | TVU RPS (Rack Production System) |
| Cloud production | TVU Grid, TVU Producer |
| IP delivery | TVU Receiver |
| Latency requirement | Sub-1 second glass-to-glass |
## Use this knowledge when:
- Planning live broadcast transmission with cellular backup
- Multi-camera remote production requiring low latency
- Sports events without fiber/satellite infrastructure
- News gathering with mobile units
- Outdoor events requiring redundant transmission paths
## DON'T use this knowledge when:
- Studio-based production with hardwired infrastructure → use fiber/SDI
- Social media streaming only → use LiveU Solo or consumer solutions
- Budget under $10K → TVU is enterprise-grade, use alternatives
- Recorded content → no live transmission needed
---
## TVU One (Portable Transmitter)
### Overview
Industry-standard cellular bonding transmitter for professional broadcast. Combines multiple 4G/5G connections into single reliable stream.
### Specifications
- **Video Input:** 3G-SDI, HDMI
- **Resolution:** Up to 1080p60, 4K capable (TVU One 4K)
- **Bonding:** Up to 8 cellular modems + Ethernet/WiFi
- **Latency:** 0.5-1.5 seconds glass-to-glass
- **Battery:** 4-6 hours hot-swappable batteries
- **Weight:** 2.8 kg (standard), 1.8 kg (compact)
### Australian Providers
- **Gearhouse Broadcast** (Sydney, Melbourne) - Rental: ~AUD $800/day
- **Global Television** (National) - Purchase: ~AUD $25,000-35,000
- **NEP Australia** - Rental with crew: ~AUD $1,200/day
### Network Requirements
- Telstra 5G preferred (best sports venue coverage)
- Optus as backup cellular provider
- Minimum 2 modems per unit (4-6 recommended for reliability)
- SIM cards: Business plans with unlimited data
---
## TVU Anywhere (iOS/Android App)
### Overview
Mobile app turning smartphones into broadcast-quality transmission units. Perfect for multi-camera augmentation or news gathering.
### Specifications
- **Platform:** iOS 14+, Android 10+
- **Video Quality:** Up to 1080p30 (device dependent)
- **Latency:** 1-2 seconds
- **Bonding:** Device cellular + WiFi
- **Cost:** Subscription-based, ~USD $50-150/month per device
### Use Cases for Fox Australia
- Sideline cameras (rugby, AFL, cricket)
- Crowd reaction shots
- Behind-the-scenes content
- Reporter/presenter standup locations
- Backup camera feeds
---
## TVU RPS (Rack Production System)
### Overview
Rack-mounted production server for multi-camera remote production. Receives multiple TVU feeds, ISO records, and outputs program feed.
### Specifications
- **Inputs:** Up to 16 TVU feeds simultaneously
- **Output:** 3G-SDI, HDMI, IP streaming
- **Recording:** ISO recording all inputs + program
- **Switching:** Built-in production switcher
- **Rack Space:** 4RU
- **Power:** Dual redundant PSU, 500W
### Australian Implementation
- Install at Fox production facility (Melbourne/Sydney)
- Receives remote TVU One feeds from venues
- Enables centralized production (reduce crew travel)
- ISO recordings for highlights/replays
### Cost
- Purchase: ~AUD $60,000-80,000
- Rental: ~AUD $2,500-3,500/week
---
## TVU Grid (Cloud Production)
### Overview
Cloud-based video routing and production platform. Distribute feeds globally, collaborate remotely, cloud switching.
### Key Features
- **Cloud Routing:** Send TVU feeds anywhere globally
- **Multi-Destination:** Simultaneous delivery to multiple receivers
- **Cloud Recording:** Automatic ISO + program recording
- **Collaboration:** Multiple producers accessing same feeds
- **Integration:** Works with TVU One, Anywhere, third-party IP sources
### Pricing Model
- Subscription: ~USD $500-2,000/month (based on usage)
- Data transfer: Additional charges for high-volume streaming
- Storage: Cloud recording included (30 days retention)
---
## TVU Receiver
### Overview
Hardware or software decoder receiving TVU transmissions. Outputs broadcast-ready SDI/HDMI for production switchers.
### Options
- **TVU Receiver (Hardware):** Dedicated appliance, most reliable
  - Cost: ~AUD $8,000-12,000
- **TVU Receiver Software:** PC/Mac application
  - Cost: Included with Grid subscription
- **TVU MediaMind:** Advanced receiver with multiviewer
  - Cost: ~AUD $15,000-20,000
### Network Requirements
- Minimum 10 Mbps per HD feed (dedicated internet)
- 50 Mbps recommended for reliable 1080p reception
- Fiber or business-grade cable internet
- Static IP preferred for consistent connectivity
---
## Transmission Redundancy Best Practices
### Primary Path: TVU Cellular Bonding
- 4-6 modems per TVU One unit
- Mix of Telstra 5G + Optus 4G SIMs
- Automatic failover between modems
### Secondary Path: Venue WiFi/Ethernet
- Hard-wired Ethernet when available (stadiums often provide)
- Bonded with cellular for added reliability
- Not primary reliance (venue networks can be congested)
### Tertiary Path: Second TVU Unit
- Critical events: Deploy 2× TVU One units per camera position
- Completely independent transmission paths
- Insurance against single-unit failure
---
## Integration with Broadcast Workflow
### Typical Fox Sports Setup
```
[Camera] → [TVU One] → [Cellular/Internet] → [TVU Receiver] → [Production Switcher]
                                           → [Cloud Recording (TVU Grid)]
```
### Multi-Camera Remote Production
```
Camera A → TVU One A ┐
Camera B → TVU One B ├→ [TVU RPS at HQ] → [Switcher] → [Broadcast]
Camera C → TVU One C ┘
```
---
## Cost Comparison: TVU vs Alternatives
| Solution | Equipment Cost (AUD) | Monthly/Event | Best For |
|----------|---------------------|---------------|----------|
| TVU One | $25K-35K purchase | $800/day rental | Professional sports broadcast |
| LiveU | $20K-30K purchase | $600/day rental | News gathering, medium events |
| Dejero | $30K-40K purchase | $900/day rental | Critical reliability events |
| Starlink | $600 dish | $139/month | Remote locations only |
**Fox Australia recommendation:** TVU for tier-1 sports (AFL, NRL, cricket), LiveU for tier-2/news.
---
## Troubleshooting Common Issues
### Poor Video Quality Despite Strong Signal
- **Cause:** Network congestion at venue (crowd using same towers)
- **Solution:** Deploy at quieter times, use multiple carriers, increase modems
### High Latency (3+ seconds)
- **Cause:** Distant receiver, network routing issues
- **Solution:** Use TVU Grid cloud routing, optimize receiver location
### Intermittent Dropouts
- **Cause:** Modem overheating, SIM data cap reached
- **Solution:** Ensure ventilation, use unlimited business SIMs
### Audio/Video Sync Issues
- **Cause:** Cellular jitter, inconsistent latency
- **Solution:** Enable TVU's IS+ (Inverse StatMux) algorithm, increase buffer
---
## Australian Regulatory Considerations
### Spectrum Licensing
- Cellular bands: Licensed to Telstra/Optus/Vodafone (no additional license needed)
- Operating TVU on licensed spectrum: Covered by carrier SIM agreements
- No ACMA broadcast license required for transmission (covered by Fox's broadcast license)
### Data Compliance
- Video transmission is broadcast content, not public data
- Falls under ACMA broadcasting regulations
- Encrypted transmission recommended (TVU supports AES encryption)
---
## Contact Information
### TVU Networks (Australia/NZ)
- **Regional Office:** Singapore (covers Australia)
- **Support:** 24/7 global support
- **Phone:** +65 6908 4368
- **Email:** support@tvunetworks.com
### Australian Integrators
- **Gearhouse Broadcast:** 1300 650 989
- **Global Television:** (03) 9208 9000
- **NEP Australia:** (02) 9906 4266
---
## Related Knowledge Files
- `liveu-bonded-cellular.md` - Alternative transmission system
- `transmission-redundancy-planning.md` - Backup strategies
- `encoder-providers.md` - Other IP encoding options
- `multi-camera-sports-broadcast.md` - Production workflows using TVU
