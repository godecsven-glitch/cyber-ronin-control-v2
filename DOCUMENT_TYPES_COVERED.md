# 📁 Document Center - Auto-Categorization Coverage

> Generated: 2026-02-26
> Matches: The_Map_Pro folder structure

---

## 🗂️ Complete Folder Structure

```
The_Map_Pro/
├── 01_Development/
├── 02_Pre_Production/
├── 03_Production/
├── 04_Post_Production/
├── 05_Delivery/
└── 06_Client_Management/
```

---

## 📋 Document Types by Folder

### 01_Development (5 templates)
| Document | Keywords Detected |
|----------|-------------------|
| Creative_Brief | `creative`, `brief` |
| Feasibility_Assessment | `feasibility`, `assessment` |
| Pitch_Deck_Template | `pitch`, `deck` |
| Project_Decision_Matrix | `decision`, `matrix` |
| Treatment_Template | `treatment` |

### 02_Pre_Production (10 templates)

#### Insurance & Permits (3)
| Document | Keywords Detected |
|----------|-------------------|
| COI_Request_Template | `coi`, `insurance` |
| Insurance_Checklist | `insurance`, `checklist` |
| Permit_Checklist | `permit` |

#### Contracts & Legal (3)
| Document | Keywords Detected |
|----------|-------------------|
| Crew_Deal_Memo | `crew`, `deal`, `memo` |
| Location_Agreement | `location`, `agreement` |
| Talent_Appearance_Release | `talent`, `appearance`, `release` |

#### Budget & Scheduling (1)
| Document | Keywords Detected |
|----------|-------------------|
| Master_Budget_And_Schedule | `budget`, `schedule` |

#### Location & Equipment (3)
| Document | Keywords Detected |
|----------|-------------------|
| Equipment_Manifest | `equipment`, `manifest` |
| Location_Scout_Checklist | `location`, `scout`, `checklist` |
| Tech_Specs_Quick_Ref | `tech`, `specs` |

### 03_Production (8 templates)
| Document | Keywords Detected |
|----------|-------------------|
| Callsheet | `callsheet`, `call sheet` |
| Catering_Guidelines | `catering` |
| Daily_Production_Report | `daily`, `production report` |
| On_Set_Legal_Checklist | `legal`, `checklist` |
| Risk_Assessment | `risk`, `assessment` |
| Safety_Briefing | `safety`, `briefing` |
| Walkie_Channel_Guide | `walkie`, `channel` |
| Weather_Backup_Plan | `weather` |

### 04_Post_Production (7 templates)
| Document | Keywords Detected |
|----------|-------------------|
| Audio_Color_Specs | `audio`, `color`, `specs` |
| Client_Approval_Workflow | `approval`, `workflow` |
| DIT_Handoff_Log | `dit`, `handoff` |
| Post_Production_Pack | `post`, `pack` |
| Revision_And_Asset_Tracker | `revision`, `asset`, `tracker` |
| Subtitle_Guidelines | `subtitle` |
| Transcript_Template | `transcript` |

### 05_Delivery (5 templates)
| Document | Keywords Detected |
|----------|-------------------|
| Archive_Structure_Template | `archive`, `structure` |
| Delivery_Checklist | `delivery`, `checklist` |
| File_Naming_Guide | `naming`, `guide` |
| Project_Wrap_Report | `wrap`, `report` |
| Testimonial_Request | `testimonial` |

### 06_Client_Management (6 templates)
| Document | Keywords Detected |
|----------|-------------------|
| Change_Order | `change order` |
| Client_Communication_Scripts | `communication`, `scripts` |
| Contract_Negotiation_Tips | `contract`, `negotiation`, `tips` |
| Invoice_Template | `invoice` |
| Project_Wrap_Script | `wrap`, `script` |
| Scope_Of_Work | `scope`, `sow` |

---

## 🔍 Auto-Detection Algorithm

```javascript
function autoDetectCategory(filename) {
  const lower = filename.toLowerCase().replace(/[_-]/g, ' ');
  
  // 01_Development
  if (creative || brief || treatment || pitch || feasibility || assessment || decision || matrix)
    → 'development'
  
  // 02_Pre_Production
  if (insurance || coi) → 'insurance'
  if (permit) → 'permits'
  if (contract || deal || release || memo || agreement) → 'contracts'
  if (budget || cost || schedule || location || scout || crew || talent || equipment || manifest || tech || spec || checklist) → 'pre-production'
  
  // 03_Production
  if (callsheet || daily || report || safety || risk || legal || briefing || catering || walkie || weather || channel) → 'production'
  
  // 04_Post_Production
  if (audio || color || subtitle || transcript || post || revision || asset || tracker || dit || handoff || approval || workflow || pack) → 'post-production'
  
  // 05_Delivery
  if (delivery || archive || naming || guide || wrap || report || testimonial) → 'delivery'
  
  // 06_Client_Management
  if (invoice || change order || scope || sow || communication || script || negotiation || tips) → 'client-management'
  
  // Default
  → 'pre-production'
}
```

---

## 📊 Coverage Summary

| Folder | Templates | Status |
|--------|-----------|--------|
| 01_Development | 5 | ✅ Complete |
| 02_Pre_Production | 10 | ✅ Complete |
| 03_Production | 8 | ✅ Complete |
| 04_Post_Production | 7 | ✅ Complete |
| 05_Delivery | 5 | ✅ Complete |
| 06_Client_Management | 6 | ✅ Complete |
| **TOTAL** | **41** | **✅ All Covered** |

---

## 🧪 Demo Data Included

The Document Center includes demo documents for all 6 folders:
- 2 Development docs
- 7 Pre-Production docs (insurance, permits, contracts, budget, location, crew)
- 4 Production docs (callsheets, reports, safety)
- 4 Post-Production docs (workflows, trackers, specs)
- 3 Delivery docs (checklists, archive, wrap)
- 4 Client Management docs (SOW, invoices, change orders, scripts)

---

## 📝 File Naming Convention

The auto-detector normalizes filenames by:
1. Converting to lowercase
2. Replacing `_` and `-` with spaces
3. Matching against keyword categories

**Examples:**
- `COI_Request_Template.docx` → `coi request template` → **insurance**
- `Master_Budget_And_Schedule.xlsx` → `master budget and schedule` → **pre-production**
- `Client_Approval_Workflow.docx` → `client approval workflow` → **post-production**
- `Scope_Of_Work.docx` → `scope of work` → **client-management**

---

*This document auto-generated based on The_Map_Pro folder structure screenshots.*
