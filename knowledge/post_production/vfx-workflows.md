# VFX Workflows

## Overview

Visual Effects (VFX) workflows in modern broadcast and film production represent a critical intersection of creative vision and technical precision. This document provides comprehensive technical standards for VFX integration across production pipelines, from on-set capture through final delivery. The workflows outlined here apply to television commercials, broadcast programming, feature films, and streaming content, with specific attention to Australian production contexts and international delivery requirements.

The integration of VFX into production workflows requires careful coordination between on-set crews, post-production facilities, and delivery platforms. Understanding these workflows ensures that VFX shots are captured correctly, processed efficiently, and delivered in formats that meet platform-specific requirements while maintaining the highest quality standards. This knowledge file serves as a reference for producers, directors, cinematographers, VFX supervisors, and post-production coordinators working on productions that incorporate visual effects.

Modern VFX workflows have evolved significantly with the advent of real-time rendering engines, AI-assisted tools, and cloud-based processing. However, the fundamental principles of proper on-set documentation, format selection, and workflow optimization remain constant. This document addresses both traditional compositing approaches and emerging technologies, providing practitioners with the information needed to make informed decisions about VFX integration in their productions.

---

## Green Screen and Blue Screen Technical Standards

### Lighting Requirements for Chroma Key

Successful chroma key work begins with proper lighting on the screen surface and subject. The lighting ratio between the screen and the subject is critical for achieving clean keys. The screen should be lit evenly to within one-half stop across its entire surface, with no hot spots or shadows that could cause inconsistent keying. Light meters should be used to measure illumination at multiple points across the screen, adjusting fixtures until uniformity is achieved. The standard target illumination for chroma screen is 80-100 foot-candles (860-1075 lux) when measured at the screen surface.

The subject should be lit separately from the screen, typically with a slightly higher illumination level to ensure proper exposure relative to the background. A lighting ratio of approximately 1.5:1 to 2:1 (screen to subject) is commonly recommended, though this varies based on the specific keying software being used and the desired aesthetic. For productions working with Australian light levels, particularly outdoor setups, careful attention must be paid to controlling ambient light that may spill onto the screen from windows or open doors.

The color temperature of the lighting should be consistent across both screen and subject, typically 5600K for daylight-balanced shooting. Mixed color temperature lighting creates challenges for keying software and should be avoided. Practical lights visible in the scene should match the color temperature of the key lights to maintain visual consistency. When shooting with LED panels, ensure that the panel's color temperature is accurately calibrated and matches other light sources in the scene.

### Screen Material and Configuration

Chroma screens come in various materials, each with different reflective properties and practical considerations. Muslin screens provide the smoothest surface but require careful stretching and ironing to eliminate wrinkles. Spandex screens offer better wrinkle resistance and are increasingly popular for professional productions. The choice between blue and green screens depends on the subject matter and subsequent compositing requirements, with green generally preferred for human subjects due to skin tone characteristics and blue used when green elements in the scene would cause keying conflicts.

The screen should be positioned at a sufficient distance from the subject to prevent spill—light reflecting from the screen onto the subject—which causes color contamination that complicates keying. A minimum distance of 10-15 feet (3-5 meters) is recommended, though this varies based on the lens being used and the desired depth of field in the composite. The screen should be curved or angled slightly to prevent hot spots from direct lighting and to ensure even illumination across its entire surface.

For Australian productions working in studios, rental houses such as Stage One Studio in Sydney and Melbourne's Fox Studios provide professional chroma key facilities with properly calibrated lighting systems. These facilities offer dedicated green screen and blue screen stages with motorised rigging, ensuring consistent lighting across the screen surface. The cost for studio hire with chroma facilities ranges from AUD $800-2,000 per day depending on the facility and duration.

### Spill Suppression Techniques

Spill occurs when the color from the screen reflects onto the subject, particularly on hair and reflective surfaces. Preventing spill begins with proper screen lighting and subject distance, but additional suppression techniques are often necessary. Negative fill—placing black material opposite the key light—helps absorb reflected light from the screen. Careful positioning of the subject relative to the screen can also minimize spill, with subjects positioned at angles that reduce direct reflection.

In post-production, dedicated keying software such as DaVinci Resolve's Fusion, Boris FX Silhouette, and Pixelan's Spill Suppressor provide tools for removing remaining spill. These tools work by analyzing the color channels and selectively removing the screen color while preserving the original subject color. Advanced techniques involve creating precise masks for hair and fine detail, then applying different suppression levels to different areas of the image. The use of despill brushes and edge refinement tools allows for detailed correction of problem areas without affecting the surrounding image.

For productions requiring the highest quality composites, on-set VFX supervisors should capture reference frames with and without the subject present, allowing post-production to create custom spill suppression profiles for each specific lighting setup. This approach is particularly important for productions with complex hair work or reflective costumes where standard suppression techniques may produce artifacts.

---

## Tracking Markers and Reference Points

### Marker Types and Applications

Tracking markers provide the reference points that allow match-moving software to calculate camera movement and spatial relationships in a scene. The choice of marker type depends on the software being used, the nature of the shot, and the available surfaces for marker placement. Understanding the strengths and limitations of different marker systems ensures optimal tracking data for post-production.

Cross markers (X patterns) are among the most versatile and widely used tracking references. They provide clear directional information that helps tracking software determine orientation and scale. Cross markers should be placed at varying distances from the camera, with denser placement near the edges of frame and sparser placement in the center. The standard spacing is approximately one marker per square meter in the area of interest, with additional markers placed at closer intervals in areas of complex motion or where the camera moves significantly.

T markers (+ patterns) are preferred by some tracking systems because they provide unambiguous center points and clear directional information. They are particularly useful when the camera will be rotating around a center point or when precise spatial calculations are required. T markers can be created using tape on set or purchased as adhesive markers from production supply companies. ThePlus Studio Supply in Australia stocks a range of tracking markers suitable for all common applications.

Plus markers (grid patterns) offer the most information to tracking software, providing both center point and multiple directional references. They are particularly useful for lens distortion calibration and when working with software that requires precise grid references. Grid patterns are commonly used for technical shots where spatial accuracy is paramount, such as virtual set integration or product visualization.

### Marker Placement Strategies

Effective marker placement follows established principles that maximize tracking data quality while minimizing set interference. Markers should be placed on all primary surfaces that will be visible in the frame, including floors, walls, and any objects that might provide tracking reference. The camera's path should be considered when placing markers, ensuring that sufficient reference points are visible throughout the movement.

The density of marker placement should increase in areas of camera movement and decrease in static areas. For example, a dolly shot moving through a room requires denser floor marking than a static interview setup. When the camera will be orbiting a subject, markers should be placed in a 360-degree pattern around the subject rather than only in front. Australian VFX supervisors recommend marking the floor with a grid system for any shot involving significant camera movement, allowing post-production to reconstruct spatial relationships accurately.

Unwanted markers—those that would be visible in the final composite—should be carefully documented and removed or covered after tracking data is captured. Production notes should include detailed marker maps showing marker locations, types, and any special considerations for each setup. Photographs of marker placements from multiple angles provide valuable reference for post-production and help troubleshoot tracking issues before they become critical.

### Tracking Reference Photography

Beyond placed markers, comprehensive reference photography supports VFX work by documenting the shooting environment, lighting conditions, and scene details that may be needed in post-production. This reference material is invaluable when creating extensions, replacements, or modifications to the captured footage. Reference shots should include wide establishing views showing the full set, medium shots documenting lighting positions, and close-ups of any areas where VFX work will be performed.

HDR (High Dynamic Range) environment photography captures the ambient lighting of the location, allowing VFX artists to match added elements to the existing light. Spherical HDR captures using specialized panorama heads provide comprehensive lighting reference and are essential for productions integrating CGI elements. Professional HDR capture equipment is available from Australian rental houses including Group One in Sydney, with daily rental rates around AUD $300-500.

Lens metadata should be recorded for every shot, including focal length, aperture, focus distance, and any lens characteristics that might affect the image. This information allows post-production to accurately simulate the lens behavior in any CGI elements and ensures proper match to the photographed content. Many modern cameras embed this metadata in the file headers, but verification and backup documentation are always recommended.

---

## Lens Data and Camera Metadata Requirements

### Essential Metadata Elements

Complete camera metadata is fundamental to successful VFX integration. The metadata requirements begin with basic camera settings and extend through lens characteristics, timecode information, and motion data. Without comprehensive metadata, post-production cannot accurately integrate VFX elements or match the visual characteristics of filmed footage.

Timecode information must be continuous and accurately recorded for every take, allowing VFX elements to be precisely placed in the timeline and synchronized with other camera angles. Genlock and tri-level sync should be used when shooting with multiple cameras to ensure frame-accurate synchronization. Productions working with broadcast delivery requirements should pay particular attention to timecode continuity, as drops or jumps can complicate post-production workflows significantly.

Lens data encompasses the optical characteristics of the lens used for each shot. Essential information includes the focal length (in mm), aperture (f-stop), focus distance, and any lens-specific characteristics such as distortion, vignetting, or breathing. Zoom lenses should have their full range documented, including any known inconsistencies at specific focal lengths. This information allows VFX software to accurately simulate the lens characteristics when adding elements to the scene.

Camera movement data, where available, provides crucial information for match-moving and spatial reconstruction. Motion control systems and gyro-stabilized gimbals can output digital movement data that post-production can use to automate tracking calculations. The RED Komodo and ARRI Alexa Mini LF cameras commonly used in Australian productions support metadata output through their SDI and Ethernet connections, allowing real-time data capture to external recording systems.

### Lens Distortion and Calibration

Lens distortion affects all visual effects work, causing straight lines in the photographed scene to curve in ways that must be accounted for when integrating VFX elements. Different lens types exhibit different distortion characteristics: wide-angle lenses typically show barrel distortion, telephoto lenses may exhibit pincushion distortion, and anamorphic lenses introduce unique geometric distortions specific to their optical design.

Calibration targets should be shot for every lens used on a production, creating reference frames that allow post-production to measure and correct for distortion. Calibration involves photographing a grid pattern or specialized chart at multiple focus distances and apertures, capturing the lens's distortion characteristics across its operating range. This calibration data is then used in compositing software to remove distortion before adding VFX elements, ensuring that integrated elements match the photographed footage.

Many modern compositing applications include lens correction tools that can automatically remove common distortion patterns, but these tools require accurate calibration data to function properly. The Chart-supplied calibration targets from products like the DSC Labs ChromaDuMonde or Xyla clear all provide standardized reference patterns recognized by industry software. Australian suppliers including DVE Media Services stock a range of calibration charts suitable for different production requirements.

### Sensor Size and Aspect Ratio Considerations

The camera sensor size affects the field of view, depth of field, and noise characteristics of the captured image, all of which have implications for VFX integration. Productions should document the sensor mode used for each shot, as many cameras offer multiple sensor modes that change the effective image dimensions. The ARRI Alexa Mini LF, for example, offers Open Gate, 16:9, and other aspect ratios, each with different implications for VFX plate preparation.

Aspect ratio documentation is particularly important for productions delivering to multiple platforms with different aspect ratio requirements. A production shot in 2.39:1 (Scope) that will also be delivered in 16:9 requires careful planning to ensure that VFX elements are composed appropriately for both versions. The VFX plates should be prepared with sufficient extra image area (room for repositioning) to accommodate reframing for different aspect ratios without losing critical content.

Sensor sensitivity and noise characteristics affect the quality of keying and compositing operations. Lower-resolution sensors with larger pixels generally produce cleaner images that key more easily, while higher-resolution sensors may show more noise that must be addressed in post-production. Understanding these tradeoffs helps production make informed decisions about camera selection for VFX-intensive scenes.

---

## VFX Handoff Formats and Specifications

### EXR Sequence Specifications

OpenEXR (EXR) sequences represent the industry standard for VFX handoff, providing the flexibility and precision required for professional visual effects work. The EXR format supports multiple channels, high dynamic range, and various compression schemes, making it ideal for passing plates between facilities and preserving the maximum amount of image information through the post-production pipeline.

The standard specification for VFX plates uses 16-bit half-float precision, which provides sufficient dynamic range for most compositing operations while managing file sizes reasonably. For scenes requiring extreme dynamic range or precision work, full 32-bit float may be used, though this significantly increases storage and processing requirements. The ACES color space (Academy Color Encoding System) is the standard working color space for EXR delivery, ensuring consistent color handling across different software applications and facilities.

EXR compression options balance file size against read/write performance. The ZIP compression scheme provides good compression ratios with moderate computational cost, making it suitable for most applications. The DWAA and DWAB schemes (based on DCT compression) offer smaller file sizes but may introduce compression artifacts that are problematic for keying and color correction. For final delivery plates, uncompressed EXR or PIZ compressed EXR provides the highest quality.

### DPX Specifications

Digital Picture Exchange (DPX) format remains important for certain VFX workflows, particularly in film finishing and television commercial production. DPX files typically use 10-bit log encoding based on the Cineon curve, providing a wide dynamic range while maintaining reasonable file sizes. The format is widely supported across color correction systems, film recorders, and broadcast servers.

The specification for DPX delivery should include the color space (typically Cineon Log or S-Log for Sony cameras), bit depth (10-bit is standard, 8-bit is sometimes acceptable for less critical elements), and any specific transfer functions required by the delivery platform. Productions working with Australian post facilities should confirm the specific DPX requirements with the facility, as different workflows may have different specifications.

DPX sequences are commonly used for final delivery to broadcast and streaming platforms, where their robustness and wide acceptance across playout systems make them a reliable choice. However, for intermediate VFX work where multiple generations of processing will occur, EXR format is generally preferred due to its superior flexibility and precision.

### ProRes 4444 XQ for Review

Apple ProRes 4444 XQ provides a high-quality intermediate format suitable for review and approval processes, offering nearly lossless quality with manageable file sizes. This format preserves the full dynamic range of the camera original, making it suitable for color grading and VFX review, though it is not recommended as a delivery format for final VFX plates.

The ProRes 4444 XQ format supports up to 12-bit depth and maintains alpha channel integrity, making it useful for compositions with transparency. However, the format's limited color space support (Rec. 709 primary) means it is not suitable for ACES workflows or HDR deliveries. For review purposes in SDR workflows, ProRes 4444 XQ provides excellent quality and broad compatibility with review systems and client monitors.

Australian productions frequently use ProRes 4444 XQ for dailies processing and client review, as it provides a good balance between quality and file size. The format plays natively in QuickTime-compatible players and can be easily reviewed on set using iPads or laptops without specialized software. Final VFX handoff should still use EXR format to preserve the maximum amount of image information for finishing.

---

## Camera Metadata Requirements

### Timecode and Sync Information

Continuous, accurate timecode is essential for VFX integration, enabling precise synchronization between the main camera and any secondary cameras, audio recording, and VFX elements. Timecode must be recorded for every take and must not contain drops or jumps that would complicate post-production. Productions should establish a timecode protocol during pre-production, determining whether they will use free-run or record-run timecode and ensuring all departments follow the same standard.

Genlock synchronization should be used for multi-camera shoots to ensure frame-accurate synchronization between cameras. This is particularly important for VFX shots where elements from different cameras will be combined or where precise temporal alignment is required. Tri-level sync is the standard for HD production, while black burst is used for SD workflows. All cameras and recorders should be genlocked to the same source throughout the shooting day.

Ambient recording devices such as smart phones or dedicated audio recorders can provide valuable backup timecode reference, particularly for productions where the main camera timecode might be lost or corrupted. These auxiliary recordings should be timecode-synchronized at the start of each shooting day and clearly labeled with scene, take, and timecode information.

### Movement and Motion Data

Camera movement data, when available, significantly accelerates VFX tracking workflows by providing initial position and orientation information for match-moving calculations. Motion control rigs and gyro-stabilized gimbals can output detailed movement data through their control systems, which can be captured alongside the video feed and passed to post-production.

The Free-D protocol is an industry-standard format for transmitting camera tracking data in real-time. It includes camera position (X, Y, Z coordinates), orientation (pan, tilt, roll angles), and lens data (zoom, focus). This protocol is commonly used for AR and virtual studio applications, where the tracking data drives real-time graphics rendering. Understanding Free-D format helps ensure compatibility between on-set tracking systems and post-production workflows.

For productions without digital movement data, comprehensive on-set documentation provides the next best option. This includes measured camera positions, lens settings, and any known camera movements for each shot. Photographs of the camera position from multiple angles, including reference to fixed objects in the scene, give post-production starting points for manual tracking work.

### On-Set Documentation Standards

Thorough on-set documentation compensates for any gaps in digital metadata and provides context that helps post-production understand the creative intent and technical circumstances of each shot. Documentation should begin with shot logs that record the essential information for every take: camera position, lens, aperture, filter, lighting configuration, and any special circumstances that might affect post-production.

Photographs of each setup should include wide shots showing the overall scene arrangement, medium shots documenting lighting positions and screen placement, and close-ups of any VFX-relevant details. These photographs serve as reference when questions arise during post-production and help reconstruct setups when specific information is missing from digital records. Many productions assign a dedicated VFX photographer whose sole responsibility is documenting VFX-relevant setups.

Written notes from the VFX supervisor should describe the intended VFX work for each shot, any specific requirements or concerns, and any deviations from the planned approach. These notes become part of the production documentation and are invaluable for post-production when interpreting the creative intent behind specific shots or setups. Regular communication between on-set VFX supervisors and the post-production team ensures that expectations align and potential issues are identified early.

---

## Render Pipeline Workflows

### Nuke Compositing Pipeline

The Foundry Nuke represents the industry standard for compositing in high-end VFX production, offering a node-based workflow that provides precise control over every aspect of the compositing process. Nuke's workflow begins with importing the VFX plates, typically as EXR sequences, and establishing the project settings including resolution, frame rate, and color space. The node graph then builds progressively, with each node performing a specific operation on the image.

Keying operations in Nuke typically begin with the Primatte node for green screen or blue screen work, followed by edge refinement using Despill, Erode, and Blur nodes to clean up the key. Color correction nodes adjust the key color and contrast to improve separation, while merge nodes combine the keyed foreground with the background plate. The modular nature of Nuke's node system allows for non-destructive workflows where parameters can be adjusted at any point without affecting the underlying plates.

Nuke's 3D workspace provides tools for integrating CG elements, camera tracking, and projection workflows. The Axis and Camera nodes create 3D spaces where geometry can be placed and rendered, with the results composited back into the 2D image. This capability is essential for set extensions, replacements, and other work requiring 3D integration. The Render node outputs the final composite in whatever format is required, with the project file (.nk) preserved as an editable master.

### After Effects Workflows

Adobe After Effects provides a more accessible entry point for VFX compositing, particularly for motion graphics and simpler compositing tasks. While not as robust as Nuke for complex feature film VFX, After Effects offers excellent integration with other Adobe products and handles many broadcast and commercial VFX tasks effectively. The workflow centers on the composition timeline, where layers are stacked, timed, and modified using effects and animations.

After Effects supports EXR sequences through the inclusion of footage interpreted as EXR, though the handling is less sophisticated than in Nuke. Color space management requires careful attention, particularly when working across multiple applications. The project settings should match the delivery requirements, with color management configured to preserve the intended appearance through the output chain.

The integration between After Effects and Cinema 4D (via the Cineware plugin) or Element 3D provides 3D capabilities for motion graphics and simpler VFX work. However, for complex 3D integration work, Nuke's more sophisticated 3D tools are generally preferred. Many productions use After Effects for motion graphics elements that will be composited in Nuke, taking advantage of each application's strengths.

### Flame and Smoke Systems

Blackmagic Design's Flame and Smoke systems occupy the high end of the compositing market, offering real-time performance for commercial and broadcast finishing work. These systems are typically found in post-production houses handling high-volume commercial work, where the real-time feedback and fast iteration speed justify the significant hardware investment. The Flame system includes color correction, compositing, motion graphics, and finishing tools in an integrated package.

The Flame workflow emphasizes speed and interactivity, with a control surface that allows editors to make precise adjustments in real-time. The action timeline provides a visual workspace for compositing, while the colorist suite offers professional color grading tools. The system outputs directly to broadcast delivery formats, making it efficient for finishing work that will go immediately to air.

Australian post facilities with Flame systems include Method Studios in Sydney and The Embassy in Brisbane, both handling high-end commercial and broadcast work. The daily rate for Flame finishing typically ranges from AUD $2,000-5,000 depending on the facility and project scope. For productions with significant finishing requirements, these facilities offer comprehensive services from offline through final delivery.

---

## VFX Supervision on Set

### Role and Responsibilities

The VFX supervisor on set serves as the bridge between the production's creative vision and the practical requirements of achieving that vision through visual effects. This role encompasses technical consultation during setup, documentation of all VFX-relevant information, communication with the post-production VFX team, and quality control of all elements that will require post-production work. The supervisor ensures that VFX requirements are understood by all departments and that potential problems are identified and addressed before they become costly issues in post-production.

On-set supervision begins during pre-production, where the supervisor reviews scripts and storyboards to identify VFX requirements and develop shooting strategies that will facilitate post-production work. This early involvement allows the supervisor to recommend camera and lens selections, suggest practical effects alternatives, and plan for any specialized equipment or setups that will be needed. The supervisor's input helps ensure that the production captures everything needed for the intended VFX work.

During production, the VFX supervisor monitors all setups involving VFX elements, ensuring that proper documentation is captured and that the shooting approach will achieve the desired results. This includes verifying marker placement, checking lighting against the intended compositing approach, and reviewing takes for technical quality. The supervisor also identifies any additional shots or reference material that might be needed and communicates these requirements to the production.

### Communication Protocols

Effective VFX supervision requires clear communication channels between all parties involved in the production. The supervisor maintains contact with the post-production VFX team through daily reports that document all VFX-relevant activity, including setup details, takes captured, any issues encountered, and requirements for the next shooting day. These reports allow post-production to prepare for incoming material and identify any concerns that need to be addressed.

Daily video dailies should be made available to the VFX team as quickly as possible, allowing them to review the material and provide feedback before the next shooting day. For productions with remote VFX teams, cloud-based delivery systems allow near-real-time access to dailies regardless of location. Australian productions can leverage services like Aspera or Signiant for rapid file transfer, with typical costs around AUD $200-500 per day for high-bandwidth connectivity.

The supervisor should establish clear protocols for addressing problems or questions that arise during shooting. This includes identifying who has authority to make decisions about VFX-related issues, how those decisions are documented, and how they are communicated to all relevant parties. Regular production meetings should include VFX updates, ensuring that the entire production team understands the VFX status and any impacts on other departments.

---

## Conform Workflows for VFX Integration

### Offline to Online Conform

The conform process links the offline edit to the full-resolution camera original or VFX plates, creating a unified timeline that can be finished at full resolution. This process begins with the offline edit decision list (EDL), Cinema Decision List (CDL), or AAF/XML file from the editing system, which defines the sequence of shots, their in/out points, and any transitions or effects.

The conform process matches each edit point in the offline to the corresponding frame in the camera original or VFX plates. Modern editing and compositing systems can automate much of this matching using timecode and reel names, but manual intervention is often required to resolve discrepancies. The conformed sequence preserves all edits while providing access to full-resolution media for finishing.

For productions with VFX work, the conform must incorporate VFX plates as well as camera original. This requires coordination between the VFX house and the conform facility, ensuring that VFX shots are delivered in the correct format and timeline position. The VFX supervisor should provide detailed delivery specifications that specify exactly how VFX shots should be integrated into the timeline, including any required handles and the exact frame range for each shot.

### Version Control and Tracking

Managing multiple versions of VFX shots and conform iterations requires systematic version control. Each VFX shot should be identified with a unique identifier that indicates the shot, version, and revision. Standard naming conventions might use a format like "SEQ01_SH010_V02_R01" to indicate Sequence 1, Shot 10, Version 2, Revision 1. This systematic approach prevents confusion and ensures that the correct version is always used in the final output.

Version control extends to the conform itself, with each iteration of the conform saved as a separate version. The production should establish a versioning protocol that defines when new versions are created, how they are named, and how they are stored and archived. This is particularly important for client review processes where multiple iterations may be generated.

Tracking systems, whether simple spreadsheets or dedicated production management software, maintain the relationship between all versions and ensure that everyone is working from the current approved version. For complex VFX productions, database-driven tracking systems provide robust version control and help manage the complexity of multiple shots going through multiple revisions.

---

## Quality Control Checklists

### Technical QC Requirements

Before delivery, all VFX work should undergo thorough technical quality control to ensure that the output meets all technical requirements and is free of artifacts or errors. The QC process checks resolution and frame rate match the delivery specification, color space and gamma are correct, audio is synchronized and at the correct level, and there are no technical artifacts in the image.

The QC checklist should include verification of keying quality, with particular attention to edge softness, spill suppression, and color matching between foreground and background elements. Any artifacts introduced by the compositing process should be identified and corrected. Frame accuracy is critical—VFX shots should frame-match the surrounding picture precisely, with no visible jumping or misalignment.

For broadcast delivery, technical QC must also verify compliance with platform-specific requirements. Netflix, Amazon Prime Video, and other streaming platforms publish detailed technical specifications that must be met for delivery. Australian broadcast requirements include compliance with FreeviewPlus standards for HD delivery and particular requirements for audio loudness and metadata. Productions should obtain the current technical specifications from the delivery platform early in the process to ensure compliance.

### Creative Review and Approval

Creative approval follows technical QC, ensuring that the VFX work meets the creative expectations established during production. This process typically involves multiple review iterations, with feedback provided and revisions made until the work is approved. The approval process should be documented with sign-off from the authorized approver, typically the director or producer.

Review sessions should be conducted in a properly calibrated viewing environment to ensure accurate color judgment. Client monitors should be calibrated to broadcast standards, and the viewing environment should be controlled for ambient light. For remote reviews, color-managed streaming solutions can provide reasonably accurate color representation, though they cannot fully replace in-person review.

The approval process should identify specific notes for each revision, with clear direction about what changes are required. VFX supervisors should maintain records of all approval communications, including email chains and meeting notes, to document the approval history. This documentation protects the production if questions arise about approved work later in the process.

---

## Platform-Specific VFX Requirements

### Netflix VFX Specifications

Netflix has published detailed technical specifications for delivered content, including specific requirements for VFX work. These specifications cover resolution (typically 3840x2160 for 4K delivery, though some shows deliver 2K), frame rate (23.976, 25, or 29.97 depending on the production), color space (Rec. 709 for SDR, Rec. 2020/PQ for HDR), and delivery format (IMF or ProRes depending on the deliverable type).

Netflix requires that all VFX work be performed in the project's native resolution, with proper color space handling throughout the pipeline. The streamer不接受 upscaled or reframed content, meaning that all VFX plates must be delivered at the full intended resolution. Additionally, Netflix requires that VFX houses maintain adequate security protocols to protect unreleased content.

The Netflix partner help center provides detailed specifications and a validation tool that checks delivered content against requirements. Productions should run their deliverables through this validation tool before final delivery to catch any issues early. Failure to meet Netflix specifications can result in delivery rejection and costly re-delivery.

### Amazon Prime Video Technical Standards

Amazon Prime Video has its own technical requirements that differ slightly from Netflix. Amazon accepts both IMF and ProRes delivery formats, with specific requirements for each. The platform supports both SDR (Rec. 709) and HDR (Rec. 2020/PQ) delivery, with different specifications for each. Amazon's HDR requirements include specific maximum and minimum luminance levels that must be met.

For VFX delivery to Amazon, productions should obtain the current specification document from Amazon's technical operations team, as requirements may be updated. The document covers video specifications, audio requirements, subtitle and caption formats, and delivery procedures. Early engagement with Amazon's technical team helps ensure that deliverables meet requirements on the first submission.

### Australian Broadcast Requirements

Australian broadcast delivery through networks including Seven, Nine, Ten, and the ABC requires compliance with Australian Broadcast Corporation (ABC) and Commercial Television Australia (CTA) technical standards. These requirements include specific codec specifications (XDCAM HD422 or ProRes are commonly accepted), frame rate matching to the broadcast standard (25fps for PAL countries), and audio specifications conforming to Australian broadcast norms.

Australian delivery also requires compliance with ACMA (Australian Communications and Media Authority) requirements for broadcast content, including requirements for captions, accessibility features, and content ratings metadata. These requirements extend to VFX work, particularly for any graphics or text elements that will appear in the broadcast. Productions should confirm specific requirements with the broadcast network early in the process.

---

## Cost Implications and Budgeting

### VFX Budget Considerations

VFX budgeting requires understanding both the creative requirements and the technical approaches that will achieve them. The cost of VFX varies dramatically based on complexity, with simple beauty work costing hundreds of dollars per shot while complex creature work can cost tens of thousands per shot. Establishing realistic budgets during pre-production helps ensure that the intended VFX work can be completed within available resources.

The choice between practical effects and VFX often involves significant budget tradeoffs. Practical effects that are captured on set may require less post-production work, but they also limit the creative possibilities and can introduce on-set complications. Conversely, VFX offers unlimited creative possibilities but at significant cost. The most effective approach often combines practical and digital techniques, using practical elements where possible and VFX to enhance or extend what was captured on set.

Hidden costs in VFX production include data management and storage, color management systems, review and approval processes, and the time required for client feedback iterations. These costs can add 15-25% to the base VFX budget and should be factored into initial cost estimates. Australian productions should also consider the impact of exchange rate fluctuations when working with international VFX facilities.

### Cost-Saving Strategies

Several strategies can help manage VFX costs without compromising quality. Planning VFX work during pre-production allows for efficient shooting schedules that minimize the time required for VFX shots. Avoiding last-minute changes and rush deliveries significantly reduces costs. Clear, specific briefs to VFX houses reduce the back-and-forth that can inflate project costs.

The choice of VFX facility can significantly impact costs, with Australian facilities typically charging 20-40% less than comparable facilities in Los Angeles or London. However, the pool of facilities capable of handling complex feature-level VFX is smaller in Australia. Productions should evaluate the specific capabilities required and balance cost against the need for specialized expertise.

Managing client expectations and feedback is critical to controlling costs. Establishing clear approval processes and ensuring that feedback is consolidated and specific prevents unnecessary revisions. Productions should build contingency into their VFX budgets (typically 15-20%) to accommodate changes that inevitably arise during post-production.

---

## Software Pricing and Licensing

### Professional Compositing Software

**Nuke (The Foundry):**
- Nuke: $3,469/year subscription
- NukeX: $4,729/year subscription  
- Nuke Studio: $5,779/year subscription
- Monthly subscriptions available for select regions
- Source: foundry.com

**Boris FX Silhouette:**
- Standalone perpetual: $2,195 (increased from $1,995 in 2025)
- Plugin perpetual: $1,195
- Standalone subscription: $165/month or $875/year
- Plugin subscription: $103/month or $545/year
- Source: borisfx.com, toolfarm.com

**DaVinci Resolve Studio:**
- One-time purchase: $295 USD
- Free version available with limited features
- No subscription required
- Source: blackmagicdesign.com

### Cost Considerations

Annual software costs for VFX pipeline:
- Entry-level: DaVinci Resolve Studio ($295 one-time)
- Mid-range: Silhouette subscription ($545-875/year)
- Professional: NukeX ($4,729/year)
- Full pipeline: $10,000-15,000/year per workstation

---

## Related Knowledge Files

- [Color Grading Standards](color-grading-standards.md) - Color workflow integration with VFX
- [Editorial Workflows](editorial-workflows.md) - Offline editing and conform processes
- [Proxy Offline Editing](proxy-offline-editing.md) - Proxy workflows for VFX-intensive productions
- [Camera Tracking Systems](../graphics/camera-tracking-systems.md) - Integration with AR and virtual studio workflows
- [Graphics Render Engines](../graphics/graphics-render-engines.md) - Real-time rendering for VFX
