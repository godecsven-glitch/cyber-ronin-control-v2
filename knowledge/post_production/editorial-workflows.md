# Editorial Workflows for Broadcast Production
## Quick Reference
| Workflow | NLE | Timeline | Deliverable |
|----------|-----|----------|-------------|
| Offline edit (proxy) | Avid Media Composer, Premiere Pro | 1-3 weeks per hour | Locked cut (AAF/XML) |
| Online edit (conform) | Resolve, Premiere Pro | 1-2 days per hour | Master (ProRes 422 HQ) |
| Assembly edit | Any NLE | 2-4 days per hour | Rough cut for review |

## Use this knowledge when:
- Planning post-production workflow from dailies to delivery
- Choosing NLE (non-linear editor) for project type
- Creating offline/online workflow for large projects
- Delivering edit sequences to color, audio, finishing

---

## Offline vs Online Editing

**Offline Edit (Creative Edit):**
- Use proxy files (low-res, fast playback)
- Focus on story, pacing, performance
- Multiple revisions, director/producer input
- Output: Locked picture (Edit Decision List)

**Online Edit (Conform/Finishing):**
- Re-link to high-res original media
- Conform to locked cut
- Add graphics, color correction, VFX
- Output: Broadcast master

**Why Separate:**
- Offline faster (small files, responsive editing)
- Online higher quality (full-res for delivery)

See `color-grading-standards.md` for finishing workflow.

---

## NLE Software Comparison

**Avid Media Composer:**
- Industry standard for broadcast TV, feature films
- Robust media management, collaboration tools
- Cost: AUD $40/month or $600/year

**Adobe Premiere Pro:**
- Popular for corporate, online content, commercials
- Integration with After Effects, Photoshop
- Cost: AUD $33/month (Creative Cloud)

**DaVinci Resolve:**
- Free version available (full NLE + color grading)
- Studio version: AUD $470 (one-time purchase)
- Excellent for color-heavy projects

**Final Cut Pro X:**
- Mac-only, fast performance
- Popular for quick-turnaround projects
- Cost: AUD $500 (one-time purchase)

---

## Project Setup

**Sequence Settings (1080p HD):**
- Resolution: 1920×1080
- Frame rate: 25fps (PAL/Australia) or 30fps (NTSC/USA)
- Codec: ProRes 422 Proxy (offline) → ProRes 422 HQ (online)

**Folder Structure:**
```
Project_Name/
├── Footage/
│   ├── Camera_A/
│   ├── Camera_B/
│   └── Audio/
├── Project_Files/ (NLE project files)
├── Exports/
│   ├── Rough_Cuts/
│   └── Masters/
└── Assets/ (graphics, music, stock footage)
```

---

## Timeline & Budget

**Editing Timeline (1-hour programme):**
- Assembly edit: 3-5 days
- Rough cut: 1-2 weeks
- Fine cut: 1-2 weeks (director revisions)
- Picture lock: Final approval
- Online/conform: 2-3 days

**Total:** 4-6 weeks for 1-hour drama/documentary

**Budget (Australia):**
- Editor: AUD $600-1,200/day (freelance)
- Edit suite: AUD $400-800/day (if facility rental)
- Total (1-hour programme): AUD $12,000-30,000

---

## Deliverables

**For Color Grading:**
- AAF/OMF/XML export (edit sequence)
- Includes handles (extra frames for adjustments)
- Reference video (H.264 low-res)

**For Audio Mixing:**
- OMF/AAF export (audio tracks only)
- Sync reference video

**For Client Review:**
- H.264 MP4 (720p or 1080p)
- Burned-in timecode
- Watermark (optional, for security)

---

## Related Knowledge Files
- `color-grading-standards.md` - Finishing workflow
- `sound-mixing-broadcast.md` - Audio post workflow
- `proxy-offline-editing.md` - Proxy workflow details
