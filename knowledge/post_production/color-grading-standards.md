# Color Grading Standards for Broadcast
## Quick Reference
| Deliverable | Color Space | Bit Depth | LUT | Peak Luma |
|-------------|-------------|-----------|-----|-----------|
| Broadcast HD (Rec.709) | BT.709 | 10-bit minimum | Rec.709 | 100 IRE (235 in 8-bit) |
| HDR (HLG) | BT.2020 | 10-bit | HLG | 1000 nits |
| HDR (PQ/Dolby Vision) | BT.2020 | 10-bit | PQ (ST.2084) | 1000-4000 nits |
| Cinema (DCI-P3) | DCI-P3 | 12-bit | P3-D65 | 48 nits (14 fL) |

## Use this knowledge when:
- Final color correction for broadcast delivery
- HDR grading for streaming platforms (Netflix, Disney+)
- Ensuring consistent look across multi-camera productions
- Creating broadcast-legal masters (luma/chroma limits)

---

## Rec.709 (Standard Dynamic Range Broadcast)

### Color Space Specifications
**ITU-R BT.709:**
- Standard for HD television (1920×1080, 3840×2160)
- Color gamut: Smaller than cinema (P3) but adequate for broadcast
- Gamma: 2.4 (display) / transfer function BT.1886

**Legal Luma Range:**
- **Blacks:** 16 (8-bit) / 64 (10-bit)
- **Whites:** 235 (8-bit) / 940 (10-bit)
- **Super blacks/whites:** Illegal, clipped by broadcasters

**Practical Grading:**
- Skin tones: 55-70 IRE (natural Caucasian), 35-50 IRE (natural darker skin)
- Sky: 65-80 IRE (natural blue sky)
- Grass: 40-55 IRE (natural green grass)

### Tools:
- DaVinci Resolve (industry standard)
- Adobe Premiere Lumetri Color
- Final Cut Pro Color Board
- Baselight (high-end facilities)

**Timeline:**
- 1-hour programme: 8-16 hours grading (depending on complexity)

**Cost (Australia):**
- Freelance colorist: AUD $80-150/hour
- Grading suite: AUD $150-400/hour (includes colorist + room)

---

## HDR Grading (High Dynamic Range)

### HLG (Hybrid Log-Gamma)

**Used by:**
- BBC, NHK, ABC Australia (broadcast HDR standard)
- Backwards compatible with SDR displays

**Specs:**
- Color space: BT.2020 (wider gamut than Rec.709)
- Peak brightness: 1000 nits
- Bit depth: 10-bit minimum (12-bit preferred)

**Workflow:**
- Grade in HLG color space
- Monitor on HDR display (1000 nit peak brightness)
- Export: HLG transfer function embedded

---

### PQ / Dolby Vision (Streaming HDR)

**Used by:**
- Netflix, Disney+, Amazon Prime (streaming HDR)
- Cinema HDR (Dolby Vision theatrical)

**Specs:**
- Transfer function: PQ (Perceptual Quantizer, ST.2084)
- Peak brightness: 1000-4000 nits (content mastered for 1000 typically)
- Dolby Vision: Additional dynamic metadata (scene-by-scene optimization)

**Workflow:**
- Grade in DCI-P3 or BT.2020
- Apply PQ transfer function
- Dolby Vision: Generate metadata via Dolby hardware/software

**Deliverables:**
- SDR master (Rec.709 for non-HDR viewers)
- HDR master (PQ/HLG for HDR-capable devices)
- Platform auto-switches based on viewer device

---

## Broadcast Legal Limits

**Luma (Brightness):**
- Check waveform monitor (16-235 range, 8-bit)
- Clip values outside range (use "Broadcast Safe" limiter)

**Chroma (Color Saturation):**
- Check vectorscope (stay within color gamut boundaries)
- Reduce saturation on overly vibrant colors (reds, blues)

**Zebras (Overexposure Indicator):**
- Set zebras to 100 IRE (shows clipped whites)
- Reduce exposure or apply selective correction

**Tools:**
- Waveform Monitor (luma)
- Vectorscope (chroma)
- Histogram (overall distribution)

Related: `motion-graphics-broadcast.md` for broadcast safe colors

---

## Matching Multi-Camera Shoots

**Challenge:**
- 4-6 cameras on live production
- Different sensors, lenses, settings
- Must look identical in final edit

**Color Matching Workflow:**

**1. On-Set:**
- All cameras shoot same color space (Rec.709 or Log)
- Match white balance (5600K daylight, 3200K tungsten)
- Shoot color chart (X-Rite ColorChecker) at start

**2. Post-Production:**
- Primary correction: Balance all cameras to neutral
- Use color chart as reference (known values)
- Match skin tones across cameras
- Secondary correction: Creative grade

**3. Shot Matching:**
- Hero camera (Camera 1): Grade first
- Match other cameras to Camera 1 (copy grade, adjust)
- Use scopes to verify consistency

**Timeline:**
- 4-camera shoot: 4-6 hours color matching + grading

---

## LUTs (Look-Up Tables)

**What is a LUT:**
- Pre-made color transform (mathematical conversion)
- Applies specific "look" instantly

**Types:**

**Technical LUT:**
- Log to Rec.709 conversion (Sony S-Log3 → Rec.709)
- Essential for footage shot in log profiles

**Creative LUT:**
- Stylized look (film emulation, teal/orange, vintage)
- Applied after technical LUT

**Workflow:**
1. Apply technical LUT (log → Rec.709)
2. Primary correction (exposure, balance)
3. Apply creative LUT (optional, for specific look)
4. Secondary correction (fine-tuning)

**Sources:**
- Camera manufacturer (Sony, ARRI provide official LUTs)
- Third-party (RocketStock, FilmConvert)
- Custom (colorist creates for specific project)

---

## Deliverables

**Master Files:**
- Format: ProRes 422 HQ or 4444 (uncompressed quality)
- Color space: Rec.709 (SDR) or HLG/PQ (HDR)
- Bit depth: 10-bit minimum
- Resolution: 1920×1080 (HD) or 3840×2160 (4K)

**Grading Timeline:**
- 1-hour drama: 2-3 days (16-24 hours)
- Documentary: 1-2 days (simpler, less stylization)
- Commercial (30s): 4-8 hours

**Budget (Australia):**
- Freelance: AUD $1,200-2,400 per hour of content
- Facility: AUD $3,000-6,000 per hour of content (suite + colorist)

---

## Related Knowledge Files
- `netflix-technical-specs.md` - HDR delivery for streaming
- `cameras/*.md` - Camera log profiles (S-Log, Log-C)
- `post-production/editorial-workflows.md` - Handoff to color
