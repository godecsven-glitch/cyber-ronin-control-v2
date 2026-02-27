# SNG (Satellite News Gathering) Specifications
## Quick Reference
| Need | Solution |
|------|----------|
| Live sports broadcast | Ku-band SNG truck |
| Remote location (no cellular) | Flyaway satellite terminal |
| International feed distribution | C-band uplink |
| Weather-resistant transmission | Ka-band (backup C-band) |
| Quick deploy (<30 min) | Auto-acquire satellite dish |
## Use this knowledge when:
- Broadcasting from remote locations without cellular/fiber
- International sports events requiring global distribution
- Weather-critical events where cellular may fail (storms, floods)
- Tier-1 events requiring absolute reliability (Grand Finals, Olympics)
- Backup transmission for fiber-based broadcasts
## DON'T use this knowledge when:
- Urban venues with fiber available → fiber is cheaper and better quality
- Budget under $50K for event → SNG extremely expensive
- Short-duration events (<2 hours) → setup time doesn't justify cost
- Cellular bonding adequate → SNG overkill for routine sports
---
## SNG Technology Overview
### What is SNG?
Satellite News Gathering: Portable satellite uplink systems for live video transmission from remote locations to broadcast facilities.
### How It Works
```
[Camera] → [Encoder] → [Uplink] → [Satellite] → [Downlink] → [Broadcast Center]
```
### Key Components
1. **Satellite Dish** (0.8m - 2.4m diameter)
2. **High-Power Amplifier (HPA)** (50W - 400W)
3. **Block Up-Converter (BUC)**
4. **Encoder/Modulator**
5. **Satellite Modem**
6. **Power Generator** (typically diesel, 5-10 kVA)
---
## Frequency Bands
### Ku-Band (12-18 GHz)
**Most common for SNG**
**Advantages:**
- Smaller dishes (0.8m - 1.8m portable)
- Widely available satellite capacity
- Good for mobile/temporary applications
**Disadvantages:**
- Rain fade (heavy rain degrades signal)
- Requires higher power during storms
- Limited by weather in tropical climates
**Australia Satellites:**
- Optus C1/D2/D3 (160°E) - Primary SNG
- NBN Sky Muster (163°E) - Emergency backup
**Typical Use:** Sports trucks, news gathering, temporary event coverage
---
### C-Band (4-8 GHz)
**Heavy weather reliability**
**Advantages:**
- Rain-resistant (minimal fade during storms)
- Reliable in tropical/monsoon climates
- Lower power requirements
**Disadvantages:**
- Larger dishes (2.4m - 4.5m, not easily portable)
- Less available bandwidth
- Terrestrial interference (microwave links)
**Australia Satellites:**
- Intelsat (various positions)
- Used primarily for fixed infrastructure
**Typical Use:** Permanent venue installations, international feeds
---
### Ka-Band (26-40 GHz)
**Emerging high-bandwidth option**
**Advantages:**
- Smaller dishes than Ku for same throughput
- Higher bandwidth available
- Less congested spectrum
**Disadvantages:**
- Severe rain fade (worse than Ku)
- Limited satellite coverage (Australia limited)
- Expensive equipment
**Typical Use:** Not widely adopted for SNG in Australia yet (future technology)
---
## SNG Vehicle Types
### Full-Size SNG Truck
**Large broadcast vehicle with integrated satellite uplink**
**Specifications:**
- Dish: 1.8m - 2.4m auto-acquire
- Power: 10-20 kVA onboard generator
- Production: Integrated switcher, cameras, monitors
- Crew: 3-5 people (engineer, operators, director)
- Setup Time: 20-30 minutes
**Australian Providers:**
- **NEP Australia:** Full fleet of SNG trucks
- **Global Television:** Owns several trucks
- **Seven/Nine/Ten Networks:** Own trucks (rarely rent externally)
**Rental Cost:** AUD $15,000-25,000/day (with crew)
**Use Case:** Major sports (AFL/NRL finals), breaking news, elections
---
### SNG Van (Compact)
**Smaller vehicle, still integrated satellite**
**Specifications:**
- Dish: 1.2m - 1.5m auto-acquire
- Power: 5-8 kVA generator
- Crew: 2-3 people
- Setup Time: 15-20 minutes
**Rental Cost:** AUD $8,000-12,000/day
**Use Case:** Regional sports, news, smaller events
---
### Flyaway System
**Portable kit, can be transported by car/plane**
**Specifications:**
- Dish: 0.8m - 1.2m manual or motorized pointing
- Power: External generator required (3-5 kVA)
- Transport: Pelican cases (airline checkable)
- Crew: 1-2 people (experienced satellite engineer required)
- Setup Time: 30-60 minutes (manual pointing)
**Purchase Cost:** AUD $80,000-150,000
**Rental Cost:** AUD $3,000-5,000/day (equipment only, no crew)
**Use Case:** International sports (Olympics, World Cup), disaster coverage, extreme remote locations
---
## Satellite Capacity Booking
### How Satellite Bandwidth is Sold
**Occasional Use (Per Event):**
- Book transponder segment for specific time window
- Cost: AUD $500-2,000/hour (depends on satellite, bandwidth, region)
- Minimum: Usually 2-4 hour blocks
- Booking: 48-72 hours advance notice (urgent bookings premium)
**Full-Time Lease:**
- Lease transponder segment 24/7/365
- Cost: AUD $50,000-200,000/month (depends on bandwidth, coverage)
- Use Case: Networks with constant transmission needs
**Fox Australia Typical:**
- Occasional use for sports events
- Book 4-6 hour windows for live matches
- Backup booking for major finals
---
### Satellite Coordination
**Who Coordinates:**
- **Intelsat** (C-band satellites)
- **Optus** (Ku-band for Australia)
- **Satellite booking agents** (e.g., Globecast, PlayBox)
**What They Provide:**
- Satellite position (orbital slot)
- Transponder frequency
- Polarization (horizontal/vertical)
- Symbol rate and FEC settings
- Uplink power requirements
**Engineering Handoff:**
SNG engineer receives coordination sheet → configures modem/encoder → performs link test → confirms with downlink facility → goes live.
---
## Technical Configuration
### Typical SNG Settings (Ku-Band)
**Uplink Frequency:** 14.0 - 14.5 GHz
**Downlink Frequency:** 11.7 - 12.2 GHz
**Polarization:** Horizontal or Vertical (coordinated)
**Symbol Rate:** 4-10 Msps (megasymbols per second)
**FEC (Forward Error Correction):** 3/4 or 5/6
**Modulation:** QPSK or 8PSK
**Bandwidth:** 5-10 MHz typical
**Bitrate:** 8-15 Mbps (HD), 20-30 Mbps (1080p high quality)
### Encoder Settings
- **Codec:** H.264 (standard), HEVC/H.265 (newer, better compression)
- **Resolution:** 1080i50 (broadcast standard Australia/PAL regions)
- **Bitrate:** 10-12 Mbps (good quality HD)
- **Audio:** Dolby Digital or PCM
---
## Power Requirements
### SNG Truck/Van
**Built-in Generator:**
- 10-20 kVA diesel generator
- Runtime: 8-12 hours per tank
- Fuel consumption: ~5-10 liters/hour
### Flyaway System
**External Generator Required:**
- 3-5 kVA portable generator
- Honda EU30is or Yamaha EF3000iS (quiet inverter types preferred)
- Runtime: 6-8 hours per tank (~10 liters)
### Power Consumption Breakdown
- **HPA (High Power Amplifier):** 200-400W (50W - 200W output RF)
- **Modem/Encoder:** 100-150W
- **Monitors/Switcher:** 200-300W
- **AC for crew:** 500-1,000W
- **Total:** 1,000-2,000W typical
---
## Link Budget & Rain Fade
### What is Link Budget?
Calculation ensuring sufficient signal strength from uplink → satellite → downlink, accounting for losses (distance, atmosphere, rain).
### Rain Fade Margin
**Ku-Band:**
- Clear sky: 0 dB fade
- Light rain: 2-5 dB fade
- Heavy rain: 10-15 dB fade
- Severe storm: 20+ dB fade
**Engineering Solution:**
- Design link with 10-15 dB margin (excess power)
- During rain, increase uplink power (if HPA capable)
- Switch to lower symbol rate (more robust, lower bitrate)
**C-Band:**
- Much less rain fade (~2-3 dB in heavy rain)
- Preferred for tropical climates (Northern Australia)
---
## Latency
### SNG Glass-to-Glass Latency
**Total Delay:** 500-700ms
**Breakdown:**
- Encoding: 50-100ms
- Uplink → Satellite: 120ms (22,000 km distance to GEO satellite)
- Satellite → Downlink: 120ms
- Decoding: 50-100ms
- Network routing: 50-100ms
**Comparison:**
- Fiber: 20-50ms
- Cellular bonding: 1,000-2,000ms
- SNG: 500-700ms (middle ground)
**Impact:**
- Noticeable delay for live interviews (IFB/return audio delayed)
- Acceptable for live sports broadcast (viewers don't notice)
---
## Regulatory & Licensing (Australia)
### ACMA (Australian Communications and Media Authority)
**Transmit License Required:**
- SNG uplink operates in licensed satellite spectrum
- Fox (or SNG provider) must hold ACMA satellite uplink license
- **Class License** for temporary/mobile SNG (most common)
- **Apparatus License** for permanent installations
**Application Process:**
- 2-4 weeks advance for new license
- Renewal: Annual
- Cost: AUD $500-1,500/year (depending on power/frequency)
### Coordination with Aviation
- SNG dishes must avoid pointing at aircraft flight paths during transmission
- Airports: SNG trucks not permitted within 5 km of runways during uplink
- Engineer responsibility: Verify safe pointing angle
---
## Advantages of SNG vs Fiber/Cellular
| Factor | SNG | Fiber | Cellular Bonding |
|--------|-----|-------|------------------|
| **Setup Time** | 20-60 min | Hours-days (installation) | 5-10 min |
| **Reliability (Weather)** | High (C-band), Medium (Ku-band) | Highest | Low (rain/congestion) |
| **Latency** | 500-700ms | 20-50ms | 1,000-2,000ms |
| **Cost (Remote Location)** | Medium ($5K-15K/day) | High ($10K-50K install) | Low ($500-1K/day) |
| **Mobility** | Medium (truck) to High (flyaway) | None (fixed) | Highest |
**Use SNG When:**
- Remote location (outback, offshore, international)
- Fiber unavailable or cost-prohibitive
- Tier-1 event requiring backup to fiber
- Weather reliability critical (C-band in storms)
---
## Cost Example: Fox Sports AFL Final
### Scenario
AFL Grand Final at MCG (Melbourne Cricket Ground). Primary fiber uplink, SNG as backup.
**SNG Equipment (Backup Role):**
- SNG truck (standby mode): AUD $12,000/day
- Satellite capacity booking (4-hour window, on-call): AUD $2,000
- Crew (satellite engineer on-site): AUD $1,200/day
- **Total:** AUD $15,200
**Justification:**
- AFL Grand Final = cannot fail
- Fiber primary, SNG hot backup
- If fiber fails → switch to SNG within 2 minutes
- Insurance cost = worth it for tier-1 event
**Alternative (No Backup):**
- Risk: Fiber cut during game → broadcast goes dark
- Fox would lose millions in ad revenue + reputation damage
- $15K backup cost = trivial insurance
---
## Future: SNG Alternatives
### Starlink (LEO Satellite)
**Emerging competitor to traditional SNG**
**Advantages:**
- Lower latency (20-40ms, LEO satellites at 550 km altitude)
- Smaller dish (flat panel, ~60 cm)
- Lower cost (~AUD $139/month service)
**Disadvantages:**
- Not broadcast-grade yet (consumer service, no SLA)
- Upload speeds limited (20-40 Mbps, sufficient for HD but not 4K)
- No guaranteed bandwidth (best-effort service)
**Status (2026):**
- Starlink Business available in Australia
- Some broadcasters testing for news gathering
- Not yet proven for tier-1 sports (reliability concerns)
**Fox Australia Recommendation:**
- Test Starlink for tier-2 events (regional sports)
- Not yet ready to replace SNG for AFL/NRL finals
---
## Troubleshooting Common SNG Issues
### No Lock on Satellite
- **Cause:** Incorrect pointing, wrong satellite selected, polarization error
- **Solution:** Re-acquire satellite using beacon signal, verify coordinates
### Poor Signal Quality (High BER)
- **Cause:** Rain fade, insufficient uplink power, interference
- **Solution:** Increase power (if capable), reduce symbol rate, wait for rain to pass
### Intermittent Dropouts
- **Cause:** Satellite interference (another uplink on same frequency), dish movement (wind)
- **Solution:** Coordinate frequency with satellite provider, stabilize dish (guy wires)
### Audio/Video Out of Sync
- **Cause:** Encoder settings, satellite delay compensation not configured
- **Solution:** Adjust A/V sync offset in encoder settings
---
## Australian SNG Providers
### SNG Truck Rental
- **NEP Australia:** (02) 9906 4266 - Full fleet, tier-1 events
- **Global Television:** (03) 9208 9000 - Trucks + flyaway kits
- **Seven/Nine/Ten Networks:** Own trucks (rarely available for external rental)
### Satellite Capacity Booking
- **Optus Satellite:** 1300 OPTUS1 - Ku-band capacity
- **Globecast Australia:** Satellite coordination + booking agent
- **PlayBox Technology:** Local reseller for Intelsat capacity
### Flyaway Equipment Purchase
- **Hitachi Kokusai:** (02) 8596 3400 - SNG equipment sales
- **ETL Systems (via distributors)** - Flyaway kits
---
## Related Knowledge Files
- `transmission-redundancy-planning.md` - Backup transmission strategies
- `starlink-broadcast-specs.md` - LEO satellite alternative
- `multi-camera-sports-broadcast.md` - Production workflows
- `power-distribution-broadcast.md` - Generator requirements for SNG
