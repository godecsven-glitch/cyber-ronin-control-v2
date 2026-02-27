# Sound Mixing for Broadcast Delivery
## Quick Reference
| Format | Loudness Target | True Peak | Dynamic Range | Delivery |
|--------|-----------------|-----------|---------------|----------|
| EBU R128 (Europe/AU) | -23 LUFS ±0.5 LU | -1 dBTP | 5-15 LU | WAV/MXF |
| ATSC A/85 (USA) | -24 LKFS ±2 LU | -2 dBTP | Similar | WAV/MXF |
| Netflix | -27 LUFS ±2 LU | -2 dBTP | Wide (cinematic) | Dolby Atmos + 5.1 + Stereo |
| Amazon Prime | -24 LUFS ±2 LU | -2 dBTP | Wide | 5.1 + Stereo |

## Use this knowledge when:
- Final mixing for broadcast delivery (TV, streaming)
- Ensuring loudness compliance (EBU R128, ATSC A/85)
- Creating deliverable stems (dialogue, music, effects, M&E)
- Theatrical-to-broadcast adaptation (cinema mix → TV mix)

## DON'T use this knowledge when:
- Music mixing (different standards, no loudness limits)
- Live broadcast mixing (real-time workflow, separate knowledge)
- Radio production (different loudness targets)

---

## Broadcast Loudness Standards

### EBU R128 (European Broadcasting Union)

**Adopted by:**
- ABC Australia
- BBC (UK)
- ARD/ZDF (Germany)
- Most European/international broadcasters

**Target Levels:**
- **Programme Loudness:** -23 LUFS ±0.5 LU
- **Maximum True Peak:** -1 dBTP
- **Loudness Range (LRA):** No strict limit (typically 5-15 LU)

**Measurement:**
- Integrated loudness (entire programme)
- Measured using ITU-R BS.1770-4 algorithm

**Why -23 LUFS:**
- Prevents "loudness war" (all content same perceived volume)
- Viewer doesn't adjust volume between programmes
- Consistent experience across all channels

---

### ATSC A/85 (USA Standard)

**Target:** -24 LKFS ±2 LU
**Maximum True Peak:** -2 dBTP (more conservative than EBU)

**LKFS vs LUFS:**
- Same measurement algorithm (ITU-R BS.1770)
- LKFS = American term, LUFS = international term
- -24 LKFS = -24 LUFS (identical)

---

### Streaming Platform Standards

**Netflix:**
- **Loudness:** -27 LUFS ±2 LU (quieter than broadcast)
- **Rationale:** Preserve dynamic range (cinematic experience)
- **Delivery:** Dolby Atmos + 5.1 + Stereo (all versions required)

**Amazon Prime:**
- **Loudness:** -24 LUFS ±2 LU
- **Delivery:** 5.1 + Stereo

**Disney+:**
- **Loudness:** -24 LUFS ±2 LU
- **Delivery:** Dolby Atmos (premium), 5.1, Stereo

---

## Mix Workflow

### Stage 1: Pre-Mix (Dialogue, Music, Effects)

**Goal:** Prepare stems for final mix

**Dialogue Premix:**
- Balance all dialogue tracks
- EQ for clarity (presence boost 2-4 kHz)
- Compression (consistent levels)
- De-essing (tame harsh "S" sounds)
- Room tone/ambience matching
- **Export:** Dialogue stem (-18 dBFS average)

**Music Premix:**
- Balance score, source music (music in scene)
- EQ to fit mix (reduce low-end if dialogue-heavy scene)
- Ducking (music quieter during dialogue)
- **Export:** Music stem (-18 dBFS average)

**Effects Premix (SFX + Foley):**
- Layer sound effects (doors, footsteps, ambience)
- Foley (created sound effects, recorded in studio)
- Sync to picture
- **Export:** Effects stem (-18 dBFS average)

**Stem Levels:**
- All stems ~-18 dBFS average
- Leaves 18 dB headroom for final mix
- Prevents clipping when combined

---

### Stage 2: Final Mix

**Mix Environment:**
- Calibrated monitoring (85 dB SPL reference level)
- Treated room (accurate frequency response)
- Reference monitors (Genelec, PMC, Focal)

**Mix Order:**

**1. Dialogue Foundation (Highest Priority)**
- Dialogue is king in broadcast (clarity > everything)
- Set dialogue at comfortable level
- Ensure every word intelligible

**2. Music (Supports Dialogue)**
- Music fills gaps between dialogue
- Duck under dialogue (3-6 dB reduction typical)
- Avoid masking dialogue frequencies (EQ cuts at 1-4 kHz)

**3. Effects (Add Realism)**
- Subtle effects (room tone, ambience, distant sounds)
- Prominent effects (explosions, car crashes) compete with music
- Balance: Loud enough to feel, quiet enough to not distract

**Typical Balance (Dialogue-Heavy Content):**
- Dialogue: 0 dB (reference level)
- Music: -6 to -12 dB (under dialogue)
- Subtle SFX: -12 to -18 dB (ambience, background)
- Loud SFX: -3 to +3 dB (explosions, impacts)

---

### Stage 3: Loudness Compliance

**Measurement Tools:**
- iZotope Insight 2 (visual loudness metering)
- Waves WLM Plus (broadcast loudness meter)
- Nugen VisLM (loudness visualization)
- TC Electronic Clarity M (hardware meter)

**Workflow:**

**1. Measure Integrated Loudness:**
- Play entire programme from start to finish
- Meter shows integrated loudness (e.g., -25.3 LUFS)

**2. Adjust to Target:**
- **If too loud (e.g., -20 LUFS):** Reduce master fader OR use limiter
- **If too quiet (e.g., -27 LUFS):** Increase master fader OR compress

**3. Use Loudness Normalization Plugin:**
**Tools:**
- iZotope RX Loudness Control (automatic compliance)
- Nugen VisLM (real-time adjustment)

**Settings (EBU R128 example):**
- Target: -23 LUFS
- True Peak: -1 dBTP
- Algorithm: ITU-R BS.1770-4

**Result:**
- Plugin adjusts gain to hit target
- Applies limiting to prevent peaks > -1 dBTP

**Final Check:**
- Measure again (verify compliance)
- Export final master

---

## Surround Sound Mixing (5.1)

### Channel Layout

**5.1 Configuration:**
- **L (Left):** Front left speaker
- **R (Right):** Front right speaker
- **C (Center):** Dialogue speaker (most important)
- **LFE (Low-Frequency Effects):** Subwoofer (bass <120 Hz)
- **Ls (Left Surround):** Rear left speaker
- **Rs (Right Surround):** Rear right speaker

**Mix Philosophy:**

**Center Channel:**
- ALL dialogue routed to center
- Anchors dialogue to screen (important for off-axis viewing)
- 90% of dialogue energy in center

**Left/Right (L/R):**
- Music (stereo spread)
- Ambient effects (environmental sounds)
- Off-screen sounds (cars passing, distant voices)

**Surrounds (Ls/Rs):**
- Immersive ambience (forest sounds, city noise)
- Rear action (character walks behind camera)
- **Avoid:** Hard-panned effects (disorienting for viewer)

**LFE (Subwoofer):**
- Explosions, rumble, deep impacts
- **Not** for music bass (music bass goes to L/R)
- Only discrete low-frequency effects <120 Hz

---

### Downmix Compatibility (5.1 → Stereo)

**Problem:**
- Not all viewers have 5.1 systems
- Broadcasters deliver stereo + 5.1 versions
- Must ensure 5.1 mix translates well to stereo

**Downmix Process:**
- Center → Both L/R (dialogue in both speakers)
- L/R → L/R (unchanged)
- Surrounds → L/R (reduced level, -3 dB typical)
- LFE → L/R (reduced, or omitted)

**Check Downmix:**
- Listen to stereo fold-down
- Ensure dialogue still clear
- Music balance preserved

**Tools:**
- Avid ProTools (built-in downmix monitoring)
- Dolby Media Encoder (creates stereo from 5.1)

---

## Deliverables & Stems

### What Broadcasters Need

**1. Final Mix (Full Mix)**
- All elements combined (dialogue + music + effects)
- Stereo or 5.1 (depending on contract)
- Loudness compliant

**2. Dialogue Stem (Dx)**
- Only dialogue + ADR
- Used for dubbed versions (replace dialogue, keep music/effects)

**3. Music Stem (Mx)**
- Only music (score + source music)
- Used for trailers, international versioning

**4. Effects Stem (Fx)**
- Only sound effects + Foley
- Includes ambience, hard effects

**5. M&E (Music & Effects, NO Dialogue)**
- Music + Effects combined
- Critical for international sales (foreign dubbing)
- Dialogue replaced in local language, M&E stays

**File Specs (Australia Broadcast):**
- **Format:** 24-bit/48kHz WAV or MXF (OP1a)
- **Naming:** ProjectName_FinalMix_Stereo_v01.wav
- **Metadata:** Embedded timecode (BWF format)

---

### Streaming Deliverables (Netflix Example)

**Required Versions:**

**1. Dolby Atmos (Immersive Audio)**
- .atmos file (ADM BWF)
- 7.1.4 bed (floor + ceiling speakers)

**2. 5.1 Surround**
- 6-channel WAV or MXF
- Dolby Digital encoding (AC-3)

**3. Stereo**
- 2-channel WAV
- AAC encoding for streaming

**All versions must hit -27 LUFS ±2 LU**

---

## Mix Techniques

### Dialogue Clarity

**EQ (Presence Boost):**
- 2-4 kHz: +2 to +4 dB (consonant clarity)
- High-pass filter: 80-100 Hz (remove rumble)

**Compression:**
- Gentle compression (3:1 ratio)
- Evens out loud/quiet words
- Ensures dialogue audible over music/effects

**Ducking (Side-Chain Compression):**
- Music level automatically reduces when dialogue present
- Side-chain trigger: Dialogue track
- Compression on music track (3-6 dB reduction)

---

### Music Integration

**Scoring vs Source Music:**
- **Score:** Composed for film (Hans Zimmer, John Williams)
- **Source:** Music in scene (radio, concert, club)

**Score Mixing:**
- Spread across L/R (stereo width)
- Support emotion without overpowering dialogue
- Duck under dialogue

**Source Music:**
- Diegetic (characters hear it)
- Mix as if from source (TV speaker, distant radio)
- Apply EQ (muffled if distant, full if foreground)

---

### Sound Effects Design

**Layers:**
- **Ambience:** Constant background (city traffic, forest birds)
- **Foley:** Sync footsteps, clothing rustle, prop handling
- **Hard Effects:** Doors, car engines, gunshots

**Perspective:**
- Close sounds: Full frequency, loud
- Distant sounds: EQ (reduce highs), quieter

**Impact:**
- Explosions, crashes: Use LFE for rumble
- Gunshots: Sharp transient (percussive)

---

## Common Mix Issues & Fixes

### Dialogue Buried Under Music
**Fix:**
- Reduce music level (-3 to -6 dB)
- EQ music (cut 1-4 kHz, make space for dialogue)
- Duck music automatically (side-chain compression)

### Harsh Sibilance ("S" sounds too loud)
**Fix:**
- De-esser on dialogue track
- Target 6-8 kHz
- 3-6 dB reduction on sibilant peaks

### Inconsistent Loudness Between Scenes
**Fix:**
- Scene-by-scene loudness balancing
- Use automation (adjust levels per scene)
- Short-term loudness metering (ensure scene-to-scene consistency)

### Mix Sounds Great in Studio, Bad on TV
**Fix:**
- Reference on TV speakers (or similar small speakers)
- Reduce bass (TV speakers can't reproduce low frequencies)
- Boost clarity (presence boost for small speaker playback)

---

## Monitoring & Calibration

### Studio Calibration (85 dB SPL Reference)

**Why Calibrate:**
- Ensures consistent mixing environment
- Mixes translate to other playback systems

**Process:**
1. **Pink noise generator:** -20 dBFS pink noise
2. **SPL meter:** Measure at mix position
3. **Adjust monitors:** Each speaker reads 85 dB SPL (C-weighted, slow)
4. **Result:** Mix at consistent level

**Reference Level:**
- 85 dB SPL = professional broadcast standard
- Equivalent to -20 dBFS in digital system

---

### Alternate Listening (Mix Translation)

**Check mix on multiple systems:**

**1. Studio Monitors (Primary):**
- Genelec 8040, PMC TwoTwo, Focal Shape 65
- Accurate reference

**2. Small TV Speakers:**
- Simulates viewer experience
- Reveals if dialogue clear on poor speakers

**3. Laptop/Phone Speakers:**
- Worst-case scenario
- Dialogue must still be intelligible

**4. Headphones:**
- Check stereo imaging
- Ensure no phase issues

**5. Car Stereo:**
- Common listening environment
- Noisy (lots of ambient noise), test dialogue clarity

---

## Timeline & Budget

### Mix Timeline (1-hour programme)

**Dialogue Premix:** 1 day (8 hours)
**Music Premix:** 4-6 hours
**Effects Premix:** 6-8 hours
**Final Mix:** 1-2 days (16-20 hours)
**Revisions:** 4-8 hours

**Total:** 3-5 days for 1-hour drama/documentary

---

### Budget (Australia)

**Re-Recording Mixer (Final Mix Engineer):**
- Freelance: AUD $60-100/hour
- Day rate: AUD $600-1,000

**Mix Studio Rental:**
- Entry (stereo): AUD $80-150/hour
- Mid (5.1 capable): AUD $150-300/hour
- High-end (Dolby Atmos): AUD $300-600/hour

**Total (1-hour programme, stereo mix):**
- Labour: 3 days × $800 = AUD $2,400
- Studio: 24 hours × $150 = AUD $3,600
- **Total:** AUD $6,000-8,000

**5.1/Atmos Mix:**
- Add 30-50% cost (more complex)

---

## Related Knowledge Files
- `dialogue-editing-standards.md` - Dialogue prep for mix
- `dolby-atmos-specifications.md` - Immersive audio mixing
- `netflix-technical-specs.md` - Streaming delivery requirements
- `ebu-standards.md` - EBU R128 detailed specifications
