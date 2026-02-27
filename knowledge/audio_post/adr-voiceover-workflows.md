# ADR & Voiceover Workflows for Broadcast
## Quick Reference
| Service | Studio Rate (AUD) | Talent Rate (AUD) | Timeline |
|---------|-------------------|-------------------|----------|
| ADR session | $150-300/hour | $400-1,000/4hrs | 3-4 hours per 10 lines |
| Voiceover (commercial) | $200-400/hour | $500-2,000/spot | 1-2 hours |
| Narration (documentary) | $150-250/hour | $1,000-3,000/programme | 4-8 hours |
| Podcast VO | $100-150/hour | $300-800/episode | 2-3 hours |

## Use this knowledge when:
- Replacing unusable location dialogue (ADR)
- Recording narration for documentaries
- Commercial voiceover production
- Audiobook/podcast content creation

## DON'T use this knowledge when:
- Live voiceover (different workflow, booth at event)
- AI voice synthesis (emerging tech, different process)
- Singing/music performance (music recording workflow)

---

## ADR (Automated Dialogue Replacement)

### When ADR is Necessary

**Technical Issues:**
- Excessive background noise (traffic, aircraft, construction)
- Wireless transmitter dropouts/interference
- Wind noise (outdoor scenes, unusable boom audio)
- Equipment failure (recorder malfunction, cable issues)

**Creative Issues:**
- Director wants different performance/line reading
- Script changes after filming (legal, creative reasons)
- Overlapping dialogue needs separation
- Off-camera lines need clarity improvement

**Cost-Benefit:**
- ADR session: AUD $1,000-2,000
- Re-shoot scene: AUD $10,000-50,000+
- **ADR almost always cheaper than re-shooting**

---

### ADR Pre-Production

#### Creating ADR Cue Sheet

**Information Required:**
1. **Scene/Shot Number:** "Scene 12, Shot 3A"
2. **Timecode In/Out:** 01:05:23:10 to 01:05:27:18
3. **Character Name:** "SARAH"
4. **Line to Replace:** "I can't believe you said that"
5. **Context:** "Angry, overlaps John's line, off-camera"
6. **Reason:** "Traffic noise, unusable location audio"

**Format (Excel/Google Sheets):**
```
| Cue # | Scene | TC In | TC Out | Character | Line | Context | Notes |
|-------|-------|-------|--------|-----------|------|---------|-------|
| 001 | 12-3A | 01:05:23:10 | 01:05:27:18 | SARAH | I can't believe... | Angry, OC | Traffic noise |
```

**Export for Studio:**
- PDF (talent reference)
- AAF/OMF (for ProTools session)
- Video file with timecode burn-in

---

#### Preparing Playback Video

**3-Beep Sync Method:**
**Pattern:**
```
[BEEP]....[BEEP]....[BEEP]....[LINE STARTS]
   1 sec    1 sec    1 sec
```

**Why 3-Beep:**
- Gives talent rhythm to anticipate line timing
- Matches muscle memory (feels natural)
- Industry standard (all talent familiar with pattern)

**Alternatives:**
- **Streamers:** Visual countdown bar (used in music scoring)
- **Free timing:** Talent watches picture, speaks when ready (less precise)
- **Loop mode:** Continuous playback, talent performs until satisfied

**Video Specs:**
- **Resolution:** 1920×1080 (talent needs clear picture)
- **Timecode:** Burned in (visible on screen)
- **Audio:** Original line + beeps on separate tracks
  - Track 1-2: Production audio (with original line)
  - Track 3-4: Beep track

---

### ADR Recording Session

#### Studio Setup

**Booth Requirements:**
- **Noise Floor:** NC-15 or better (near-silent)
- **Treatment:** Acoustically dead (minimal reflections)
  - ADR should match location audio character (add reverb in post)
  - Over-treated booth easier to add reverb than remove it

**Microphone Selection:**
**Goal:** Match location mic character

**If location was:**
- **Boom mic (Schoeps, Sennheiser MKH-416):** Use similar condenser
  - Studio choice: Neumann U87, AKG C414, Schoeps CMC6
- **Lav mic (Sanken COS-11, DPA 4060):** Use small-diaphragm condenser
  - Studio choice: DPA 4011, Schoeps MK4

**If unknown:**
- Default: Neumann U87 (versatile, industry standard)
- Adjust EQ in post to match location audio

**Mic Position:**
- **Distance:** 30-60 cm from talent
- **Height:** Mouth level (avoid looking up/down)
- **Angle:** Slight off-axis (reduce plosives)

**Headphone Mix:**
- Talent hears:
  - Original line (their performance reference)
  - Beep track (timing cue)
  - Their own voice (low level, for monitoring)

**Recording Format:**
- **Bit depth:** 24-bit (minimum)
- **Sample rate:** 48 kHz (broadcast standard)
- **File format:** WAV (uncompressed, best quality)

---

#### Directing ADR Session

**Session Flow:**

**1. Warm-Up (10-15 minutes)**
- Talent watches scene for context
- Practice a few lines (no recording)
- Adjust headphone mix, mic position

**2. Line-by-Line Recording**
For each cue:
- **Playback:** Show original line + picture
- **Record:** 3-5 takes per line
- **Feedback:** Director gives notes ("faster," "more anger," "match timing")
- **Move on:** Don't over-record (diminishing returns after 5 takes)

**3. Wild Lines (Additional Material)**
- Off-screen reactions ("Hey!" "What?!" etc.)
- Breathing, sighs, grunts
- Background loop group dialogue (crowd walla)

**Typical Session:**
- 10-15 lines: 3-4 hours
- 30-50 lines: Full day (8 hours)

**Direction Tips:**
- **Match performance energy:** Show original take, not just line reading
- **Sync is critical:** Timing more important than perfect performance
- **Avoid "ADR voice":** Natural delivery, not overly clear/projected

---

#### Common ADR Challenges

**1. Lip Sync Accuracy**
**Problem:** Talent's timing doesn't match on-screen mouth movement

**Solution:**
- Visual cue: Highlight specific word to hit ("You SAID that")
- Slow down playback (watch in slow-mo, identify exact frame)
- Multiple takes, select best sync in post

**Acceptable Tolerance:**
- **Tight sync:** ±1 frame (on-camera close-ups)
- **Loose sync:** ±2-3 frames (wide shots, off-camera)
- **No sync needed:** Voice-only (phone calls, narration)

**2. Performance Matching**
**Problem:** ADR sounds "flat" compared to location performance

**Solution:**
- Play original audio repeatedly (talent absorbs emotion)
- Recreate physical action (if running in scene, have talent move in booth)
- Record in character (stay in role between takes)

**3. Acoustic Matching**
**Problem:** ADR sounds "too clean" vs location audio

**Solution (Post-Production):**
- Add room tone from location
- Apply reverb matching location acoustics
- EQ to match location mic character
- Add subtle noise (make ADR blend, not stand out)

---

## Voiceover (VO) Production

### Commercial VO Workflow

**Pre-Production:**
1. **Script:** Finalized copy (30-60 seconds typical)
2. **Casting:** Select voice talent (demos, auditions)
3. **Book studio:** 1-2 hour session

**Session:**
- **Warm-up:** Talent reads script, gets familiar
- **Record takes:** 5-10 full reads
- **Variations:** Different pacing, energy, emphasis
- **Pickups:** Re-record specific phrases

**Deliverables:**
- Raw takes (all recordings)
- Comped take (best phrases from each take combined)
- Processed (EQ, compression, de-essed)

**Timeline:**
- 30-second spot: 1-2 hours
- 60-second spot: 2-3 hours

---

### Documentary Narration Workflow

**Unique Challenges:**
- Long-form content (30-60 minutes narration)
- Requires stamina (voice fatigue over hours)
- Timing less critical (narration between scenes, not sync)

**Session Structure:**
**Breaks are Critical:**
- 45 minutes recording → 15-minute break
- Prevent voice fatigue, maintain quality
- Total: 4-8 hours for full documentary

**Script Preparation:**
- Print script (large font, easy to read)
- Highlight difficult words (pronunciation notes)
- Mark breaths, pauses

**Tone/Style:**
- **Observational:** Neutral, David Attenborough-style
- **Intimate:** Warm, conversational (podcast style)
- **Authoritative:** News-style, serious

**Direction:**
- Pace: Slow enough for clarity, fast enough for engagement
- Breaths: Natural breathing, don't remove all breaths (sounds robotic)
- Emphasis: Key words/phrases highlighted

**Cost (Australia):**
- Narrator talent: AUD $1,000-3,000 per programme
- Studio + engineer: AUD $150-250/hour × 6 hours = $900-1,500
- **Total:** AUD $2,000-5,000 per documentary

---

### Voice Talent Rates (Australia)

#### Union Rates (MEAA)

**Commercial VO (30-60 second spot):**
- **Local market (single city):** AUD $500-800
- **National campaign:** AUD $1,500-3,000
- **Usage buyout (all media, perpetuity):** AUD $5,000-10,000+

**Corporate/Industrial:**
- **Training video:** AUD $400-800
- **Website explainer:** AUD $300-600

**Broadcast Narration:**
- **Documentary (1 hour):** AUD $1,000-3,000
- **Series (10 episodes):** AUD $8,000-20,000

#### Non-Union (Freelance)

**Lower rates, more flexible:**
- Commercial VO: AUD $300-800
- Corporate: AUD $200-500
- Podcast: AUD $300-800 per episode

**Platforms:**
- Bodalgo (international voice marketplace)
- Voices.com
- Voice123
- Local: Freelance voice artists (direct booking)

---

## Technical Specifications

### Recording Settings

**Broadcast Standard:**
- **Sample Rate:** 48 kHz
- **Bit Depth:** 24-bit
- **File Format:** WAV (uncompressed)

**Why Not MP3:**
- MP3 is lossy (quality degradation)
- Broadcast requires uncompressed audio
- MP3 only for web distribution, never archival/master

---

### Processing Chain (Post-Recording)

**Step 1: Editing**
- Remove breaths (if excessive)
- Remove mouth clicks, pops
- Trim silence (top and tail)

**Step 2: EQ**
- High-pass filter: 80-100 Hz (remove rumble)
- Presence boost: 3-5 kHz (+2-4 dB, clarity)
- De-ess: 6-8 kHz (tame harsh "S" sounds)

**Step 3: Compression**
- Ratio: 3:1 to 4:1
- Threshold: 3-6 dB gain reduction
- Attack: 5-10 ms
- Release: 50-100 ms

**Step 4: Limiting**
- Peak limiter: -1 dBFS (prevent clipping)
- Ensure loudness compliance (-23 LUFS for broadcast)

**Tools:**
- iZotope RX (editing, de-noise)
- FabFilter Pro-Q 3 (EQ)
- FabFilter Pro-C 2 (compression)
- Waves L2 (limiting)

---

## Home Studio VO (Remote Recording)

### Talent Records at Home

**Advantages:**
- Lower cost (no studio rental)
- Convenient (no travel)
- Talent comfort (own environment)

**Requirements for Quality:**

**Acoustic Treatment:**
- **Minimum:** Closet full of clothes (dampens reflections)
- **Better:** Purpose-built VO booth or treated room
- **Best:** Professional home studio (bass traps, absorption panels)

**Equipment:**
**Microphone:**
- Entry: Audio-Technica AT2020 (AUD $150)
- Mid: Rode NT1-A (AUD $300)
- Pro: Neumann TLM 103 (AUD $1,500)

**Interface:**
- Focusrite Scarlett 2i2 (AUD $250)
- Universal Audio Apollo Twin (AUD $1,200, premium)

**Headphones:**
- Closed-back: Audio-Technica ATH-M50x (AUD $200)

**Software:**
- Audacity (free, basic)
- Adobe Audition (AUD $30/month)
- ProTools (industry standard, AUD $40/month)

**Recording Settings:**
- 24-bit/48kHz WAV
- Gain staging: Peaks at -12 to -6 dBFS (leaves headroom)

**Delivery:**
- Upload to cloud (Dropbox, Google Drive)
- Include raw takes + comped/edited version

---

### Source-Connect (Remote Directed Sessions)

**What It Is:**
- Software enabling real-time, high-quality audio streaming
- Director in Studio A, Talent in Studio B (or home studio)
- Sounds like they're in same room (low latency, broadcast quality)

**How It Works:**
- Talent records locally (24-bit/48kHz WAV)
- Compressed stream sent to director (for monitoring/direction)
- After session: Upload full-quality WAV files

**Cost:**
- Source-Connect Standard: Free (compressed audio)
- Source-Connect Pro: USD $50/month (uncompressed, higher quality)

**Use Case:**
- International talent (Australia director, USA talent)
- COVID-era remote recording (became industry standard)
- Reduces travel costs

---

## Quality Control

### Pre-Delivery Checklist

**Audio Quality:**
- ✅ No clipping (peaks below -1 dBFS)
- ✅ Consistent levels (all takes similar loudness)
- ✅ No background noise (silent booth, clean recording)
- ✅ De-essed (no harsh sibilance)
- ✅ Broadcast loudness compliant (-23 LUFS)

**File Delivery:**
- ✅ Correct format (24-bit/48kHz WAV)
- ✅ Properly labeled ("ProjectName_VO_Character_v01.wav")
- ✅ Embedded metadata (BWF timecode if sync required)

**Sync (ADR only):**
- ✅ Lip sync accurate (±2 frames max)
- ✅ Matches picture edit (conformed to final cut)

---

## Related Knowledge Files
- `dialogue-editing-standards.md` - Post-production dialogue workflow
- `sound-mixing-broadcast.md` - Final mix integration
- `netflix-technical-specs.md` - Streaming delivery requirements
- `documentary-production-standards.md` - Narration-heavy content
