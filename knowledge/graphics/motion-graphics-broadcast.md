# Motion Graphics for Broadcast Standards
## Quick Reference
| Graphic Type | Safe Area | Frame Rate | Format | Typical Timeline |
|--------------|-----------|------------|--------|------------------|
| Lower thirds | Action-safe 90% | 25/30fps (match programme) | PNG sequence/MOV | 2-4 hours per package |
| Bugs/logos | Top-right 95% safe | Match programme | PNG (alpha) | 1-2 hours |
| Full-screen graphics | Title-safe 80% | Match programme | MOV ProRes 4444 | 4-8 hours per graphic |
| Transitions | N/A | Match programme | MOV ProRes 4444 | 2-3 hours each |

## Use this knowledge when:
- Creating broadcast graphics (lower thirds, bugs, transitions)
- Ensuring graphics meet broadcast safe standards (color, area)
- Designing for multi-platform delivery (16:9, 9:16, 1:1)
- Exporting graphics for NLE integration (Premiere, Avid, Final Cut)

## DON'T use this knowledge when:
- Web-only content (different safe area requirements)
- Print design (RGB vs CMYK, different workflow)
- 3D animation (separate knowledge domain)

---

## Broadcast Safe Areas

### Title-Safe vs Action-Safe

**Problem:**
- CRT TVs (legacy) had overscan (edges cut off)
- Even modern TVs vary in visible area
- Graphics must stay within "safe" zones

**Action-Safe (90% of frame):**
- Area where all important action should occur
- Edges (outer 10%) may be cut off on some displays
- Use for: Camera framing reference

**Title-Safe (80% of frame):**
- Area where text/graphics guaranteed visible
- Inner 80% of frame width/height
- Use for: Lower thirds, text overlays, logos

**Practical Dimensions (1920×1080):**
- **Action-Safe:** 1728×972 pixels (10% margin)
- **Title-Safe:** 1536×864 pixels (20% margin)

**After Effects/Premiere:**
- Enable title/action safe guides (View → Safe Margins)
- Ensure all text within title-safe guides

---

## Broadcast Safe Colors

### Luma & Chroma Limits

**Why Limits Exist:**
- Broadcast transmitters have legal signal ranges
- Exceeding limits causes distortion, fines, rejection

**Legal Ranges (ITU-R BT.709):**
- **Luma (Brightness):** 16-235 (8-bit), 64-940 (10-bit)
- **Chroma (Color):** 16-240 (8-bit)

**Illegal Values:**
- **Super Blacks:** <16 (illegal, clipped to black)
- **Super Whites:** >235 (illegal, clipped to white)
- **Illegal Colors:** Excessive saturation (too "hot")

**Problem Colors:**
- **Pure Red (255, 0, 0):** Often illegal (exceeds chroma limits)
- **Pure Blue (0, 0, 255):** Often illegal
- **Pure Green (0, 255, 0):** Extremely illegal

**Solution:**
- Use broadcast-safe color palettes
- After Effects: Apply "Broadcast Colors" effect
- Premiere: Use Lumetri "Broadcast Safe" limiter

---

### Broadcast Safe Tools

**After Effects:**
1. **Broadcast Colors Effect:**
   - Automatically clamps illegal values
   - Reduces saturation on hot colors
   - Settings: "Reduce Saturation" method preferred

2. **Lumetri Scopes:**
   - Waveform Monitor: Check luma 16-235
   - Vectorscope: Check chroma within boundaries

**Premiere Pro:**
1. **Lumetri Color Panel:**
   - Enable "Broadcast Safe" limiter
   - Auto-clamps illegal values

2. **Lumetri Scopes:**
   - Window → Lumetri Scopes
   - Monitor during export

**DaVinci Resolve:**
- Scopes built-in (waveform, vectorscope)
- "Soft Clip" limiter (Color → Settings)

**Manual Check:**
- Export test frame
- Import to editing software
- Check scopes (waveform, vectorscope)

---

## Lower Thirds (Name Supers)

### Design Considerations

**Anatomy:**
- **Name:** Talent/speaker name (primary text)
- **Title/Affiliation:** Job title, organization (secondary text)
- **Background:** Colored bar, shape, or transparent overlay
- **Logo/Bug:** Optional network logo

**Placement:**
- **Position:** Lower third of frame (bottom 30-40%)
- **Safe Area:** All text within title-safe (80%)
- **Left vs Right:** Left-aligned typical (reads naturally)
- **Center:** Used for formal/news broadcasts

**Duration:**
- **On-screen time:** 5-8 seconds (enough to read 2-3 times)
- **Animation:**
  - In: 0.5-1 second (slide/fade)
  - Hold: 4-6 seconds (static)
  - Out: 0.5-1 second (fade/slide)

---

### Typography

**Legibility Requirements:**

**Font Choices:**
- **Sans-serif preferred:** Helvetica, Arial, Futura, DIN
- **Avoid:** Thin fonts, script fonts (illegible on TV)

**Font Sizes (1920×1080):**
- **Name:** 60-80 pixels (primary text)
- **Title:** 40-50 pixels (secondary text)

**Contrast:**
- **Light text on dark background:** Preferred
- **Dark text on light background:** Also works
- **Low contrast:** Avoid (illegibility)

**Stroke/Outline:**
- Add subtle stroke (2-4 pixels) for readability
- Helps text pop against varying backgrounds

**Shadow/Glow:**
- Drop shadow: 2-4 pixels offset, 50% opacity
- Outer glow: Alternative to stroke

---

### Animation Styles

**1. Slide In/Out:**
- Lower third slides from left (or bottom)
- Eases in (smooth deceleration)
- Holds
- Slides out to left (or bottom)
- **Duration:** 0.5s in, 5s hold, 0.5s out

**2. Fade In/Out:**
- Simplest animation
- Fade from 0% to 100% opacity (0.5-1s)
- Hold
- Fade out (0.5-1s)

**3. Wipe:**
- Bar wipes across revealing text
- More dynamic than fade
- Common in sports broadcasts

**4. Build:**
- Name appears first
- Title appears 0.5s later
- Creates hierarchy

**Avoid:**
- Overly complex animations (distracting)
- Bouncing, spinning (unprofessional)

---

### File Formats & Delivery

**After Effects Export:**

**Option 1: PNG Sequence (with Alpha)**
- Transparent background (composites over video)
- Sequence: ProjectName_LowerThird_0001.png, 0002.png...
- **Pros:** Flexibility in NLE
- **Cons:** Many files (management overhead)

**Option 2: ProRes 4444 (with Alpha)**
- Single MOV file
- Includes alpha channel (transparency)
- **Pros:** Easy to import to NLE
- **Cons:** Large file size

**Option 3: Animation Codec (QuickTime)**
- Millions+ colors, alpha channel
- Cross-platform compatible

**Recommended:**
- **ProRes 4444** (industry standard, high quality, alpha support)

**Naming Convention:**
```
ProjectName_LowerThird_Name_v01.mov
Example: AFLGrandFinal_LT_JohnSmith_v01.mov
```

---

## Bugs & Logo Overlays

### Network Bugs (Channel Logos)

**What is a Bug:**
- Small semi-transparent logo in corner of screen
- Identifies broadcaster (ABC, Seven, Nine, ESPN)
- On-screen 100% of time (or most of time)

**Placement:**
- **Top-Right:** Most common (international standard)
- **Top-Left:** Alternate (some European broadcasters)
- **Bottom-Right:** Rare (conflicts with lower thirds)

**Safe Area:**
- 95% safe margin (top-right corner)
- 1920×1080: Position ~50-100 pixels from edges

**Size:**
- **Width:** 120-200 pixels (1920×1080)
- **Aspect:** Maintain logo aspect ratio

**Opacity:**
- **Full-time bug:** 50-70% opacity (subtle)
- **Promotional bug:** 80-100% opacity (animated, temporary)

**Animation:**
- Static (most common)
- Occasional pulse/glow (promotional periods)
- Full-screen bumper before/after breaks

---

### Sponsor Bugs

**Sponsored Content:**
- "Presented by [Sponsor]" graphic
- Typically larger than network bug
- Lower-right or centered bottom

**Duration:**
- 5-8 seconds at segment start
- May reappear multiple times

**Animation:**
- Fade in (1s)
- Hold (4-6s)
- Fade out (1s)

---

## Full-Screen Graphics

### Opening Titles / Credits

**Design:**
- Full 1920×1080 frame
- Text/graphics centered or creatively positioned
- Background: Video, stills, abstract graphics

**Typography:**
- Larger than lower thirds (can be 100-150 pixels)
- Centered text common
- Animated on/off

**Duration:**
- 3-5 seconds per credit card
- Faster for large cast lists

**Export:**
- ProRes 422 or 4444 (if transparency needed)
- Match programme frame rate (25/30fps)

---

### Full-Screen Info Graphics (Stats, Data Viz)

**Use Cases:**
- Sports statistics (player stats, scores)
- Documentary data visualization (charts, maps)
- News graphics (election results, weather)

**Design Principles:**
- **Clarity:** Simple, easy to read at a glance
- **Hierarchy:** Most important info largest/centered
- **Color:** Use brand colors, maintain broadcast-safe
- **Animation:** Reveal data progressively (not all at once)

**Data Visualization:**
- **Bar charts:** Simple comparisons
- **Line graphs:** Trends over time
- **Maps:** Geographic data
- **Infographics:** Complex info simplified

**Tools:**
- After Effects (animation)
- Illustrator (design, import to AE)
- Keynote/PowerPoint (simple graphics, export as images)

---

## Transitions & Stings

### Broadcast Transitions

**Types:**

**1. Cut:**
- Instant switch (no animation)
- Most common (90% of edits)

**2. Dissolve/Crossfade:**
- Gradual fade between clips
- 0.5-1 second typical
- Used for time passage, soft transitions

**3. Dip to Black/White:**
- Fade to black, then fade in next clip
- Signifies scene/time change

**4. Wipe:**
- One image wipes across revealing next
- Used in sports, fast-paced content

**Custom Animated Transitions:**
- Designed in After Effects
- Exported as MOV (ProRes 4444 with alpha)
- Applied in NLE timeline

**Duration:**
- Short: 0.5-1 second (fast-paced)
- Standard: 1-2 seconds (most content)
- Long: 2-3 seconds (slow, cinematic)

---

### Stings (Short Bumpers)

**What is a Sting:**
- Very short graphic (1-3 seconds)
- Used before/after commercial breaks
- "Sizzle" element (excitement, branding)

**Common Uses:**
- "Coming Up..." bumper (before break)
- "Welcome Back" (after break)
- Channel ident (between programmes)

**Design:**
- Fast-paced animation
- Bold graphics, sound effects
- Brand colors/logo

**Audio:**
- Synchronized sound design (whoosh, impact)
- Music sting (3-5 second musical phrase)

**Export:**
- ProRes 422 (with audio embedded)
- Stereo audio track

---

## Multi-Platform Graphics (16:9, 9:16, 1:1)

### Aspect Ratio Considerations

**Traditional Broadcast (16:9):**
- 1920×1080 (HD)
- 3840×2160 (4K UHD)

**Social Media Vertical (9:16):**
- 1080×1920 (Instagram Stories, TikTok, Reels)
- Lower thirds at bottom 30%
- Text larger (viewed on phones)

**Social Media Square (1:1):**
- 1080×1080 (Instagram feed)
- Centered composition

**Design Strategy:**

**Option 1: Design for Each Aspect**
- Create 3 versions (16:9, 9:16, 1:1)
- Tailored to each platform
- Most work, best results

**Option 2: Design for 1:1, Crop to Others**
- Start with square (1:1)
- Safe area: Inner 60% (will be visible in all crops)
- Crop to 16:9 (top/bottom), 9:16 (left/right)

**Option 3: After Effects Essential Graphics**
- Design responsive templates
- Auto-adapt to different aspect ratios

---

## Render Settings & Export

### After Effects Render Queue

**Best Quality Settings:**

**Format:** QuickTime (MOV)
**Codec:** Apple ProRes 4444 (with alpha) or ProRes 422 (no alpha)

**Video Settings:**
- **Resolution:** Match project (1920×1080 typical)
- **Frame Rate:** Match programme (25fps PAL, 30fps NTSC)
- **Field Order:** Progressive (not interlaced)
- **Aspect Ratio:** Square pixels

**Audio Settings (if included):**
- **Codec:** Linear PCM (uncompressed)
- **Sample Rate:** 48 kHz
- **Bit Depth:** 24-bit

**Rendering:**
- Enable "Use Maximum Render Quality" (slower, better)
- Motion Blur: On (if used in comp)

---

### Adobe Media Encoder

**Preset:**
- **ProRes 4444** for graphics with alpha
- **ProRes 422 HQ** for full-frame graphics without alpha

**Settings:**
- Match source resolution
- Match source frame rate
- Progressive scan

**Batch Export:**
- Queue multiple compositions
- Render overnight (complex graphics slow to render)

---

## Timeline & Budget

### Motion Graphics Timeline (Broadcast Package)

**Lower Thirds Package (10 variations):**
- Design: 4-6 hours
- Animation: 6-8 hours
- Revisions: 2-4 hours
- **Total:** 12-18 hours

**Full Graphics Package (Opening, Lower Thirds, Transitions, Bug):**
- Design: 16-24 hours
- Animation: 24-32 hours
- Revisions: 8-12 hours
- **Total:** 48-68 hours (6-9 days)

---

### Budget (Australia)

**Motion Designer:**
- Freelance: AUD $60-120/hour
- Day rate: AUD $600-1,200

**Graphics Package (Full Broadcast Branding):**
- 1 week (40 hours) × $80/hour = **AUD $3,200**

**Individual Elements:**
- Lower third (single): AUD $200-400
- Animated bug: AUD $300-600
- Full-screen graphic: AUD $400-800
- Sting (3-second bumper): AUD $500-1,000

---

## Related Knowledge Files
- `broadcast-safe-zones.md` - Detailed safe area specifications
- `netflix-technical-specs.md` - Streaming platform graphics requirements
- `multi-camera-sports-broadcast.md` - Live graphics integration
- `social-media-video-specs.md` - Platform-specific delivery (9:16, 1:1)
