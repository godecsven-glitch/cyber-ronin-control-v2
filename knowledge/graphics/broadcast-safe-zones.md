# Broadcast Safe Zones & Technical Specifications
## Quick Reference
| Safe Area | Percentage | 1920×1080 Pixels | 3840×2160 (4K) | Use Case |
|-----------|------------|------------------|----------------|----------|
| Action-Safe | 90% | 1728×972 | 3456×1944 | Camera framing, general content |
| Title-Safe | 80% | 1536×864 | 3072×1728 | Text, lower thirds, critical graphics |
| Center-Cut Safe | 14:9 within 16:9 | 1440×1080 | 2880×2160 | Legacy 4:3 compatibility |
| Bug Placement | 95% corner | 50-100px margins | 100-200px margins | Network logos, watermarks |

## Use this knowledge when:
- Designing graphics for broadcast television
- Framing camera shots for multi-platform delivery
- Creating lower thirds, titles, overlays
- Ensuring compatibility with various display devices

## DON'T use this knowledge when:
- Web-only content (no overscan issues)
- Cinema/theatrical (different aspect ratios)
- Print design (completely different safe areas)

---

## Why Safe Areas Matter

### Historical Context (Overscan)

**CRT Television Era (1950s-2000s):**
- **Overscan:** TV tube displays cut off edges of image
  - Typically 5-10% of edges not visible
  - Varied by TV model, age, adjustment
- **Problem:** Important content (text, faces) could be cut off
- **Solution:** Safe areas (keep critical content centered)

**Modern Flat Panels (2010s+):**
- Most LCD/OLED TVs display full 1920×1080 (no overscan)
- **But:** Consumer TVs often have zoom modes ("16:9 Wide Zoom", "Cinema")
  - These modes crop edges
- **Legacy compatibility:** Broadcasters still enforce safe areas

**Current Reality:**
- ~70% of viewers see full frame (no cropping)
- ~30% have overscan or zoom modes active
- **Best practice:** Respect safe areas (ensure 100% compatibility)

---

## Action-Safe Area (90%)

### Definition
**Outer boundary where important action should stay**

**Dimensions (1920×1080):**
- **Width:** 1728 pixels (90% of 1920)
- **Height:** 972 pixels (90% of 1080)
- **Margins:** 96 pixels top/bottom, 96 pixels left/right

**What Goes in Action-Safe:**
- Camera framing (talent should stay within)
- Scene action (movement, key objects)
- Non-critical graphics (backgrounds, decorative elements)

**What Can Go Outside Action-Safe:**
- Decorative borders
- Extended backgrounds
- Non-essential visual elements

**Use Case:**
- Camera operators use action-safe guides on monitors
- Ensures subject not cut off on overscan displays

---

## Title-Safe Area (80%)

### Definition
**Inner boundary where ALL text and critical graphics MUST stay**

**Dimensions (1920×1080):**
- **Width:** 1536 pixels (80% of 1920)
- **Height:** 864 pixels (80% of 1080)
- **Margins:** 192 pixels top/bottom, 192 pixels left/right

**What MUST Be in Title-Safe:**
- All text (lower thirds, credits, titles)
- Network bugs/logos
- Critical information (phone numbers, URLs)
- Legal disclaimers (fine print)

**Why 80% (Not 90%):**
- Conservative margin (accounts for worst-case overscan)
- Ensures visibility even on poorly adjusted old TVs
- Broadcasters strictly enforce (graphics rejected if violated)

**Consequences of Violating Title-Safe:**
- Broadcast QC rejection (must re-export)
- Text cut off for some viewers
- Amateur appearance

---

## Center-Cut Safe (14:9 within 16:9)

### Definition
**For backwards compatibility with 4:3 broadcasts**

**Context:**
- Old TV standard: 4:3 aspect ratio (1.33:1)
- Modern: 16:9 aspect ratio (1.78:1)
- **Transition format:** 14:9 (compromise, 1.56:1)

**How It Works:**
- Modern 16:9 content center-cropped to 14:9
- Shown on 4:3 TVs (with small letterbox bars)

**Dimensions (1920×1080):**
- **Width:** 1440 pixels (14:9 aspect within 16:9 frame)
- **Height:** 1080 pixels (full height)
- **Margins:** 240 pixels left/right only

**Practical Use (2026):**
- Rarely enforced (4:3 TVs nearly extinct)
- **Exception:** Some international markets (developing countries)
- If required: Keep critical action within center 1440 pixels

---

## Safe Area Tools (Software)

### Adobe Premiere Pro

**Enable Safe Margins:**
1. Program Monitor → Click wrench icon (settings)
2. Check "Safe Margins"
3. Displays:
   - Outer box: Action-safe (90%)
   - Inner box: Title-safe (80%)

**Customization:**
- Button Editor → Add "Safe Margins" button to toolbar
- Toggle on/off quickly

---

### Adobe After Effects

**Enable Safe Margins:**
1. Composition panel → Right-click
2. View Options → Enable "Title/Action Safe"
3. Displays:
   - Outer box: Action-safe
   - Inner box: Title-safe

**Grid Overlays:**
- Also available: Grid, Proportional Grid, Guides
- Useful for aligning graphics

---

### DaVinci Resolve

**Enable Safe Areas:**
1. Viewer options (top-right icon)
2. Check "Safe Area" → Shows both action and title safe

**Customization:**
- Preferences → User → UI Settings → Safe Area Percentages
- Default 90% / 80% (action / title)

---

### Final Cut Pro X

**Enable Safe Zones:**
1. Viewer → Show Overlays → Safe Zones
2. Displays action-safe and title-safe guides

---

## Special Safe Area Cases

### Lower Thirds Placement

**Optimal Position:**
- **Bottom margin:** 120-150 pixels from bottom edge
- **Ensures:** Fully within title-safe (80%)
- **Avoids:** Cutting off text on overscan displays

**Left vs Right Aligned:**
- **Left-aligned:** More common (Western reading direction)
  - Margin: 192 pixels from left edge (title-safe)
- **Right-aligned:** Less common, but valid
  - Margin: 192 pixels from right edge
- **Centered:** Formal broadcasts (news, documentaries)

**Height:**
- Lower third occupies bottom 25-35% of frame
- Top edge ~650-750 pixels from bottom
- Keeps focus on action (top 2/3 of frame)

---

### Network Bugs (Logo Watermarks)

**Standard Placement: Top-Right**

**Margins (1920×1080):**
- **From top:** 50-80 pixels
- **From right:** 50-80 pixels
- **Size:** 120-180 pixels wide (maintain aspect ratio)

**Opacity:**
- **Permanent bug:** 50-70% (subtle, not distracting)
- **Promotional bug:** 80-100% (temporary, draws attention)

**Why Top-Right:**
- International standard (most broadcasters)
- Avoids conflict with lower thirds (bottom area)
- Top-left reserved for sport scores, clocks

**Alternate Positions:**
- **Top-Left:** Some European broadcasters (BBC, ARD)
- **Bottom-Right:** Rare (conflicts with graphics)

---

### Closed Captions (CC) Safe Area

**Caption Placement:**
- Bottom 20% of frame (below action-safe)
- Margin: 80-100 pixels from bottom edge
- Full width (left/right margins: 50 pixels)

**Lower Third + Captions Conflict:**
- **Problem:** Lower third overlaps captions
- **Solutions:**
  1. Lower third disappears when captions active (automatic)
  2. Lower third positioned higher (650-700 pixels from bottom)
  3. Captions moved up (above lower third)

**Broadcaster Handling:**
- Most networks handle caption placement automatically
- Content creator doesn't encode captions (broadcaster adds)

---

## Aspect Ratio Conversions

### 16:9 to 4:3 (Center Cut)

**Method:**
- Crop sides (left/right) to fit 4:3
- Top/bottom unchanged
- **Loss:** 25% of width (sides cut off)

**Content Guidelines (if 4:3 delivery required):**
- Keep all action within center 1440 pixels (14:9 safe)
- Avoid important content on left/right edges
- Shoot "center-punched" (anticipate crop)

**Rare in 2026:**
- Most broadcasts now 16:9 native
- Only legacy/international markets need 4:3

---

### 16:9 to 2.39:1 (Theatrical "Scope")

**Method:**
- Add letterbox bars (top/bottom)
- Content fills width, black bars top/bottom
- **Loss:** ~30% of height (top/bottom unused)

**Reverse (2.39:1 to 16:9):**
- Crop sides OR add pillarboxes (black bars left/right)

---

## Mobile/Social Media Safe Areas

### Vertical Video (9:16, TikTok/Instagram Stories)

**No Traditional Overscan:**
- Modern phones display full frame (no overscan)
- **But:** UI overlays (app interface)

**Safe Zones (1080×1920):**
- **Top:** Avoid top 200 pixels (time, battery, notch)
- **Bottom:** Avoid bottom 300 pixels (UI buttons, captions)
- **Critical content:** Middle 60% of frame (320-1600 pixels vertically)

**Lower Thirds (Vertical):**
- Position at 1400-1600 pixels from top
- Avoids UI overlap
- Still visible above captions

---

### Square Video (1:1, Instagram Feed)

**Safe Zones (1080×1080):**
- **All edges:** 100 pixel margin (safe from UI)
- **Critical content:** Center 800×800 pixels

---

## Color Safe (Broadcast Legal Colors)

**Not a Physical Area, But Related:**

**Luma Safe:**
- Brightness: 16-235 (8-bit scale, 0-255)
- **Below 16:** Illegal blacks (clipped)
- **Above 235:** Illegal whites (clipped)

**Chroma Safe:**
- Saturation: Within vectorscope boundaries
- **Illegal colors:** Pure red (255,0,0), pure blue (0,0,255)

**Tools:**
- "Broadcast Safe" filters (Premiere, After Effects)
- Limit illegal values automatically

**See:** `motion-graphics-broadcast.md` for color details

---

## Quality Control Checklist

### Pre-Delivery QC (Graphics)

**Safe Areas:**
- ✅ All text within title-safe (80%)
- ✅ Critical graphics within title-safe
- ✅ Action within action-safe (90%)
- ✅ Network bug properly positioned (50-100px from edges)

**Colors:**
- ✅ Luma: 16-235 (no illegal blacks/whites)
- ✅ Chroma: Within legal limits (use vectorscope)

**Resolution & Format:**
- ✅ Correct resolution (1920×1080 for HD, 3840×2160 for UHD)
- ✅ Square pixels (1.0 aspect ratio)
- ✅ Progressive scan (not interlaced)

**Transparency:**
- ✅ Alpha channel if required (ProRes 4444)
- ✅ No unintended transparency (check black backgrounds)

---

## Broadcast Standards by Region

### Australia (ABC, Seven, Nine, Ten, Fox)

**Safe Areas:**
- Action-safe: 90%
- Title-safe: 80%
- Strictly enforced (QC rejection if violated)

**Aspect Ratio:**
- 16:9 standard (1920×1080 HD)
- 4K UHD increasingly common (3840×2160)

**Frame Rate:**
- 25fps (PAL legacy, continues in digital)

---

### USA (ABC, NBC, CBS, Fox, ESPN)

**Safe Areas:**
- Same as Australia (90% / 80%)

**Aspect Ratio:**
- 16:9 standard (1920×1080 HD)
- 4K UHD for premium sports

**Frame Rate:**
- 30fps (NTSC legacy, continues as 29.97fps)

---

### Europe (BBC, ARD, TF1)

**Safe Areas:**
- Action-safe: 90%
- Title-safe: 80-90% (varies by broadcaster)
- BBC: 80% title-safe (strict)

**Aspect Ratio:**
- 16:9 standard
- 4K UHD for premium content

**Frame Rate:**
- 25fps (PAL standard)

---

## Related Knowledge Files
- `motion-graphics-broadcast.md` - Graphic design for broadcast
- `netflix-technical-specs.md` - Streaming platform safe areas
- `multi-camera-sports-broadcast.md` - Live graphics integration
- `social-media-video-specs.md` - Mobile/vertical video safe zones
