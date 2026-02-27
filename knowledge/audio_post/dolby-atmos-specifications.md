# Dolby Atmos Specifications for Broadcast & Streaming
## Quick Reference
| Platform | Atmos Required? | Delivery Format | Bed Config | Objects |
|----------|-----------------|-----------------|------------|---------|
| Netflix (Premium) | Yes | ADM BWF (.wav) | 7.1.4 | Up to 128 |
| Disney+ | Preferred | ADM BWF | 7.1.4 | Up to 128 |
| Amazon Prime | Optional | ADM BWF | 5.1.4 or 7.1.4 | Up to 128 |
| Apple TV+ | Preferred | ADM BWF | 7.1.4 | Up to 128 |
| Theatrical (Cinema) | Standard | DCP | 7.1.4 or 9.1.6 | Up to 128 |

## Use this knowledge when:
- Mixing for premium streaming platforms (Netflix, Disney+, Apple TV+)
- Theatrical releases requiring immersive audio
- High-end broadcast productions (major sports, prestige dramas)
- Content destined for Atmos-capable devices (soundbars, AVRs, headphones)

## DON'T use this knowledge when:
- Standard broadcast (stereo/5.1 sufficient)
- Budget constraints (Atmos adds 50-100% to audio post cost)
- Short-form content (social media, web videos)
- Legacy delivery only (no Atmos playback infrastructure)

---

## What is Dolby Atmos?

### Object-Based Audio (vs Channel-Based)

**Traditional Surround (5.1, 7.1):**
- **Channel-based:** Sound assigned to specific speakers
  - Example: "This car sound goes to left surround speaker"
- **Problem:** Only works for specific speaker configuration
  - 5.1 mix doesn't translate well to 7.1 or headphones

**Dolby Atmos:**
- **Object-based:** Sound is a 3D object with position in space
  - Example: "This helicopter is 30° left, 45° up"
- **Renderer:** Playback system calculates which speakers play sound
  - Same mix adapts to 5.1.2, 7.1.4, 9.1.6, headphones, soundbar

**Result:**
- Single Atmos mix works on any speaker configuration
- Immersive experience (height speakers for overhead sounds)

---

### Atmos Speaker Configuration

**Format: X.Y.Z**
- **X:** Floor speakers (L, R, C, Ls, Rs, Lb, Rb)
- **Y:** Subwoofer (LFE, always 1)
- **Z:** Height/ceiling speakers (Ltf, Rtf, Ltr, Rtr)

**Common Configurations:**

**5.1.4 (Entry Atmos):**
- 5 floor speakers (L, R, C, Ls, Rs)
- 1 subwoofer
- 4 ceiling speakers (Ltf, Rtf, Ltr, Rtr)

**7.1.4 (Standard Streaming):**
- 7 floor speakers (L, R, C, Ls, Rs, Lsb, Rsb)
- 1 subwoofer
- 4 ceiling speakers
- **Most common for Netflix, Disney+**

**9.1.6 (Theatrical/Premium):**
- 9 floor speakers (adds wide L/R)
- 1 subwoofer
- 6 ceiling speakers (adds mid ceiling pair)
- Used in cinemas, premium home theaters

---

## Atmos Mix Workflow

### Stage 1: Bed Creation (7.1.4 Foundation)

**What is a Bed:**
- Traditional channel-based mix (like 7.1 surround)
- Foundation for Atmos mix
- Contains most content (dialogue, ambience, music)

**Bed Channels (7.1.4):**
- **L/R (Left/Right):** Music, stereo ambience
- **C (Center):** Dialogue (primary)
- **LFE (Subwoofer):** Bass <120 Hz
- **Ls/Rs (Left/Right Surround):** Rear ambience
- **Lsb/Rsb (Left/Right Surround Back):** Additional rear coverage
- **Ltf/Rtf (Left/Right Top Front):** Overhead front
- **Ltr/Rtr (Left/Right Top Rear):** Overhead rear

**Mixing to Bed:**
- 80-90% of content stays in bed
- Continuous sounds (ambience, music, dialogue)
- Bed provides compatibility (downmixes to 5.1/stereo easily)

---

### Stage 2: Object Placement

**What are Objects:**
- Discrete sounds with 3D position
- Up to 128 dynamic objects (move in space)
- Rendered independently (adapt to speaker layout)

**When to Use Objects:**

**1. Moving Sounds:**
- Helicopter flyover (starts front, passes overhead, exits rear)
- Car passing (left to right across soundstage)
- Bird flying around scene

**2. Immersive Effects:**
- Rain (surrounds listener from all directions including overhead)
- Crowd ambience (voices all around)
- Explosion debris (shrapnel falling from above)

**3. Precise Positioning:**
- Off-screen sound (exactly 45° right, ear level)
- Height-specific (footsteps on floor above character)

**Object Parameters:**
- **X (Azimuth):** Left (-90°) to Right (+90°)
- **Y (Elevation):** Floor (0°) to Ceiling (+90°)
- **Z (Distance):** Near to far (not always supported)
- **Size:** Point source vs diffuse area

**DAW Support:**
**Avid ProTools (with Dolby Atmos Renderer):**
- Object tracks (up to 128)
- Panner plugin (position objects in 3D space)
- Real-time monitoring (hear Atmos mix in studio)

**Steinberg Nuendo:**
- Native Atmos support (no external renderer needed)
- VST3-based object panning

**Reaper:**
- Atmos via plugins (ADM Export plugin)
- More affordable option

---

### Stage 3: Rendering & Monitoring

**Dolby Atmos Production Suite (Required):**
- **Dolby Atmos Renderer:** Software that plays back Atmos mix
- **Dolby Atmos Panner:** DAW plugin for object positioning
- **Dolby Atmos Mastering Suite:** Final delivery prep

**Cost:**
- ProTools Ultimate + Atmos Renderer: ~USD $100/month subscription
- Perpetual license: ~USD $3,000-5,000

**Monitoring Setup:**

**Minimum (5.1.4):**
- 5 floor speakers + subwoofer
- 4 ceiling speakers (or upward-firing modules)
- Cost: AUD $3,000-10,000 (monitors + AVR)

**Professional (7.1.4):**
- 7 floor monitors + subwoofer
- 4 ceiling monitors
- Calibrated room (acoustic treatment)
- Cost: AUD $30,000-100,000+

**Headphone Monitoring (Binaural):**
- Atmos renderer creates binaural mix (3D audio for headphones)
- Allows mixing without full speaker setup
- Not ideal (speakers preferred) but workable

---

## Loudness & Delivery Specs

### Loudness Targets (Streaming)

**Netflix:**
- **Integrated Loudness:** -27 LUFS ±2 LU
- **True Peak:** -2 dBTP
- **Rationale:** Preserve dynamic range (cinematic experience)

**Disney+ / Apple TV+:**
- **Integrated Loudness:** -24 LUFS ±2 LU
- **True Peak:** -2 dBTP

**Amazon Prime:**
- **Integrated Loudness:** -24 LUFS ±2 LU
- **True Peak:** -2 dBTP

**Measurement:**
- ITU-R BS.1770-4 algorithm
- Integrated loudness (entire programme)
- Dialogue-gated measurement (ignores music-only sections)

---

### Delivery Format: ADM BWF

**What is ADM:**
- **Audio Definition Model:** Metadata standard for object-based audio
- Contains bed channels + object positions + metadata
- Single .wav file (multichannel BWF)

**File Structure:**
- **Bed:** 7.1.4 channels (12 channels total)
- **Objects:** Up to 128 dynamic objects
- **Metadata:** Embedded in BWF header (XML-based ADM)

**Specs:**
- **Bit Depth:** 24-bit
- **Sample Rate:** 48 kHz (broadcast standard)
- **Format:** BWF (Broadcast Wave Format, .wav extension)
- **Channels:** 12 (bed) + objects

**Naming Convention (Netflix example):**
```
ProjectName_Atmos_EN_5.1_v01.wav
```

---

## Downmixing (Atmos → 5.1 → Stereo)

**Problem:**
- Not all viewers have Atmos systems
- Need 5.1 and stereo versions too

**Automatic Downmix:**
- Dolby Renderer creates downmixes automatically
- Atmos → 7.1 → 5.1 → Stereo

**Downmix Process:**

**Atmos → 5.1:**
- Ceiling speakers fold down to surround speakers
- Objects positioned based on azimuth (height ignored)
- LFE channel preserved

**5.1 → Stereo:**
- Center channel (dialogue) → Both L/R (+3 dB)
- Surrounds → L/R (reduced level, -3 dB)
- LFE → L/R (reduced, or omitted)

**Manual Trim:**
- Mixer can adjust downmix levels
- Ensure dialogue clear in stereo
- Music balance preserved

**Deliverables:**
- Atmos (ADM BWF)
- 5.1 (6-channel WAV or MXF)
- Stereo (2-channel WAV or AAC)

---

## Theatrical vs Streaming Atmos

### Differences

**Theatrical (Cinema):**
- **Loudness:** 85 dB SPL reference (VERY loud)
- **Dynamic Range:** Wide (whisper to explosion, huge difference)
- **Configuration:** 9.1.6 or larger (30+ speakers in cinema)
- **Delivery:** DCP (Digital Cinema Package)

**Streaming (Home):**
- **Loudness:** -27 LUFS (quieter, home environment)
- **Dynamic Range:** Compressed (viewers don't want huge swings)
- **Configuration:** 5.1.4 or 7.1.4 (home theater)
- **Delivery:** ADM BWF (file-based)

**Adaptation:**
- Theatrical mix → Streaming mix requires "near-field" remix
- Reduce dynamic range (compress peaks)
- Boost dialogue (ensure clarity on smaller systems)
- Reduce LFE (home subs less powerful than cinema)

---

## Creative Uses of Atmos

### Height Channel Examples

**1. Overhead Action:**
- Helicopter flyover (starts front, passes overhead to rear)
- Plane taking off (rises from ground level to overhead)
- Drone shot (camera perspective overhead)

**2. Environmental Immersion:**
- Rain (ceiling speakers for rain hitting roof above)
- Forest (birds in trees, overhead rustling)
- Indoor scenes (footsteps on floor above)

**3. Music Enhancement:**
- Strings/choir in height (cathedral-like space)
- Reverb tails (spatial decay upward)
- Percussion (cymbals overhead, natural position)

---

### Object Panning Techniques

**1. Flyby (Moving Object):**
- Helicopter enters at Front Left → passes overhead → exits Rear Right
- Object path: (-45°, 0°) → (0°, +45°) → (+45°, -30°)
- Smooth automation over 5-10 seconds

**2. Ambience Spread (Static Objects):**
- Forest ambience: 8 objects placed around listener
  - 4 at ear level (N, E, S, W)
  - 4 overhead (NE, SE, SW, NW at +45° elevation)
- Creates enveloping environment

**3. Off-Screen Dialogue:**
- Character speaks from exact off-screen position
- Example: Character exits frame right → voice object at +90° azimuth
- Maintains spatial coherence

---

## Australian Atmos Facilities

### Mix Studios (Dolby Atmos Certified)

**Soundfirm (Melbourne, Sydney):**
- 7.1.4 Atmos mix stages
- Used for Netflix, Disney+ content
- Cost: AUD $400-800/hour

**Trackdown Studios (Sydney):**
- Atmos mixing for film, streaming
- Cost: AUD $350-700/hour

**Deluxe Australia (Melbourne):**
- Post-production, Atmos capability
- Cost: AUD $300-600/hour

**Freelance Atmos Mixers:**
- AUD $80-150/hour (home studio)
- AUD $600-1,200/day (full service)

---

## Budget Implications

### Cost Comparison (1-hour drama)

**Stereo Mix:**
- Labour: 2 days × $800 = AUD $1,600
- Studio: 16 hours × $150 = AUD $2,400
- **Total:** AUD $4,000

**5.1 Mix:**
- Labour: 3 days × $800 = AUD $2,400
- Studio: 24 hours × $200 = AUD $4,800
- **Total:** AUD $7,200

**Dolby Atmos Mix:**
- Labour: 5 days × $1,000 = AUD $5,000
- Studio: 40 hours × $400 = AUD $16,000
- **Total:** AUD $21,000

**Cost Increase:**
- Atmos vs Stereo: +425% cost
- Atmos vs 5.1: +191% cost

**When Worth It:**
- Netflix/Disney+ delivery (premium content)
- Theatrical release (immersive experience)
- High-budget productions ($500K+ budget)

---

## Home Atmos Playback

### Consumer Devices

**Soundbars (Entry Atmos):**
- Sonos Arc: AUD $1,499
- Samsung HW-Q990C: AUD $2,499
- Uses upward-firing drivers (reflects sound off ceiling)

**AVR + Speakers (Mid-Range):**
- Denon AVR-X3800H: AUD $2,299
- 5.1.4 speaker package: AUD $3,000-8,000
- **Total:** AUD $5,000-10,000

**High-End Home Theater:**
- AVR: Marantz AV10 (AUD $8,000)
- Speakers: 7.1.4 setup (AUD $15,000-40,000)
- **Total:** AUD $25,000-50,000+

**Headphones (Binaural Atmos):**
- Apple AirPods Max / Sony WH-1000XM5
- Atmos mix rendered to binaural 3D audio
- Surprisingly effective (no speakers needed)

---

## Quality Control (QC)

### Pre-Delivery Checklist

**Technical:**
- ✅ Loudness compliant (-27 LUFS for Netflix, ±2 LU tolerance)
- ✅ True peak <-2 dBTP (no clipping)
- ✅ ADM metadata correct (bed channels + objects)
- ✅ Sample rate 48 kHz, bit depth 24-bit
- ✅ File format BWF (.wav)

**Creative:**
- ✅ Dialogue clear in all downmixes (Atmos, 5.1, stereo)
- ✅ Height channels used effectively (not gimmicky)
- ✅ Objects positioned accurately (matches picture)
- ✅ Music/effects balance preserved in downmix

**Listening Tests:**
- ✅ Full Atmos system (7.1.4 or better)
- ✅ 5.1 downmix (verify fold-down)
- ✅ Stereo downmix (most critical, most viewers)
- ✅ Headphones (binaural check)

---

## Future: Atmos for Live Sports

**Emerging Use Case:**
- Sky Sports (UK) testing live Atmos for Premier League
- Immersive crowd (surrounds viewer)
- Commentary in center channel (clear, focused)

**Challenges:**
- Real-time rendering (no time for post-production)
- Object count (limited to ~20 objects for live)
- Complexity (requires skilled live mixer)

**Australia Status:**
- Fox Sports: Testing (not yet deployed)
- Kayo: Infrastructure capable, awaiting content

**Prediction:**
- 2027-2028: Atmos standard for premium sports (Grand Finals)

---

## Related Knowledge Files
- `sound-mixing-broadcast.md` - Traditional 5.1/stereo mixing
- `netflix-technical-specs.md` - Netflix Atmos delivery requirements
- `dialogue-editing-standards.md` - Dialogue preparation for Atmos
- `multi-camera-sports-broadcast.md` - Live sports audio (future Atmos)
