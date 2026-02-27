# Dialogue Editing Standards for Broadcast
## Quick Reference
| Deliverable | Standard | Tool | Typical Timeline |
|-------------|----------|------|------------------|
| Dialogue cleanup | -23 LUFS (broadcast) | iZotope RX, Cedar DNS | 1-2 days per hour |
| ADR recording | 24-bit/48kHz WAV | ProTools, Nuendo | 3-4 hours per 10 lines |
| Noise reduction | -60dB noise floor | Spectral repair | 30 min per minute |
| Lip sync accuracy | ±2 frames max | Manual alignment | Critical for drama |

## Use this knowledge when:
- Post-production dialogue cleanup for broadcast delivery
- Planning ADR sessions for unusable location audio
- Noise reduction for documentary/reality content
- Ensuring broadcast loudness compliance (-23 LUFS EBU R128)

## DON'T use this knowledge when:
- Live broadcast (no post-production time available)
- Podcast/web content (different loudness standards)
- Music production (different workflow entirely)

---

## Broadcast Loudness Standards

### EBU R128 (European/Global Standard)
**Target Levels:**
- **Programme Loudness:** -23 LUFS ±0.5 LU
- **Maximum True Peak:** -1 dBTP
- **Loudness Range:** Typically 5-15 LU (varies by genre)

**Measurement:**
- Integrated loudness over entire programme
- Short-term loudness (3-second window)
- Momentary loudness (400ms window)

**Tools:**
- iZotope Insight 2 (loudness metering)
- Waves WLM Plus (broadcast loudness)
- Nugen VisLM (visual loudness meter)
- TC Electronic Clarity M (hardware meter)

### ATSC A/85 (USA Standard)
**Target:** -24 LKFS (equivalent to -24 LUFS)
**Maximum True Peak:** -2 dBTP (more conservative than EBU)

### ABC Australia Specific
**Delivery Requirement:**
- -24 LKFS ±2 LU (aligned with ATSC)
- True peak never exceeds -2 dBTP
- Dialogue intelligibility priority over loudness

---

## Dialogue Cleanup Workflow

### Step 1: Assembly Edit
**Goal:** Compile all usable dialogue takes

**Process:**
1. Import all location audio (BWF/WAV files from recorder)
2. Sync to picture using timecode or waveform matching
3. Select best takes (circle takes from script notes)
4. Build dialogue assembly (checkerboard A/B tracks)

**ProTools Setup:**
- Track 1-2: Boom mic (primary dialogue)
- Track 3-4: Lav mic A (talent 1 backup)
- Track 5-6: Lav mic B (talent 2 backup)
- Track 7-8: Ambience/room tone

**Timeline:** 4-8 hours per hour of finished content

---

### Step 2: Noise Reduction

**Common Location Audio Issues:**
- Traffic noise (cars, planes, helicopters)
- HVAC/air conditioning hum (50Hz/60Hz + harmonics)
- Electrical buzz (lighting fixtures, power supplies)
- Wind noise (low-frequency rumble)
- Handling noise (cable rustling, clothing)

**iZotope RX Tools:**

**1. Spectral De-noise:**
- Learn noise profile from clean room tone section
- Apply 6-12 dB reduction (don't over-process)
- Preserve dialogue intelligibility (artifacts worse than mild noise)

**2. De-hum:**
- Target 50Hz (Europe/Australia) or 60Hz (USA) mains hum
- Remove up to 8 harmonics (100Hz, 150Hz, 200Hz...)
- Adaptive mode for varying hum levels

**3. De-click/De-crackle:**
- Remove mouth clicks (tongue/lips)
- Reduce clothing rustle
- Fix digital glitches from wireless transmitters

**4. Dialogue Isolate (AI-powered):**
- Separate dialogue from background noise
- Excellent for documentary/reality (uncontrolled environments)
- Can sound unnatural if over-used (use sparingly)

**Cedar DNS (Hardware/Plugin):**
- Real-time noise suppression
- Used in high-end post facilities (Park Road Post, Soundfirm)
- Cost: AUD $3,000-15,000 (hardware) or $600/year (plugin)

**Best Practice:**
- Always keep original audio (non-destructive editing)
- A/B compare before/after (ensure natural sound)
- Target -60dB noise floor during silence
- Dialogue should sound "clean" not "processed"

---

### Step 3: EQ & Dynamics

**Dialogue EQ:**
**High-Pass Filter (HPF):**
- 80-100 Hz (remove low-frequency rumble, wind)
- 12 dB/octave slope (gradual, natural)

**Presence Boost:**
- 2-4 kHz (+2 to +4 dB, broad Q)
- Enhances intelligibility (consonants, clarity)
- Critical for broadcast (viewers often watch on poor TV speakers)

**De-essing:**
- 6-8 kHz (reduce harsh "S" sounds)
- Threshold-based (only process sibilant peaks)
- Tools: FabFilter Pro-DS, Waves De-Esser

**Compression:**
**Goal:** Even dialogue levels (consistent loudness)

**Settings (Starting Point):**
- **Ratio:** 3:1 to 4:1
- **Threshold:** Adjust so gain reduction 3-6 dB on loud words
- **Attack:** 5-10 ms (fast enough to catch peaks)
- **Release:** 50-100 ms (natural decay)
- **Makeup Gain:** Compensate for gain reduction

**Tools:**
- Waves Renaissance Compressor (broadcast standard)
- FabFilter Pro-C 2 (visual feedback, precision)
- Universal Audio 1176 (emulation, character)

---

### Step 4: ADR (Automated Dialogue Replacement)

**When ADR Needed:**
- Location audio unusable (excessive noise, distortion)
- Performance issue (director wants different read)
- Script change after filming
- Legal issue (product name, defamation)

**ADR Workflow:**

**Pre-Session:**
1. **Create ADR cue sheet:**
   - Scene/shot number
   - Timecode in/out
   - Line of dialogue to replace
   - Context notes (emotion, off-screen, overlapping)

2. **Prepare playback:**
   - Export video with 3-beep sync tone
   - Beep pattern: beep... beep... beep... [LINE]
   - Gives talent rhythm to match timing

**Recording Session (3-4 hours typical):**
**Studio Setup:**
- Booth: Sound-isolated (NC-15 or better)
- Mic: Large diaphragm condenser (Neumann U87, AKG C414)
  - Match location mic character if possible
- Monitoring: Talent hears original line + beeps in headphones
- Recording: 24-bit/48kHz WAV (broadcast standard)

**Directing:**
- Play original line (talent matches performance)
- Record 3-5 takes per line (select best later)
- Match energy, pacing, emotion of original
- Avoid "ADR voice" (overly clear, unnatural)

**Post-Session:**
- Select best takes (circle takes)
- Sync to picture (align to original dialogue timing)
- EQ/process to match location audio character
- Add room tone (make ADR blend with production audio)

**Cost (Australia):**
- ADR studio: AUD $150-300/hour
- Voice talent: AUD $400-1,000/session (4 hours)
- **Total:** ~AUD $1,000-2,000 per ADR session

---

### Step 5: Dialogue Conforming

**Goal:** Ensure dialogue edit matches final picture cut

**Problem:**
- Picture editor makes changes AFTER dialogue edit starts
- Shots reordered, trimmed, extended
- Dialogue editor must update audio to match new picture

**Conform Process (ProTools):**
1. **Receive new AAF/OMF from picture department**
   - Contains updated edit decision list (EDL)
   - Includes handles (extra frames for adjustments)

2. **Import into existing session**
   - ProTools detects changes
   - Auto-conform where possible (moved shots, trimmed regions)

3. **Manual fixes:**
   - New shots (pull audio from dailies)
   - Extended scenes (fill with room tone)
   - Deleted scenes (mute/remove audio)

**Timeline:** 1-2 hours per conform (if minor changes)

---

## Room Tone / Ambience Matching

### Why Room Tone Matters
**Problem:**
- ADR recorded in silent studio
- Location audio has natural room ambience
- ADR sounds "dead" or "separate" without matching ambience

**Solution: Add Room Tone**
- Record 2-3 minutes room tone on location (mandatory)
- Layer under ADR to match location acoustics
- EQ to match perspective (close mic vs distant)

### Recording Room Tone on Set
**When:** After wrapping each location
**Duration:** 2-3 minutes minimum
**Process:**
1. Call for "room tone" / "wild track"
2. Everyone silent (no movement, talking, phones)
3. Record continuous ambience
4. Label: "Scene 5 - Kitchen - Room Tone"

**What You're Capturing:**
- HVAC/air conditioning hum
- Distant traffic
- Building creaks, settling sounds
- Electrical hum from lights/appliances
- Outdoor: Birds, wind, distant activity

---

## Dialogue Premix

**Goal:** Create dialogue stem for final mix

**Premix Process:**
1. **Group similar tracks:**
   - Dialogue A (boom mic)
   - Dialogue B (lav mics)
   - ADR
   - Voiceover/narration

2. **Balance levels:**
   - All dialogue ~-18 dBFS average (leaves headroom for mix)
   - Consistent voice-to-voice balance

3. **Final polish:**
   - Automation (ride levels for problem spots)
   - Crossfades (smooth transitions between shots)
   - Remove breaths/clicks (final pass)

4. **Export dialogue stem:**
   - Stereo or 5.1 (depending on delivery format)
   - 24-bit/48kHz WAV
   - Embedded timecode
   - Labeled: "ProjectName_DialogueStem_v01.wav"

---

## Deliverables

### Broadcast Delivery (Australia)

**ABC/SBS Requirements:**
- **Format:** 24-bit/48kHz WAV or AAC (for file-based delivery)
- **Loudness:** -24 LKFS ±2 LU
- **Stems Required:**
  - Dialogue stem (full mix)
  - Music stem (isolated)
  - Effects stem (SFX, Foley)
  - M&E (Music & Effects, no dialogue for international sales)

**Commercial Networks (Seven/Nine/Ten):**
- Similar to ABC (EBU R128 compliant)
- May accept layback to tape (rare, legacy workflows)

**Streaming (Netflix, Amazon, Disney+):**
- **Dolby Atmos:** Preferred for high-end content
- **5.1 Surround:** Minimum requirement
- **Stereo:** Required as fallback
- **Loudness:** -27 LUFS (Netflix), -24 LUFS (Amazon/Disney+)

---

## Common Dialogue Issues & Fixes

### Plosives (P, B, T sounds cause mic "pops")
**Fix:**
- High-pass filter (remove sub-100 Hz energy)
- Manual volume automation (duck plosive peaks)
- Spectral repair (remove plosive "thump" visually)

### Sibilance (Harsh "S" sounds)
**Fix:**
- De-esser (frequency-specific compression at 6-8 kHz)
- Manual EQ dip (notch at sibilant frequency)
- Multi-band compression (tame high-frequency peaks)

### Inconsistent Levels (Some words loud, others quiet)
**Fix:**
- Compression (3:1 ratio, moderate threshold)
- Clip gain (adjust individual word/syllable levels)
- Dialogue leveler plugin (iZotope Nectar, Waves Vocal Rider)

### Phase Issues (Hollow, thin sound when boom + lav combined)
**Fix:**
- Delay one track to align phase (1-5ms typically)
- Use phase correlation meter (aim for +0.5 to +1.0)
- If unfixable: Use only one mic (boom preferred)

### Reverb/Room Reflections (Boomy, echoey dialogue)
**Fix:**
- EQ (cut 200-400 Hz, reduce boominess)
- De-reverb (iZotope RX, SPL De-Verb)
- Accept minor reverb (better than over-processed)

---

## Timeline & Budgeting

### Dialogue Edit Timeline (1-hour finished programme)
- **Assembly edit:** 4-8 hours
- **Noise reduction:** 2-4 hours
- **EQ/compression:** 2-3 hours
- **ADR (if needed):** 4-8 hours (recording + editing)
- **Conform (picture changes):** 1-2 hours per round
- **Premix:** 2-3 hours

**Total:** 15-30 hours per hour of finished content

### Budget (Australia, Professional Rates)
**Dialogue Editor:**
- **Freelance:** AUD $50-80/hour
- **Full day (8-10 hours):** AUD $500-800

**ADR Studio + Engineer:**
- **Studio rental:** AUD $150-300/hour
- **4-hour session:** AUD $600-1,200

**Total Dialogue Post (1-hour drama):**
- Labour: 20 hours × $60 = AUD $1,200
- ADR session: AUD $1,000
- **Total:** AUD $2,000-3,000

---

## Related Knowledge Files
- `sound-mixing-broadcast.md` - Final mix standards
- `adr-voiceover-workflows.md` - ADR session best practices
- `dolby-atmos-specifications.md` - Immersive audio delivery
- `netflix-technical-specs.md` - Streaming platform requirements
