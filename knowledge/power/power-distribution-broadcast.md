# Power Distribution for Broadcast Production
## Quick Reference
| Equipment | Typical Draw | Circuit Needed | Cable Type |
|-----------|--------------|----------------|------------|
| Broadcast camera | 150-250W | 16A (single) | 2.5mm² |
| LED light panel | 200-300W | 16A (2-3 units per circuit) | 2.5mm² |
| TVU/LiveU transmission | 100-200W | 16A (shared) | 2.5mm² |
| Production switcher | 200-400W | 16A | 2.5mm² |
| SNG uplink (HPA) | 2,000-3,000W | 32A (dedicated) | 6mm² |
| Crew comfort (heater/AC) | 1,500-2,000W | 32A | 6mm² |
## Use this knowledge when:
- Planning power infrastructure for outdoor production
- Calculating cable gauge requirements
- Designing distribution from generator to equipment
- Troubleshooting power quality issues
- Safety planning for electrical systems on-site
## DON'T use this knowledge when:
- Indoor venue with existing power infrastructure → use venue outlets
- Battery-powered equipment only → no distribution needed
- Single camera setup → domestic extension cord sufficient
- Venue electrician handling all power → defer to their expertise
---
## Power Distribution Overview
### Typical Broadcast Power Chain
```
[Generator] → [Main Distribution Panel] → [Distro Boxes] → [Equipment]
   10-40 kVA       32A/63A circuits        16A circuits      Final devices
```
### Why Distribution Matters
**Problem Without Proper Distribution:**
- Long cable runs = voltage drop (equipment malfunction)
- Overloaded circuits = breaker trips (broadcast interruption)
- Tangled cables = safety hazard
- No redundancy = single point of failure
**Solution: Staged Distribution:**
- Heavy cables from generator to central panel (minimize voltage drop)
- Distribution boxes closer to equipment (shorter final runs)
- Circuit breakers at each stage (protect against overload)
- Labeled circuits (quick troubleshooting)
---
## Cable Sizing & Voltage Drop
### Australian Standards (AS/NZS 3000)
**Maximum Voltage Drop Allowed:**
- **Lighting circuits:** 3% (6.9V on 230V system)
- **Power circuits:** 5% (11.5V on 230V system)
### Cable Gauge Selection
| Circuit Load | Cable Length | Minimum Cable Size |
|--------------|--------------|-------------------|
| 16A (10A used) | 0-30 meters | 2.5mm² |
| 16A (10A used) | 30-50 meters | 4mm² |
| 16A (10A used) | 50-100 meters | 6mm² |
| 32A (20A used) | 0-30 meters | 6mm² |
| 32A (20A used) | 30-50 meters | 10mm² |
| 63A (40A used) | 0-30 meters | 16mm² |
**Why This Matters:**
- Under-sized cable → excessive voltage drop → equipment won't start/run properly
- Camera voltage <200V → image flicker, unexpected shutdowns
- Transmission gear voltage <210V → encoding errors, dropouts
### Practical Example
**Scenario:** Generator 80 meters from camera positions
**Bad Setup:**
```
Generator → 2.5mm² cable (80m) → Camera
Voltage drop: ~15V (235V → 220V)
Result: Camera works, but marginal (risk of issues)
```
**Good Setup:**
```
Generator → 10mm² cable (70m) → Distro Box → 2.5mm² (10m) → Camera
Voltage drop: ~6V (235V → 229V)
Result: Camera receives clean power ✅
```
---
## Distribution Panel Types
### Powerlock Distribution (Professional Standard)
**What It Is:**
- Industrial locking connectors (Powerlock/Camlock)
- Color-coded: Blue=Neutral, Yellow/Green=Ground, Red/Black/White=Phase
- Rated: 200-400A single-phase or 3-phase
**Advantages:**
- Locking mechanism (won't accidentally disconnect)
- High current capacity
- Weather-resistant
**Use Case:**
- Main feed from generator to distribution panel
- High-power circuits (lighting, HVAC, SNG)
**Australian Suppliers:**
- **Lux Rental:** Distribution panels with Powerlock
- **White Light:** Theatrical/broadcast power distribution
---
### 32A CEE/Commando Distribution
**What It Is:**
- Blue round connectors (IEC 60309 standard)
- 230V single-phase, 32A rated
- Twist-lock mechanism
**Advantages:**
- Common in Australia (venue compatibility)
- IP44 rated (splash-proof)
- Easy to find/rent
**Use Case:**
- Sub-distribution from main panel
- Transmission equipment, production gear
- Venue tie-in points
---
### 16A Domestic Distro (Light Duty)
**What It Is:**
- Standard Australian 3-pin plugs (AS/NZS 3112)
- 230V, 10A-16A circuits
- RCD protection (safety)
**Advantages:**
- Cheapest option
- Compatible with all consumer equipment
- Available everywhere
**Disadvantages:**
- Not locking (can pull out)
- Lower current capacity
- Not weather-resistant (indoor use only)
**Use Case:**
- Final connection to cameras, laptops, monitors
- Indoor production areas
- Non-critical equipment
---
## Circuit Breaker Protection
### Why Breakers Matter
**Without Breakers:**
```
Overloaded circuit → Cable overheats → Fire risk → Equipment damage
```
**With Breakers:**
```
Overloaded circuit → Breaker trips → Power cut (annoying) but safe
```
### Breaker Sizing
**Rule:** Breaker rating should match cable capacity, NOT equipment load
**Example:**
- Cable: 2.5mm² (rated 20A continuous)
- Equipment load: 10A (2,300W)
- **Correct breaker:** 16A or 20A (protects cable)
- **Incorrect breaker:** 32A (cable could overheat before breaker trips)
### RCD (Residual Current Device)
**What It Is:**
- Safety device detecting current leakage to ground
- Trips if >30mA leakage (prevents electrocution)
**Where Required (AS/NZS 3000):**
- All outdoor power circuits
- Circuits in wet locations
- Portable equipment supply
**Nuisance Tripping:**
- RCDs can trip from:
  - Earth leakage from multiple devices (cumulative)
  - Faulty equipment
  - Moisture/condensation in connectors
**Solution:**
- Use RCD at distribution panel (not per device)
- Check equipment for earth leakage before event (Megger test)
- Keep connectors dry (gaffers tape, plastic bags)
---
## Cable Management
### Cable Runs Best Practices
**Route Planning:**
1. **Avoid traffic paths** - Don't run cables where people/vehicles will cross
2. **Cable ramps** - If crossing paths unavoidable, use heavy-duty cable ramps
3. **Secure to ground** - Tent stakes, sandbags (prevent cable movement)
4. **Coil excess** - Don't leave slack lying around (trip hazard)
**Labeling:**
- **Both ends:** Label cable at source AND destination
- **Format:** "CAM 1 POWER" / "TX UNIT A"
- **Weather-resistant:** Use laminated labels or gaffer tape + marker
**Color Coding (Optional but Helpful):**
- Red gaffer tape: High voltage (32A+ circuits)
- Yellow tape: Lighting circuits
- Blue tape: Production/cameras
- Green tape: Transmission
---
### Cable Protection
**Ground Protection:**
- Heavy-duty cable ramps (cars/trucks can drive over)
- Plastic conduit (light foot traffic)
- Bury cables (if event multi-day, ground soft enough)
**Overhead Protection:**
- Catenary cable support (hang cables above ground)
- Min height: 3 meters (avoid head strikes)
**Weather Protection:**
- **Connectors:** IP44-rated or tape/bag joints
- **Cables:** Outdoor-rated (UV-resistant jacket)
- **Water:** Avoid puddles/standing water (even outdoor cable has limits)
---
## Load Balancing & Phase Distribution
### Single-Phase vs Three-Phase
**Single-Phase (230V):**
- Standard household power
- Most broadcast equipment designed for single-phase
- Generators typically supply single-phase (or 3-phase convertible)
**Three-Phase (400V between phases, 230V phase-to-neutral):**
- Industrial/commercial power
- Higher efficiency for large loads
- Distribution: Balance load across 3 phases
**Phase Balancing Example:**
```
Phase A (Red):    Cameras 1-2, Lighting 1-2  = 3,500W
Phase B (White):  Cameras 3-4, Lighting 3-4  = 3,400W
Phase C (Blue):   Transmission, Production   = 3,600W
Total: 10,500W balanced across 3 phases (3,500W each)
```
**Why Balance Matters:**
- Unbalanced load → Neutral current → voltage instability
- Overloaded phase → Breaker trips → Only 1/3 of equipment dies (2/3 stays powered)
---
## Power Quality Issues & Solutions
### Voltage Sag (Brown-Out)
**Symptoms:**
- Camera image flickers
- Monitors go dim
- Equipment restarts unexpectedly
**Causes:**
- Cable too small (voltage drop)
- Generator overloaded
- Faulty generator voltage regulator
**Solutions:**
- Use larger cable gauge
- Reduce load or upgrade generator
- Check generator output voltage (should be 230V ±6%)
---
### Electrical Noise (Interference)
**Symptoms:**
- Audio hum/buzz (50 Hz hum in recordings)
- Video interference (rolling bars)
- Wireless systems dropouts
**Causes:**
- Ground loops (multiple ground paths)
- LED dimmers (cheap dimmers create RF noise)
- Generators with poor voltage regulation
**Solutions:**
- **Ground Loops:** Lift ground on audio equipment (only if safe)
- **LED Dimmers:** Use broadcast-grade dimmers (flicker-free, low RF noise)
- **Generator Noise:** Use line conditioner or UPS (cleans power)
---
### Power Factor Issues
**What Is Power Factor:**
- Ratio of real power (watts) to apparent power (volt-amperes)
- Poor power factor = generator works harder for same wattage
**Typical Equipment Power Factors:**
- **LED lights:** 0.95 (good)
- **Cameras/electronics:** 0.7-0.8 (acceptable)
- **Old fluorescent ballasts:** 0.5-0.6 (poor)
**Impact:**
- 10 kVA generator with PF 0.8 = only 8 kW real power available
- Mix of equipment averages ~0.75-0.85 PF (plan for this)
**Solution:**
- Use equipment with high power factor (>0.9)
- Oversize generator by ~15-20% to compensate
---
## Emergency & Backup Power
### UPS (Uninterruptible Power Supply)
**What It Is:**
- Battery backup providing power during outages
- Instant switchover (0ms, seamless)
**Use Cases:**
- **Transmission gear:** 10-15 minutes UPS (time to switch to backup generator)
- **Production switcher:** 5 minutes UPS (finish current segment, cutaway)
- **Cameras:** Usually no UPS (battery-powered anyway)
**Sizing:**
- TVU transmission: 200W × 15 min = 50 Wh battery
- Typical UPS: 1,000W, 1,000 Wh (60 minutes at 200W load)
- Cost: AUD $500-1,500 (1-3 kVA UPS)
---
### Dual Power Feed
**Setup:**
```
Generator A → Circuit A → [Automatic Transfer Switch] → Equipment
Generator B → Circuit B → ↑
```
**How It Works:**
- Equipment normally powered by Circuit A
- If Circuit A fails → ATS switches to Circuit B (within 50ms)
- Critical for tier-1 events (Grand Finals)
**Cost:**
- ATS unit: AUD $500-2,000
- Dual generator rental: AUD $1,500-3,000/day
---
## Safety: Electrical Hazards
### Tag Out / Lock Out (TOLO)
**Procedure:**
- Before working on powered circuits → Lock breaker OFF
- Attach tag: "DO NOT ENERGIZE - WORK IN PROGRESS"
- Test circuit dead (voltage tester)
- Work safely
- Remove tag/lock when complete
**Who Can Work on Power:**
- Licensed electrician ONLY for:
  - Generator connection to distribution
  - Main distribution panel modifications
  - Anything >250V or >32A
- Broadcast crew can:
  - Plug in equipment to existing outlets
  - Run cables from distribution to gear
---
### Wet Weather Operation
**Risks:**
- Water + electricity = electrocution hazard
- Wet connectors = short circuits, RCD trips
**Mitigation:**
- **IP-rated connectors:** IP44 minimum (splash-proof)
- **Elevated distribution:** Boxes off ground (milk crates, cable ramps)
- **Tarps/tents:** Cover distribution panels (vent for heat dissipation)
- **Gaffers tape + plastic bags:** Seal all outdoor connections
**If Severe Weather:**
- Shut down non-essential circuits
- Reduce load (less heat = less condensation)
- Post crew to monitor for water ingress
---
## Cost Analysis: Distribution Equipment
### Rental Costs (Australia, per day)
**Basic Distribution:**
- 32A distro box (6× 16A outlets): AUD $50-80/day
- 50m × 2.5mm² cable: AUD $20-30/day
- 50m × 6mm² cable: AUD $40-60/day
- Cable ramps (per unit): AUD $15-25/day
**Professional Distribution:**
- Powerlock main distro panel: AUD $200-400/day
- Camlock cables (10m sets): AUD $50-80/day
- UPS (1 kVA): AUD $80-120/day
**Full Package (Typical Sports Event):**
- Generator (10 kVA twin-pack): AUD $1,000/day
- Distribution panel + cables: AUD $400/day
- Cable protection (ramps, etc.): AUD $100/day
- **Total Power Infrastructure:** AUD $1,500/day
---
## Distribution Layout Example
### Fox Rugby Match (4 Cameras, 2 Transmission Units)
**Main Feed:**
```
Twin-Pack Generator (10 kVA)
    ↓ (10mm² Powerlock, 60m)
Main Distribution Panel (Site A)
    ├─ Circuit 1: 32A → Lighting Distro → 4× LED Panels
    ├─ Circuit 2: 16A → Camera Distro → Cameras 1-2
    ├─ Circuit 3: 16A → Camera Distro → Cameras 3-4
    ├─ Circuit 4: 16A → Transmission Distro → TVU Units 1-2
    ├─ Circuit 5: 16A → Production Distro → Switcher, Monitors
    └─ Circuit 6: 32A → Crew Comfort → Heaters, Coffee
```
**Cable Runs:**
- Generator to Main Panel: 60m (10mm²)
- Main Panel to Camera Area: 30m (4mm²)
- Main Panel to Production Area: 20m (2.5mm²)
- Final drops to equipment: 5-10m (2.5mm²)
**Total Cable Needed:**
- 60m × 10mm² (Powerlock): 1× set
- 100m × 4mm²: 4× circuits
- 100m × 2.5mm²: 6× circuits
- Distribution boxes: 3× (cameras, transmission, production)
---
## Troubleshooting Common Issues
### Breaker Keeps Tripping
**Cause 1: Overloaded Circuit**
- Check total load on circuit
- Solution: Redistribute load, upgrade to 32A circuit
**Cause 2: Faulty Equipment**
- One device causing short circuit
- Solution: Disconnect devices one-by-one, identify faulty unit
**Cause 3: Nuisance RCD Trip**
- Multiple devices with minor earth leakage
- Solution: Use RCD at panel (not per device), check for wet connectors
---
### Equipment Won't Power On
**Cause 1: Low Voltage**
- Cable too small, too long
- Solution: Measure voltage at equipment (should be 220-240V)
**Cause 2: Reverse Polarity**
- Active/Neutral swapped (rare with modern connectors)
- Solution: Check with polarity tester, correct wiring
**Cause 3: Equipment Fault**
- Device itself damaged
- Solution: Test with known-good equipment, isolate fault
---
## Related Knowledge Files
- `twin-pack-generator-systems.md` - Power generation
- `generator-fuel-costs-australia.md` - Refueling logistics
- `multi-camera-sports-broadcast.md` - Total power requirements
- `wireless-frequency-licensing.md` - RF noise from power systems
