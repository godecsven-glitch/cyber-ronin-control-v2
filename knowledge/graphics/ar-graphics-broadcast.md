# AR Graphics in Broadcast

## Overview

Augmented Reality (AR) graphics have transformed sports broadcasting, adding immersive data visualizations, virtual advertisements, and real-time information overlays to live coverage. Modern AR systems integrate camera tracking, graphics rendering, and sports data feeds to create compelling viewer experiences. Understanding AR graphics technology enables producers to plan and execute successful broadcast graphics packages.

The AR graphics market is dominated by specialized broadcast graphics platforms including Vizrt, Ross Video, and ChyronHego. These systems integrate with camera tracking systems to position graphics precisely within the camera frame, creating the illusion that graphics exist within the real world. This technology has become essential for sports broadcasts, where AR overlays provide analysis, statistics, and advertising.

This guide covers AR graphics systems, integration requirements, operator roles, and cost considerations for broadcast applications. The information applies to sports broadcasts, live events, and studio productions incorporating AR graphics.

---

## AR Applications in Sports

### On-Field Graphics

AR graphics enhance sports coverage with on-field visualizations:

First-Down Lines (American Football):

- Yellow line indicating first-down marker
- Computed from official NFL tracking data
- Real-time positioning as game progresses

Virtual Advertisement:

- Replacing physical stadium ads with virtual alternatives
- Different ads for different broadcast regions
- Maximizing sponsor value

Player Tracking Overlays:

- Virtual player outlines
- Speed and distance metrics
- Formation analysis

### Broadcast Enhancements

AR enhances viewer understanding:

Statistics Integration:

- Player stats overlaid on screen
- Historical comparisons
- Real-time performance metrics

Virtual Studio Elements:

- 3D models in studio
- Interactive displays
- Product demonstrations

---

## Technology Providers

### Vizrt

Vizrt is the industry leader in broadcast graphics:

Products:

- Vizrt Engine: Real-time rendering
- Vizrt Trio: Character generator
- Vizrt Engine Plus: AR capabilities
- Viz Artist: Template design

Used by: BBC, ESPN, Fox Sports, Sky Sports

Vizrt systems are known for flexibility and are widely used across major broadcasters.

### Ross Video

Ross Video provides integrated graphics solutions:

Products:

- XPression: Graphics engine
- OverDrive: Automation
- XPression AR: Augmented reality
- NAC: News automation

Used by: NBC, CBS, ABC, major sports networks

Ross Video integrates tightly with their switchers and automation systems.

### ChyronHego

ChyronHego specializes in sports graphics:

Products:

- TRACAB: Player tracking
- Lyric: Graphics creation
- Prime: Graphics platform
- Paint: Replay graphics

Used by: FIFA, NFL, NBA, Premier League

ChyronHego's TRACAB player tracking is the industry standard for sports tracking data.

---

## Camera Tracking Systems

### Tracking Requirements

AR graphics require precise camera position data:

Required Data:

- Camera position (X, Y, Z)
- Camera orientation (pan, tilt, roll)
- Lens data (zoom, focus)

The tracking system must provide real-time data synchronized with video.

### Mo-Sys StarTracker

Mo-Sys StarTracker is the industry standard:

- Optical tracking using studio ceiling
- Sub-millimeter accuracy
- Setup: 3-5 hours calibration
- Cost: $80,000-120,000 purchase
- Rental: $2,000-4,000/day

StarTracker requires a prepared ceiling with tracking stars. Once calibrated, the system tracks camera position automatically.

### Ncam

Ncam offers markerless tracking:

- SLAM-based real-time tracking
- No ceiling preparation required
- Works indoors and outdoors
- Rental: $3,000-6,000/day

Ncam provides flexibility for venues that cannot accommodate StarTracker.

---

## Graphics Render Engines

### Unreal Engine

Epic's Unreal Engine has become popular for broadcast AR:

Advantages:

- Photorealistic rendering
- Large asset library
- Real-time performance
- Free for broadcast use

Requirements:

- NVIDIA RTX 4080+ GPU
- 128GB RAM
- NVMe storage

Unreal requires significant hardware investment but delivers premium results.

### Unity HDRP

Unity offers another real-time option:

Advantages:

- Good AR/VR support
- Cross-platform deployment
- Established game development tools

Unity is used by some broadcasters but has smaller broadcast presence than Unreal.

### Broadcast-Specific Engines

Vizrt Engine and Ross XPression remain popular:

Advantages:

- Designed for broadcast
- SDI integration
- Automation compatibility

These engines are optimized for broadcast workflows and integrate with playout systems.

---

## Integration Requirements

### SDI Video Integration

AR systems must integrate with broadcast video:

Input Requirements:

- Clean feed from production switcher
- Genlock/trilevel sync
- Reference signal for timing

Output Requirements:

- Key/fill output (or embedded)
- Return video for monitoring
- Control connection

### Sports Data Integration

AR requires real-time data feeds:

Data Providers:

- Opta Sports: Soccer, cricket, rugby
- Stats Perform: Multi-sport
- Sportradar: Live odds
- Second Spectrum: NBA tracking

Integration Methods:

- API (REST, WebSocket)
- XML feeds
- SDK integration

Data latency must be under 1 second for real-time graphics.

### Latency Requirements

Broadcast AR must minimize latency:

- Total system latency: <33ms for 30fps
- Total system latency: <16ms for 60fps
- Tracking data latency: <20ms
- Graphics render time: <8ms

Any latency causes graphics to drift from video, breaking the AR illusion.

---

## Operator Requirements

### Graphics Operator

Graphics operators run the AR system:

- Experience: 2+ years broadcast graphics
- Software: Vizrt, Ross XPression, Unreal
- Day rate: $800-1,500

Graphics operators design and execute graphics packages in real-time.

### Tracking Engineer

Tracking engineers maintain camera tracking:

- Experience: 3+ years tracking systems
- Skills: Mo-Sys, Ncam, Free-D protocol
- Day rate: $1,000-1,800

Tracking engineers calibrate and maintain tracking systems throughout broadcasts.

### Graphics Programmer

Programmers create custom graphics:

- Unreal Engine Blueprint/C++
- Unity C#
- Template customization
- Day rate: $1,200-2,000

---

## Cost Analysis

### Equipment Costs

AR system costs vary significantly:

Basic AR Setup:

- Graphics engine: $20,000-60,000
- Tracking system: $80,000-120,000
- Workstations: $15,000-30,000
- Total: $115,000-210,000

Full Stadium AR:

- Multiple graphics engines
- Extensive tracking
- Integration equipment
- Total: $500,000-2,000,000+

### Rental Costs

For events or series:

Basic AR Package:

- Equipment: $8,000-15,000/day
- Crew: $3,000-5,000/day
- Total: $11,000-20,000/day

Full Stadium AR:

- Equipment: $25,000-60,000/day
- Crew: $8,000-15,000/day
- Total: $33,000-75,000/day

### Australian Production

AR rental in Australia:

- Basic package: AUD $10,000-18,000/day
- Full stadium: AUD $30,000-60,000/day

Limited availability—international crew often imported for major events.

---

## Related Knowledge Files

- [Camera Tracking Systems](camera-tracking-systems.md) - Tracking technology
- [Graphics Render Engines](graphics-render-engines.md) - Rendering options
- [Sports Data Integration](sports-data-integration.md) - Data feed integration
- [Broadcast Safe Zones](broadcast-safe-zones.md) - Graphics positioning
