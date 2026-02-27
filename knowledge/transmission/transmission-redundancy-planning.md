# Transmission Redundancy Planning
## Quick Reference
| Scenario | Primary Path | Secondary Path | Tertiary Path |
|----------|--------------|----------------|---------------|
| Urban sports venue | Fiber | TVU/LiveU cellular | SNG backup |
| Remote location | SNG satellite | Cellular bonding | Second SNG unit |
| Multi-camera remote | TVU/LiveU cellular | Venue fiber/WiFi | Second cellular unit |
| Tier-1 critical event | Fiber + SNG simultaneous | N/A (both live) | Third path if budget allows |
| Budget-conscious event | Cellular bonding only | Venue internet (if available) | Accept risk |
## Use this knowledge when:
- Planning transmission for tier-1 events (cannot fail)
- Budgeting for live broadcast infrastructure
- Risk assessment for live sports/news
- Client asks "what if the connection drops?"
- Disaster recovery planning for broadcast
## DON'T use this knowledge when:
- Recorded content (no live transmission, no redundancy needed)
- Low-stakes events where failure is acceptable
- Budget doesn't allow backup systems
- Venue has proven ultra-reliable fiber (tier-1 stadium with SLA)
---
## The Cost of Failure
### Why Redundancy Matters
**AFL Grand Final Example:**
- **Ad Revenue:** AUD $500,000+ per hour
- **Reputation Damage:** Immeasurable
- **Contractual Penalties:** Potential broadcaster fines
- **Social Media Backlash:** Viral criticism
**If transmission fails for 5 minutes:**
- Lost revenue: ~AUD $40,000
- Backup system cost: AUD $10,000-20,000
- **ROI on redundancy: Obvious**
### Risk-Based Decision Making
**Calculate:**
```
Redundancy Cost ÷ (Probability of Failure × Cost of Failure) = ROI
Example:
$15,000 backup ÷ (5% failure risk × $500,000 loss) = $15K ÷ $25K = 0.6 ROI
```
**If ROI < 1.0 → Backup is cost-justified**
---
## Redundancy Levels
### Level 0: No Redundancy (Single Path)
**Setup:** One transmission system only
**Risk:** If it fails, broadcast ends
**Acceptable For:** Low-stakes events, recorded content, social media streaming
**Cost:** Lowest
**Example:**
- Local amateur sports streaming
- Social media live broadcast
- Non-critical content
---
### Level 1: Hot Backup (Primary + Standby)
**Setup:** Two independent transmission systems, switch if primary fails
**Risk:** Switchover causes 30-60 second interruption
**Acceptable For:** Most professional sports, news
**Cost:** Medium
**Example:**
```
Primary: Fiber uplink
Backup: TVU cellular (standing by, ready to activate)
Switchover: 30-60 seconds (acceptable for sports)
```
**Typical Setup:**
- Primary transmits continuously
- Backup monitors, ready to go live on command
- Director calls "switch to backup" if primary fails
- Technical director executes switch
---
### Level 2: Dual Redundant (Both Live Simultaneously)
**Setup:** Two systems transmit identical content, receiver auto-switches
**Risk:** Minimal (seamless failover, no viewer interruption)
**Acceptable For:** Tier-1 events, critical broadcasts
**Cost:** High
**Example:**
```
Path A: Fiber (primary receive)
Path B: SNG satellite (simultaneous transmission)
Receiver: Automatically switches if Path A degrades
Viewer: Never notices
```
**Seamless Failover:**
- Both paths carry identical video/audio
- Receiver constantly monitors quality (BER, signal strength)
- If primary degrades → instant switch to backup (0-1 frame delay)
- No director intervention required
---
### Level 3: Triple Redundant (Maximum Reliability)
**Setup:** Three independent transmission paths
**Risk:** Virtually zero (all three failing simultaneously = extremely rare)
**Acceptable For:** Once-in-a-lifetime events (Olympics opening ceremony, royal events)
**Cost:** Very High
**Example:**
```
Path A: Fiber (primary)
Path B: SNG Ku-band (secondary)
Path C: SNG C-band (tertiary, rain-resistant)
```
**When to Use:**
- Events that cannot be repeated (live ceremonies)
- Contractual requirements (Olympic Broadcasting Services mandates)
- Extreme weather expected (cyclones, storms)
---
## Transmission Path Combinations
### Fiber + Cellular Bonding (Most Common)
**Pros:**
- Fiber: Highest quality, lowest latency
- Cellular: Quick failover, mobile-friendly
- Cost-effective backup
**Cons:**
- Both can fail in disasters (power outage, infrastructure damage)
**Best For:** Urban venues with fiber infrastructure
**Setup:**
```
Primary: Venue fiber (10 Gbps, 20ms latency)
Backup: TVU/LiveU with 6 cellular modems
Trigger: Switch if fiber drops or latency >100ms
```
---
### Fiber + SNG Satellite
**Pros:**
- Fiber: Best quality
- SNG: Weather-resistant (C-band), proven reliability
- Completely independent paths (fiber underground, satellite space)
**Cons:**
- SNG expensive (AUD $10K-15K/day backup cost)
- SNG setup time (20-30 min if not pre-positioned)
**Best For:** Tier-1 sports (AFL/NRL Grand Finals)
**Setup:**
```
Primary: Fiber (broadcast center directly connected)
Backup: SNG truck on-site (C-band for rain resistance)
Mode: Dual redundant (both live) or hot backup (SNG standby)
```
---
### Cellular Bonding + SNG
**Pros:**
- No venue infrastructure needed (fully mobile)
- SNG handles remote locations
- Cellular for urban mobility
**Cons:**
- Both can fail in severe weather (rain fade for SNG, congestion for cellular)
- High cost (SNG expensive)
**Best For:** Remote locations without fiber
**Setup:**
```
Primary: TVU/LiveU cellular (8 modems)
Backup: Flyaway SNG (Ku-band)
Trigger: Switch if cellular <5 Mbps aggregate
```
---
### Dual Cellular Systems (Budget Redundancy)
**Pros:**
- Low cost (no SNG, no fiber installation)
- Both mobile
- Quick setup
**Cons:**
- Both affected by same issues (cellular congestion, weather)
- Not truly independent paths
**Best For:** Budget-conscious events, regional sports
**Setup:**
```
Primary: TVU One (Telstra SIMs)
Backup: LiveU LU600 (Optus SIMs)
Note: Different carriers = some independence
```
**Improvement:**
- Use different cellular providers (Telstra vs Optus)
- Different physical locations (reduce tower congestion)
---
## Failover Triggers & Automation
### Manual Failover
**How It Works:**
- Engineer monitors primary transmission quality
- If degradation noticed → calls director
- Director approves switch
- Technical director presses button → backup goes live
**Pros:**
- Human judgment (avoid false triggers)
- Controlled switchover
**Cons:**
- 30-60 second delay (human response time)
- Requires experienced crew
---
### Automatic Failover
**How It Works:**
- Receiver constantly monitors signal quality metrics
  - BER (Bit Error Rate)
  - Signal strength
  - Latency
  - Packet loss
- If threshold exceeded → instant switch to backup
**Metrics:**
- **BER > 1×10⁻⁶:** Switch (video artifacts visible)
- **Latency > 2 seconds:** Switch (unacceptable delay)
- **Packet loss > 5%:** Switch (dropouts)
**Pros:**
- Instant failover (0-1 frame delay)
- No human intervention needed
**Cons:**
- False triggers possible (brief interference)
- Requires sophisticated receiver equipment
**Equipment:**
- **Evertz DreamCatcher:** Automatic path switching
- **Ross Video Ultrix:** Redundant router with failover
- **Custom solutions:** Many broadcast switchers support automatic failover
---
## Geographic Diversity
### Single Point of Failure Risk
**Problem:**
```
Camera → Encoder → Transmission → [All via one location] → Broadcast
```
If venue loses power/network → everything fails.
**Solution: Distributed Infrastructure**
```
Camera → Encoder → Path A (Venue fiber)     ┐
                 → Path B (Cellular off-site) ├→ Broadcast
                 → Path C (SNG truck)         ┘
```
### Off-Site Backup Strategy
**Primary Transmission:** On-site at venue
**Backup Transmission:** Secondary location (1-5 km away)
**Example:**
- AFL match at MCG (Melbourne Cricket Ground)
- Primary: Fiber from MCG to broadcast center
- Backup: TVU cellular unit on rooftop 2 km away
- If MCG loses power/fiber → rooftop unit takes over
**Benefit:** Protects against venue-specific failures (power, network, fire alarm disruption)
---
## Power Redundancy for Transmission
### Transmission Equipment Power Needs
**Typical Setup:**
- **Encoder:** 100W
- **Cellular bonding unit:** 50-100W
- **Networking gear:** 50W
- **Total:** 200-250W per transmission path
### Power Backup Options
**Level 1: UPS (Uninterruptible Power Supply)**
- **Capacity:** 1,000W UPS (~4 hours runtime for 250W load)
- **Cost:** AUD $500-1,000
- **Use:** Protects against brief power blips
**Level 2: Generator**
- **Capacity:** 3-5 kVA portable generator
- **Runtime:** 8-12 hours per fuel tank
- **Cost:** AUD $2,000-5,000 purchase, AUD $200-500/day rental
- **Use:** Extended power outage protection
**Level 3: Dual Power Sources**
- **Venue AC power:** Primary
- **Generator:** Secondary (auto-start on AC fail)
- **UPS:** Seamless transition during switchover
- **Use:** Tier-1 events, cannot tolerate any power interruption
---
## Network Diversity
### Internet Service Provider (ISP) Redundancy
**Single ISP Risk:**
```
Venue → [Single ISP Fiber] → Broadcast Center
```
If ISP has outage → transmission fails.
**Dual ISP Solution:**
```
Venue → [ISP A Fiber] ┐
      → [ISP B Fiber] ├→ Broadcast Center
```
**Providers (Australia):**
- Primary: Telstra Enterprise
- Secondary: Optus Business
- Tertiary: TPG/Vodafone
**Cost:**
- Dual fiber installation: AUD $5,000-15,000
- Monthly: AUD $500-2,000 per link
**Fox Australia Strategy:**
- Permanent venues (MCG, SCG): Dual ISP fiber
- Temporary venues: Cellular bonding as ISP backup
---
## Redundancy Cost Examples
### Example 1: Regional Rugby Match (Low-Budget)
**Transmission:**
- Primary: LiveU LU200 (AUD $400/day rental)
- Backup: None (accept risk)
- **Total Cost:** AUD $400/day
**Risk Assessment:**
- Failure probability: ~10% (cellular congestion, weather)
- Cost of failure: AUD $5,000 (replay broadcast next day, minimal ad loss)
- **Risk × Cost:** $500 expected loss
- **Backup Cost:** Would be AUD $700/day (second unit)
- **Decision:** No backup justified (expected loss < backup cost)
---
### Example 2: AFL Finals Match (Medium Budget)
**Transmission:**
- Primary: Fiber (venue has existing, no rental cost)
- Backup: TVU One (AUD $800/day rental)
- Crew: Transmission engineer (AUD $1,200/day)
- **Total Cost:** AUD $2,000/day
**Risk Assessment:**
- Failure probability: ~2% (fiber is reliable)
- Cost of failure: AUD $100,000 (ad revenue loss, reputation)
- **Risk × Cost:** $2,000 expected loss
- **Backup Cost:** $2,000/day
- **Decision:** Backup justified (break-even on expected value)
---
### Example 3: AFL Grand Final (Maximum Redundancy)
**Transmission:**
- Primary: Fiber (existing infrastructure)
- Secondary: SNG truck C-band (AUD $15,000/day, both live simultaneously)
- Tertiary: TVU cellular (AUD $800/day, hot standby)
- Crew: 2× transmission engineers (AUD $2,400/day)
- **Total Cost:** AUD $18,200/day
**Risk Assessment:**
- Failure probability: ~0.1% (triple redundancy)
- Cost of failure: AUD $500,000+ (cannot fail)
- **Risk × Cost:** $500 expected loss
- **Backup Cost:** $18,200/day
- **Decision:** Backup over-insured, but reputation protection worth it
**Note:** For once-a-year tier-1 event, $18K insurance = trivial vs reputation risk.
---
## Redundancy Best Practices
### 1. Test Backup Systems Before Event
**Don't assume backup works:**
- Test full failover 24-48 hours before event
- Verify automatic switching (if configured)
- Confirm crew knows failover procedure
### 2. Independent Paths (Avoid Common Failure Points)
**Bad:**
```
Both fiber and cellular use same venue power → Power fails, both die
```
**Good:**
```
Fiber: Venue power
Cellular: Generator power (separate)
```
### 3. Monitor Both Paths Continuously
**Tools:**
- **Telestream iQ:** Real-time video quality monitoring
- **Evertz VistaLINK:** Transmission path monitoring
- **Custom dashboards:** Signal strength, BER, latency
**Alert on:**
- Primary degradation (switch to backup before failure)
- Backup unavailability (lose redundancy without noticing)
### 4. Document Failover Procedures
**Runbook should include:**
1. How to identify primary failure
2. Who authorizes switchover (director? engineer?)
3. Step-by-step switch procedure
4. How to restore primary after recovery
5. Contact info for ISP/satellite provider support
### 5. Assign Dedicated Transmission Engineer
**For tier-1 events:**
- Don't make camera operators handle transmission
- Dedicated engineer monitoring signal quality
- Authority to switch paths without director approval (if pre-authorized)
---
## Redundancy Decision Tree
```
START: Is this event live broadcast?
├─ NO → No redundancy needed (recorded content)
└─ YES → Continue
Is failure cost > $50,000?
├─ NO → Single path acceptable (or minimal backup)
└─ YES → Continue
Is venue in urban area with fiber?
├─ YES → Fiber primary + cellular backup
└─ NO → Cellular primary + SNG backup
Is event tier-1 (Grand Final, once-a-year)?
├─ YES → Dual redundant (both paths live) + tertiary standby
└─ NO → Hot backup (primary + standby)
Can budget support $15K+ for SNG?
├─ YES → Include SNG for maximum reliability
└─ NO → Dual cellular (different carriers)
```
---
## Future: IP-Based Redundancy
### RIST/SRT Protocols
**Reliable Internet Stream Transport (RIST) / Secure Reliable Transport (SRT)**
**How It Works:**
- Bonding multiple internet paths at IP level
- Automatic packet recovery (FEC)
- Path diversity built into protocol
**Advantage:**
- Use any IP connection (fiber + cellular + satellite + WiFi)
- Protocol handles failover automatically
- Lower cost than traditional broadcast redundancy
**Status (2026):**
- Emerging standard in broadcast
- Major vendors supporting (Haivision, Zixi, TVU)
- Fox Australia should evaluate for future
**Example Setup:**
```
[Camera] → [RIST Encoder] → Path A: Fiber     ┐
                          → Path B: Cellular   ├→ [RIST Decoder] → [Broadcast]
                          → Path C: Starlink   ┘
RIST protocol automatically uses best available path(s)
```
---
## Related Knowledge Files
- `tvu-transmission-systems.md` - Cellular bonding primary/backup
- `liveu-bonded-cellular.md` - Alternative cellular system
- `sng-satellite-specs.md` - Satellite backup systems
- `multi-camera-sports-broadcast.md` - Production workflows
- `power-distribution-broadcast.md` - Power redundancy for transmission gear
