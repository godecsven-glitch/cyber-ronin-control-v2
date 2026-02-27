# Conform and Online Editing

## Overview

The conform and online editing process represents the critical bridge between the offline edit and final delivery, transforming the creative edit into broadcast-quality output. This process involves matching the offline edit to the highest-quality camera originals, integrating VFX shots, applying color correction and visual finishing, and preparing all elements for delivery to broadcast networks or streaming platforms. Understanding conform and online workflows ensures that productions achieve the highest quality final product while maintaining efficiency throughout the post-production process.

This document covers the technical aspects of conform and online editing, including the various file formats and protocols used, quality control procedures, and platform-specific delivery requirements. The information applies to television productions, feature films, commercials, and streaming content, with particular attention to Australian broadcast standards and international delivery requirements. Producers, post-production supervisors, and finishing editors will find this information essential for planning and executing successful conform and online workflows.

Modern conform and online workflows have evolved significantly with the transition to file-based production, offering greater flexibility and efficiency than the traditional tape-based workflows they replaced. However, this evolution has also introduced new challenges around color management, format compatibility, and data handling that require careful attention throughout the post-production process.

---

## EDL Format Specifications

### Edit Decision List Structure

The Edit Decision List (EDL) serves as the fundamental bridge between the offline edit and the conform process, documenting every edit point in the sequence. The EDL format, originally developed for tape-based post-production, defines source timecodes, destination timecodes, transition types, and reel assignments for each shot in the sequence. Understanding EDL structure is essential for anyone involved in the conform process, as it forms the foundation for matching offline edits to camera original material.

The CMX 3600 format remains the most widely supported EDL format, recognized by virtually all editing and conform systems. Each line in a CMX EDL represents a single edit or transition, with fields for the edit number, reel name, source timecode in/out, destination timecode in/out, and transition type. More recent EDL formats, including CMX 4500 and Avid's proprietary formats, add capabilities like motion effects and multiple audio tracks, but CMX 3600 remains the universal interchange format.

EDL creation from editing systems requires careful attention to reel naming conventions and timecode continuity. The reel names in the EDL must exactly match the reel names in the camera original media for automatic conform to work correctly. Productions should establish consistent naming conventions during production and communicate these to all departments involved in the post-production process. Common issues include camera card naming variations, footage that was copied or transcoded with different naming, and timecode discontinuities in the original camera files.

### EDL Processing and Cleanup

Before beginning the conform process, EDLs often require cleanup to address issues that arise from the offline editing process. Common EDL cleanup tasks include removing duplicate edits, correcting timecode errors, adjusting edit points for proper handle lengths, and consolidating edits from the same source clips. Automated cleanup tools in conform software can handle many of these tasks, but manual review remains essential for complex sequences.

Handle lengths—the extra frames before and after each edit point—are critical for color correction and finishing work. Standard practice is to include at least 10 frames of handle on each side of every edit, though this may vary based on the specific requirements of the project. The EDL should specify the required handle length, and conform operators should verify that all source clips have sufficient handles before beginning the conform process.

EDL processing also includes handling of transitions and motion effects. Dissolves, fades, and other transitions in the EDL must be mapped to the appropriate effects in the finishing system. Motion effects (speed changes, freeze frames, etc.) require additional processing and may need to be recreated in the finishing system or rendered as new media elements. The complexity of transition handling varies significantly between different conform systems, with some requiring manual recreation of complex transitions.

---

## XML Interchange Formats

### Premiere Pro XML

Adobe Premiere Pro XML (Final Cut Pro XML) provides a more sophisticated interchange format than EDL, preserving much more information about the edit including effects, transitions, audio mixer settings, and project metadata. This format allows for more automated conform workflows, as the finishing system can import the full sequence structure rather than reconstructing it from edit points alone.

The Premiere Pro XML format is actually an extension of the Final Cut Pro XML DTD, making it compatible with both Premiere Pro and Final Cut Pro editing systems. This interoperability makes it a popular choice for productions that may need to switch editing systems during post-production or that involve multiple post-production facilities using different software. The format supports multiple video and audio tracks, nested sequences, and a wide range of effects and transitions.

When exporting XML from Premiere Pro for conform, editors should ensure that all media is properly linked and that project settings (resolution, frame rate, color space) are correctly configured. The XML export dialog includes options for handling audio, video, and timecode, and productions should establish standard export settings that all editors follow. Common issues with XML conform include missing media files, incorrect timecode mapping, and incompatible effects that cannot be translated.

### DaVinci Resolve XML

DaVinci Resolve's XML format (Resolve XML) provides comprehensive project interchange capabilities, particularly useful for workflows that include DaVinci Resolve for color correction. The format preserves detailed color correction information, making it possible to import not just the edit but also the colorist's work from the offline editing system. This capability significantly reduces the time required for color correction in the online phase.

Resolve XML export is available from DaVinci Resolve itself, as well as from other editing systems that support the format. The integration between DaVinci Resolve and various editing systems through XML has made Resolve a popular choice for finishing workflows, as the XML import preserves the maximum amount of information from the offline edit. This is particularly valuable for projects with complex color grading that would be time-consuming to recreate.

When using Resolve XML for conform, the finishing colorist can often import the full color correction from the offline, then refine and enhance it for the final grade. This workflow is more efficient than starting from scratch and ensures that creative color decisions made during the offline phase are preserved. However, the colorist should review all imported grades carefully, as the color space and display transform differences between systems may require adjustment.

### Final Cut Pro XML

Apple Final Cut Pro X XML (fcpxml) represents the native interchange format for Final Cut Pro X projects. While earlier versions of Final Cut Pro used a proprietary format, FCP X introduced XML as the standard export format, enabling interchange with other applications. However, fcpxml is not directly compatible with other systems in the same way as older Final Cut Pro XML, and some functionality may be lost in translation.

The fcpxml format includes sophisticated metadata handling, including keywords, ratings, and role-based organization of clips. This metadata can be valuable in conform workflows, helping to organize and manage the large volume of media that may be involved. However, the metadata structure in fcpxml differs significantly from other formats, and conform systems may handle it differently.

For productions that began editing in Final Cut Pro X and will finish in another system, careful planning of the export workflow is essential. This includes ensuring that all media is properly referenced, that project settings match the delivery requirements, and that any FCP X-specific effects or transitions are documented for manual recreation if necessary. Many finishing facilities have established workflows for handling FCP X exports and can advise on best practices.

---

## AAF Workflows

### Advanced Authoring Format Overview

The Advanced Authoring Format (AAF) provides a more comprehensive interchange format than EDL or XML, designed specifically for professional post-production workflows. AAF preserves detailed information about edits, effects, transitions, audio mixing, and metadata, making it the preferred format for complex productions that require maximum fidelity in the interchange process. The format is particularly strong in audio handling, making it valuable for projects with complex audio post-production requirements.

AAF files are binary format, unlike the text-based EDL and XML formats, which has implications for interchange workflows. Binary formats can be more compact and efficient but require specific software to read and write. Most professional editing and finishing systems support AAF import and export, though the level of support varies. Productions should verify AAF compatibility between all systems involved in the conform workflow.

The complexity of AAF files can be both an advantage and a challenge. The rich information preserved in AAF can automate much of the conform process, but it can also introduce complications when the target system interprets the data differently than the source system. Careful testing and validation of AAF workflows before beginning the actual conform is recommended for complex projects.

### AAF for Audio Post-Production

AAF's strongest capability is audio handling, making it the format of choice for projects with significant audio post-production. The format supports multiple audio tracks, panning, gain, and effect automation, as well as audio metadata like sample rate and bit depth. This information can be transferred to audio post-production systems like Pro Tools, ensuring that the mixer's work in the offline is preserved through the finishing process.

The audio interchange workflow typically involves exporting an AAF from the editing system, importing it into Pro Tools, and then linking to the high-quality audio files from the conform. The AAF provides the edit structure and any basic mixing that was done in the edit, while the audio post-production system handles the full mix. This workflow is particularly valuable for projects with complex audio, such as feature films and television dramas.

When exporting AAF for audio post-production, editors should ensure that all audio tracks are properly configured with the correct roles and assignments. The AAF export settings should match the audio post-production system's requirements, including sample rate, bit depth, and file format. Australian post-production facilities typically work at 48kHz/24-bit, matching international broadcast standards.

---

## Reel Assembly and Version Control

### Reel Assembly Standards

Reel assembly refers to the organization of source material into the conformed timeline, ensuring that each shot is pulled from the correct camera original with the appropriate timecode relationship. In file-based workflows, the concept of "reels" has evolved from physical tape reels to logical groupings of media files, but the principle of systematic organization remains essential for efficient conform.

The assembly process begins with organizing all source media by camera and card, creating a logical structure that the conform software can navigate. This organization should follow consistent naming conventions established during production, making it easy to locate any piece of source media quickly. Production documentation, including camera reports and script notes, should clearly indicate which camera original contains each shot used in the offline edit.

Modern non-linear editing systems handle much of this organization automatically, but conform operators should verify that the organization is correct before beginning the actual conform. Issues with media organization are among the most common causes of conform problems and delays. Taking time to verify and, if necessary, reorganize the source media before beginning the conform saves significant time in the long run.

### Version Control Protocols

Professional post-production requires systematic version control to manage the multiple iterations that a project goes through. Version control protocols define how versions are named, stored, and tracked throughout the post-production process. Clear version control prevents confusion about which version is current and ensures that all team members are working from the same baseline.

The standard versioning scheme uses a three-part identifier: version number, revision number, and optionally, a client or date identifier. For example, "v01_r01" indicates version one, revision one, while "v02_r03_client" indicates version two, revision three, client version. This systematic approach makes it easy to track the evolution of a project and to reference specific versions in communication.

Version control extends to all deliverables, including the conformed sequence, color correction grades, VFX shots, and final outputs. Each version should be clearly labeled and stored in a logical location that all team members can access. Archived versions should be preserved in a secure location, with clear documentation of what each version contains and any issues that were addressed in later revisions.

---

## Quality Control Procedures

### Audio Sync Verification

Audio synchronization is one of the first and most critical quality control checks in the conform process. Even a single frame of audio sync error is immediately apparent to viewers and can render a deliverable unacceptable. The QC process must verify that every shot is perfectly synchronized, with no drift or offset between video and audio.

Automated sync detection tools in modern editing and finishing systems can quickly identify sync issues by analyzing audio waveforms. These tools compare the audio from different cameras or recording devices and can detect even subtle synchronization problems. However, automated tools should be supplemented with manual spot checks, particularly for shots with distinctive audio features that the automated tools can easily match.

For productions with production sound that was recorded separately from camera, sync verification is more complex. The production sound must be synced to the camera original using the scratch audio or external timecode as a reference. This sync process should be verified manually for every shot, as sync drift can occur even with professional production sound equipment.

### Color Continuity Checks

Color continuity verification ensures that all shots in a sequence match in terms of exposure, white balance, and color grading. While the color correction phase will address overall continuity, the QC process should identify any shots that have significant color discrepancies that might indicate shooting or processing errors. Catching these issues early allows them to be addressed before the color correction phase begins.

The QC process should compare each shot to its neighbors in the timeline, looking for obvious jumps in exposure or color temperature. Notes should be made of any shots that require attention, and these notes should be communicated to the colorist before the color correction phase begins. Shots with severe continuity issues may need to be sent back for additional color work or, in extreme cases, may need to be reshot.

For productions with multiple camera setups or that shot over multiple days, color continuity issues are more likely. The QC process should pay particular attention to shots that were captured under different lighting conditions or with different camera configurations. Careful documentation of shooting conditions during production helps the QC process identify potential issues.

### Legal and Clearance Verification

The QC process should include verification of all legal and clearance requirements, ensuring that all content in the final deliverable is cleared for the intended use. This includes music licenses, talent releases, footage clearances (for any archival or third-party footage), and any other rights-related matters. The conform process provides an opportunity to verify that all cleared content is properly included and that no unauthorized content has crept into the sequence.

Music clearance is particularly important, as the penalties for using unlicensed music can be severe. The QC process should verify that the music in the final sequence matches the cleared music, with no unauthorized changes or additions. Any music notes or changes made during editing should be verified against the original clearance agreements.

Talent releases should be verified for all on-screen talent, ensuring that releases cover the intended use of the content. This is particularly important for commercials and content that will be distributed internationally, where release requirements may vary. The legal department or production counsel should be consulted if there are any questions about clearance status.

---

## Online Editing vs Offline Editing

### Understanding the Workflow Split

The division between offline and online editing evolved from the technical constraints of film and tape-based post-production, where the offline phase was used to create an edit using low-quality copies, and the online phase recreated the edit at full quality. While file-based production has blurred this distinction, the workflow split remains valuable for managing the complex requirements of modern post-production.

The offline phase focuses on the creative edit, working with low-resolution proxy files that can be manipulated quickly without the processing overhead of high-resolution camera original. The offline editor works with the story, pacing, and creative choices, creating the edit that will define the final product. This work is typically done in DaVinci Resolve, Adobe Premiere Pro, or Avid Media Composer, using formats that balance quality and performance.

The online phase recreates the edit using the full-resolution camera original, applying color correction, adding graphics and VFX, and preparing the final output. This phase requires the full resolution and color information from the camera original, as well as access to all VFX shots and graphics. The online editor ensures that every technical aspect of the final product meets broadcast standards.

### Modern Integrated Workflows

Modern post-production increasingly uses integrated workflows that blur the traditional offline/online split, with many projects completing the entire process in a single system like DaVinci Resolve. These integrated workflows can be more efficient, as the conform is handled internally and the colorist has direct access to all the original media. However, they require careful planning and system configuration to work effectively.

The integrated workflow is particularly effective for projects with straightforward conform requirements and color correction that can be completed in a single pass. For more complex projects, particularly those with significant VFX work or complex graphics, the traditional split workflow may still be more efficient, as it allows different specialists to work on their respective elements in parallel.

Australian post-production facilities offer both integrated and split workflows, with the choice typically depending on project requirements and budget. Productions should discuss their specific needs with the post-production supervisor to determine the most appropriate workflow for their project.

---

## Mastering and HDR Delivery

### HDR vs SDR Workflows

High Dynamic Range (HDR) delivery has become increasingly important as consumer displays capable of HDR have become ubiquitous. HDR workflows require additional consideration during the conform and online phase, as the colorist must create versions for both HDR and Standard Dynamic Range (SDR) delivery. Understanding the differences between these workflows is essential for modern post-production.

HDR provides a wider range of luminance and color than SDR, allowing for more vivid and lifelike images. However, not all content is currently delivered in HDR, and SDR versions remain necessary for many distribution channels. The colorist typically creates the HDR grade first, then creates an SDR version that maintains the creative intent while fitting within the narrower SDR range. This process, called tone mapping, requires careful attention to preserve the relationship between highlights and shadows.

The two main HDR formats in current use are HDR10 (which uses the PQ transfer function and Rec. 2020 color gamut) and HLG (Hybrid Log-Gamma, which is backward-compatible with SDR). Different platforms require different formats: Amazon Prime Video accepts both HDR10 and HLG, while Netflix requires HDR10. Broadcasters in Australia are gradually introducing HDR, with the ABC currently broadcasting some content in HLG.

### Mastering Workflows

The mastering phase creates the final output files in all required formats and resolutions. This includes the primary deliverable (typically the highest quality version), as well as any compressed versions for review or streaming delivery. The mastering supervisor ensures that all technical specifications are met and that the output is free of errors.

Mastering includes creation of both video and audio deliverables, with separate masters for each language version or distribution channel. The process requires careful attention to detail, as errors in the master can be costly to correct after distribution has begun. Quality control of the master should include verification of all versions, with particular attention to any differences between versions.

For complex projects with multiple deliverables, automated mastering tools can significantly speed the process. DaVinci Resolve's deliver function, for example, can create multiple outputs in a single operation, applying different settings for each output. This automation reduces the risk of errors that can occur with manual output creation.

---

## Archive and Asset Management

### Archive Preparation

Proper archive preparation ensures that all project assets are preserved for future use, whether for re-editing, remastering, or legal requirements. The archive should include all source media, project files, conform information, color correction data, and any other elements that might be needed in the future. This is a critical but often overlooked aspect of post-production.

The archive should be organized in a logical structure that allows easy retrieval of any element. Standard practice is to create a folder structure that mirrors the post-production workflow, with separate folders for source media, projects, renders, and documentation. Each folder should be clearly labeled and include a manifest that documents its contents.

Archive media should be chosen for long-term reliability, with LTO (Linear Tape-Open) tape being the industry standard for professional archives. Cloud-based archive solutions are increasingly popular, offering off-site redundancy and easy access. Australian productions should consider both local and cloud archives, ensuring that assets are protected against both local disasters and broader regional events.

### Project Asset Documentation

Comprehensive documentation of all project assets is essential for future use of archived material. This documentation should include media inventories (listing all source material with timecodes and descriptions), project notes (detailing the creative and technical decisions made during post-production), and any relevant correspondence (approvals, change requests, etc.).

The documentation should also include technical information about the assets, such as codec specifications, color space, resolution, and any special handling requirements. This information is essential for anyone who needs to use the archived material in the future, ensuring that the material can be properly integrated into new workflows.

Many production companies use dedicated asset management systems to track their media libraries. These systems provide database-driven organization, search capabilities, and workflow integration that make it easy to locate and retrieve archived material. For productions with significant archives, investing in such a system can pay dividends in efficiency and asset utilization.

---

## Platform-Specific Conform Requirements

### Netflix Delivery Requirements

Netflix has specific technical requirements for delivered content that must be met for acceptance. These requirements cover video specifications (resolution, frame rate, codec), audio specifications (channel configuration, loudness), and metadata requirements. Productions delivering to Netflix must carefully review the current requirements and ensure that their conform and online workflow produces compliant output.

Netflix requires IMF (Interoperable Master Format) delivery for most content, with specific composition specifications that define the included tracks and their characteristics. The IMF format is designed for interchange, ensuring that the delivered content will play correctly on Netflix's systems. Compliance with IMF requirements must be verified before delivery.

The Netflix partner help center provides detailed specifications and a validation tool that checks delivered content against requirements. Productions should run their deliverables through this validation tool before final delivery to catch any issues early. The validation tool checks for technical compliance, not creative content, so it does not replace careful quality control.

### Amazon Prime Video Specifications

Amazon Prime Video has its own technical requirements that differ in some respects from Netflix. Amazon accepts both IMF and ProRes delivery, with specific requirements for each format. The platform supports both SDR and HDR delivery, with different specifications for each. Productions should obtain the current Amazon technical specifications and ensure that their workflow produces compliant output.

Amazon's quality control process includes both technical validation and content review. Technical validation checks that the delivered files meet all specifications, while content review verifies that the content is appropriate for the platform. Deliverables that fail either check will be rejected and must be corrected before acceptance.

### Australian Broadcast Standards

Australian broadcast delivery requires compliance with the technical standards set by the Commercial Television Australia (CTA) and the Australian Broadcast Corporation (ABC). These standards cover video and audio specifications, as well as requirements for subtitles, closed captions, and accessibility features. Productions delivering to Australian broadcasters must ensure compliance with these requirements.

The CTA Technical Standards CT-1 specifies requirements for HD television production and distribution in Australia. Key requirements include 1920x1080 resolution, 25fps frame rate (matching the PAL standard), and specific audio configurations. The standards also specify requirements for loudness measurement and control, ensuring consistent audio levels across programs.

ABC delivery requirements are specified in the ABC Technical Production Guidelines, available from the ABC's technical operations department. These requirements cover everything from technical specifications to content metadata and must be carefully followed for delivery to be accepted. Australian post-production facilities are familiar with these requirements and can advise on compliance.

---

## Related Knowledge Files

- [Color Grading Standards](color-grading-standards.md) - HDR and SDR grading workflows
- [Editorial Workflows](editorial-workflows.md) - Offline editing best practices
- [VFX Workflows](vfx-workflows.md) - VFX integration in conform
- [Proxy Offline Editing](proxy-offline-editing.md) - Proxy workflows for efficient editing
- [Broadcast Delivery Standards](../broadcast/delivery-standards.md) - Platform-specific requirements
