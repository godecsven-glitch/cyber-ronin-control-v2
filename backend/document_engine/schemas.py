"""Pydantic schemas for all 41 document templates.

Organized by folder:
- 01_Development (5)
- 02_Pre_Production (10)
- 03_Production (8)
- 04_Post_Production (7)
- 05_Delivery (5)
- 06_Client_Management (6)
"""

from datetime import date, datetime
from typing import Literal, Optional, List
from pydantic import BaseModel, Field
import uuid


# ============================================================================
# BASE SCHEMAS
# ============================================================================

class DocumentTemplate(BaseModel):
    """Base template metadata."""
    id: str
    name: str
    folder: str  # development, pre-production, etc.
    category: str  # INSURANCE, CONTRACT, etc.
    description: str
    icon: str = "📄"
    has_form: bool = True
    can_upload: bool = True


class GeneratedDocument(BaseModel):
    """Result of document generation."""
    id: uuid.UUID
    template_id: str
    title: str
    html_content: str
    pdf_url: Optional[str]
    created_at: datetime
    created_by: str
    project_id: Optional[uuid.UUID]


class DocumentAIAnalysis(BaseModel):
    """AI analysis of uploaded document."""
    detected_type: str
    confidence: float
    extracted_fields: dict
    suggested_template: str
    formatting_issues: List[str]


# ============================================================================
# 01_DEVELOPMENT (5 Templates)
# ============================================================================

class CreativeBriefForm(BaseModel):
    """Creative Brief - Project concept and vision."""
    project_name: str = Field(..., description="Project title")
    client_name: str = Field(..., description="Client/brand name")
    
    # Background
    background: str = Field(..., description="Project background and context")
    objectives: List[str] = Field(default=[], description="Key objectives")
    
    # Creative
    target_audience: str = Field(..., description="Who is this for?")
    key_message: str = Field(..., description="Main message to convey")
    tone_style: str = Field(..., description="Tone and style guidelines")
    
    # Deliverables
    deliverables: List[str] = Field(default=[], description="What will be delivered")
    formats_needed: List[str] = Field(default=[], description="Video, print, digital, etc.")
    
    # Logistics
    budget_range: Optional[str] = None
    timeline: Optional[str] = None
    mandatories: List[str] = Field(default=[], description="Must-haves")
    
    # References
    visual_references: List[str] = Field(default=[], description="Inspiration links")
    competitor_references: List[str] = Field(default=[])


class FeasibilityAssessmentForm(BaseModel):
    """Feasibility Assessment - Can we do this project?"""
    project_title: str
    assessment_date: date
    
    # Technical Feasibility
    technical_requirements: str
    equipment_needed: List[str]
    location_challenges: Optional[str] = None
    special_effects: Optional[str] = None
    
    # Budget Feasibility
    estimated_budget: float
    funding_source: str
    cost_breakdown: dict
    
    # Timeline Feasibility
    proposed_start: date
    proposed_end: date
    key_milestones: List[dict]
    
    # Risk Assessment
    potential_risks: List[str]
    mitigation_strategies: List[str]
    
    # Recommendation
    is_feasible: bool
    feasibility_notes: str
    alternatives: Optional[str] = None


class PitchDeckForm(BaseModel):
    """Pitch Deck - For presenting to clients/investors."""
    deck_title: str
    company_name: str
    presenter_name: str
    presentation_date: date
    
    # Content sections
    problem_statement: str
    solution: str
    unique_value: str
    market_opportunity: str
    
    # Visuals
    hero_image_url: Optional[str] = None
    video_teaser_url: Optional[str] = None
    
    # Team & Credibility
    team_highlights: List[dict]  # name, role, achievement
    past_work: List[dict]  # project, client, result
    
    # Financials
    investment_ask: Optional[float] = None
    use_of_funds: Optional[str] = None
    projected_roi: Optional[str] = None
    
    # Call to action
    next_steps: str
    contact_info: dict


class ProjectDecisionMatrixForm(BaseModel):
    """Project Decision Matrix - Evaluate which projects to take."""
    project_name: str
    evaluation_date: date
    evaluator: str
    
    # Criteria Scores (1-10)
    criteria_scores: dict = Field(default={
        "creative_potential": 0,
        "budget_adequacy": 0,
        "timeline_realistic": 0,
        "team_availability": 0,
        "client_relationship": 0,
        "portfolio_value": 0,
        "profit_margin": 0,
        "strategic_fit": 0
    })
    
    # Weights
    criteria_weights: dict = Field(default={
        "creative_potential": 1.5,
        "budget_adequacy": 1.0,
        "timeline_realistic": 1.0,
        "team_availability": 1.0,
        "client_relationship": 0.8,
        "portfolio_value": 1.2,
        "profit_margin": 1.0,
        "strategic_fit": 1.0
    })
    
    # Notes
    criteria_notes: dict = Field(default={})
    
    # Decision
    total_score: Optional[float] = None
    threshold_score: float = 60.0
    decision: Optional[Literal["ACCEPT", "DECLINE", "NEGOTIATE"]] = None
    decision_rationale: Optional[str] = None


class TreatmentForm(BaseModel):
    """Treatment - Visual and narrative plan for the project."""
    project_title: str
    treatment_date: date
    director: str
    
    # Story
    synopsis: str
    narrative_arc: str
    key_scenes: List[dict]  # scene_number, description, visual_approach
    
    # Visual Style
    visual_style: str
    color_palette: str
    camera_movement: str
    lighting_approach: str
    
    # Audio
    music_direction: str
    sound_design: str
    voice_over: Optional[str] = None
    
    # References
    film_references: List[str]
    image_moodboard_urls: List[str]
    
    # Technical
    aspect_ratio: str = "16:9"
    frame_rate: str = "24fps"
    suggested_format: str


# ============================================================================
# 02_PRE_PRODUCTION (10 Templates)
# ============================================================================

class COIRequestForm(BaseModel):
    """Certificate of Insurance Request."""
    production_company: str
    production_title: str
    
    # Insurance Requirements
    general_liability: dict = Field(default={
        "required": True,
        "amount": 2000000,
        "notes": ""
    })
    workers_comp: dict = Field(default={
        "required": True,
        "amount": 1000000,
        "notes": ""  
    })
    equipment_coverage: Optional[dict] = None
    errors_omissions: Optional[dict] = None
    
    # Production Details
    shoot_dates: List[date]
    shoot_locations: List[str]
    crew_size: int
    
    # Vendors to request from
    vendors: List[dict] = Field(default=[], description="Name, email, type")
    
    deadline: date
    additional_requirements: Optional[str] = None


class InsuranceChecklistForm(BaseModel):
    """Insurance Coverage Checklist."""
    production_name: str
    insurance_broker: str
    policy_number: Optional[str] = None
    
    coverage_items: List[dict] = Field(default=[
        {"item": "General Liability", "required": True, "confirmed": False, "notes": ""},
        {"item": "Workers Compensation", "required": True, "confirmed": False, "notes": ""},
        {"item": "Equipment Coverage", "required": True, "confirmed": False, "notes": ""},
        {"item": "Auto Liability", "required": False, "confirmed": False, "notes": ""},
        {"item": "E&O Insurance", "required": False, "confirmed": False, "notes": ""},
        {"item": "Umbrella Policy", "required": False, "confirmed": False, "notes": ""},
    ])
    
    confirmed_by: Optional[str] = None
    confirmed_date: Optional[date] = None


class LocationAgreementForm(BaseModel):
    """Location Agreement - Contract with location owner."""
    production_company: str
    production_title: str
    
    # Location Details
    location_name: str
    location_address: str
    location_type: str  # residential, commercial, public, etc.
    owner_name: str
    owner_contact: dict  # phone, email
    
    # Shoot Details
    shoot_dates: List[date]
    shoot_times: str  # e.g., "08:00 - 20:00"
    areas_accessed: List[str]
    crew_size: int
    
    # Financial
    location_fee: float
    security_deposit: Optional[float] = None
    payment_terms: str
    
    # Terms
    insurance_requirement: str
    damage_protection: str
    cancellation_policy: str
    
    # Signatures
    owner_signature: Optional[str] = None
    producer_signature: Optional[str] = None
    date_signed: Optional[date] = None


class LocationScoutChecklistForm(BaseModel):
    """Location Scout Checklist."""
    scout_date: date
    scout_name: str
    
    location_name: str
    location_address: str
    contact_person: str
    contact_phone: str
    
    # Scouting Details
    photos_taken: List[str] = Field(default=[])  # URLs
    
    checklist_items: List[dict] = Field(default=[
        {"category": "Power", "item": "Adequate power available?", "status": None, "notes": ""},
        {"category": "Power", "item": "Distro location identified?", "status": None, "notes": ""},
        {"category": "Access", "item": "Truck parking available?", "status": None, "notes": ""},
        {"category": "Access", "item": "Load-in path clear?", "status": None, "notes": ""},
        {"category": "Sound", "item": "Ambient noise level acceptable?", "status": None, "notes": ""},
        {"category": "Sound", "item": "Air traffic noted?", "status": None, "notes": ""},
        {"category": "Light", "item": "Sun direction mapped?", "status": None, "notes": ""},
        {"category": "Permits", "item": "Permits required?", "status": None, "notes": ""},
        {"category": "Facilities", "item": "Bathroom access?", "status": None, "notes": ""},
        {"category": "Facilities", "item": "Catering area available?", "status": None, "notes": ""},
        {"category": "Safety", "item": "Hazards identified?", "status": None, "notes": ""},
        {"category": "Safety", "item": "Nearest hospital noted?", "status": None, "notes": ""},
    ])
    
    overall_suitability: Optional[Literal["EXCELLENT", "GOOD", "FAIR", "POOR"]] = None
    recommendations: Optional[str] = None


class MasterBudgetForm(BaseModel):
    """Master Budget And Schedule."""
    project_name: str
    budget_prepared_by: str
    budget_date: date
    
    # Budget Summary
    total_budget: float
    contingency_percentage: float = 10.0
    contingency_amount: Optional[float] = None
    
    # Detailed Line Items
    line_items: List[dict] = Field(default=[], description=[
        {"category": "Pre-Production", "items": [
            {"description": "Creative Development", "budget": 0.0, "actual": 0.0},
            {"description": "Location Scouting", "budget": 0.0, "actual": 0.0},
            {"description": "Casting", "budget": 0.0, "actual": 0.0},
        ]},
        {"category": "Production Labor", "items": [
            {"description": "Director", "budget": 0.0, "actual": 0.0, "days": 0},
            {"description": "DP/Cinematographer", "budget": 0.0, "actual": 0.0, "days": 0},
            {"description": "Production Manager", "budget": 0.0, "actual": 0.0, "days": 0},
        ]},
        {"category": "Equipment", "items": [
            {"description": "Camera Package", "budget": 0.0, "actual": 0.0},
            {"description": "Lighting Package", "budget": 0.0, "actual": 0.0},
            {"description": "Grip Package", "budget": 0.0, "actual": 0.0},
        ]},
        {"category": "Locations", "items": []},
        {"category": "Talent", "items": []},
        {"category": "Travel & Living", "items": []},
        {"category": "Post Production", "items": []},
        {"category": "Miscellaneous", "items": []},
    ])
    
    # Schedule Integration
    shoot_days: int
    pre_production_days: int
    post_production_days: int
    
    # Totals
    total_budgeted: Optional[float] = None
    total_actual: Optional[float] = None
    variance: Optional[float] = None
    status: Optional[Literal["UNDER", "ON_TRACK", "OVER"]] = None


class CrewDealMemoForm(BaseModel):
    """Crew Deal Memo - Individual crew contracts."""
    production_company: str
    production_title: str
    
    # Crew Member
    crew_name: str
    crew_role: str
    crew_contact: dict  # email, phone, address
    
    # Employment Terms
    employment_type: Literal["W-2", "1099", "LOANOUT"]
    start_date: date
    end_date: date
    daily_rate: float
    guaranteed_days: int
    overtime_rate: Optional[float] = None
    
    # Kit/Equipment
    kit_fee: Optional[float] = None
    kit_description: Optional[str] = None
    
    # Terms
    payment_terms: str = "Net 30"
    travel_included: bool = False
    per_diem: Optional[float] = None
    
    # Special Terms
    credit_requirement: Optional[str] = None
    box_rental: Optional[float] = None
    vehicle_allowance: Optional[float] = None
    
    signatures: dict = Field(default={})


class TalentAppearanceReleaseForm(BaseModel):
    """Talent Appearance Release - On-camera talent."""
    production_company: str
    production_title: str
    
    # Talent Info
    talent_name: str
    talent_address: str
    talent_phone: str
    talent_email: str
    
    # If minor
    is_minor: bool = False
    guardian_name: Optional[str] = None
    guardian_relationship: Optional[str] = None
    
    # Usage Rights
    media_types: List[str] = Field(default=["All media"])
    territories: List[str] = Field(default=["Worldwide"])
    usage_period: str = "Perpetuity"
    
    # Compensation
    compensation_amount: float
    payment_terms: str
    
    # Special Provisions
    exclusivity: Optional[str] = None
    approval_rights: Optional[str] = None
    
    # Signature
    talent_signature: Optional[str] = None
    talent_signature_date: Optional[date] = None
    guardian_signature: Optional[str] = None
    guardian_signature_date: Optional[date] = None


class EquipmentManifestForm(BaseModel):
    """Equipment Manifest - Complete gear list."""
    production_title: str
    shoot_date: date
    prepared_by: str
    
    # Equipment Categories
    camera_dept: List[dict] = Field(default=[], description="Item, serial, notes")
    lighting_dept: List[dict] = Field(default=[])
    sound_dept: List[dict] = Field(default=[])
    grip_dept: List[dict] = Field(default=[])
    art_dept: List[dict] = Field(default=[])
    
    # Vendors
    rental_houses: List[dict] = Field(default=[], description="Name, contact, pickup date")
    
    # Logistics
    transportation_plan: Optional[str] = None
    insurance_verification: bool = False
    
    # Check-out/Check-in
    check_out_date: Optional[datetime] = None
    check_out_by: Optional[str] = None
    check_in_date: Optional[datetime] = None
    check_in_by: Optional[str] = None
    missing_items: List[str] = Field(default=[])
    damaged_items: List[str] = Field(default=[])


class PermitChecklistForm(BaseModel):
    """Permit Checklist - All required permits."""
    production_title: str
    shoot_locations: List[str]
    
    permits_needed: List[dict] = Field(default=[
        {"type": "Film Permit", "jurisdiction": "", "required": False, "applied": False, "approved": False, "permit_number": "", "notes": ""},
        {"type": "Location Permit", "jurisdiction": "", "required": False, "applied": False, "approved": False, "permit_number": "", "notes": ""},
        {"type": "Street Closure", "jurisdiction": "", "required": False, "applied": False, "approved": False, "permit_number": "", "notes": ""},
        {"type": "Drone Permit", "jurisdiction": "", "required": False, "applied": False, "approved": False, "permit_number": "", "notes": ""},
        {"type": "Fire Safety", "jurisdiction": "", "required": False, "applied": False, "approved": False, "permit_number": "", "notes": ""},
        {"type": "Special Effects", "jurisdiction": "", "required": False, "applied": False, "approved": False, "permit_number": "", "notes": ""},
    ])
    
    coordinator_name: Optional[str] = None
    all_permits_secured: bool = False


class TechSpecsQuickRefForm(BaseModel):
    """Tech Specs Quick Reference."""
    project_name: str
    
    # Camera Specs
    camera_body: str
    lenses: List[str]
    recording_format: str
    resolution: str
    frame_rate: str
    color_space: str
    
    # Lighting Specs
    key_light: str
    fill_light: str
    back_light: str
    special_fixtures: List[str]
    
    # Audio Specs
    recording_device: str
    microphones: List[str]
    sample_rate: str
    bit_depth: str
    
    # Post Specs
    editing_system: str
    delivery_format: str
    color_workflow: str
    
    # Network/Comms
    walkie_channels: dict = Field(default={})
    wifi_network: Optional[str] = None


# ============================================================================
# 03_PRODUCTION (8 Templates)
# ============================================================================

class CallsheetForm(BaseModel):
    """Call Sheet - Daily production schedule."""
    # Already exists in call_sheets system - integrate here
    production_title: str
    shoot_date: date
    
    # Crew Call Times
    general_call: str  # HH:MM
    crew_calls: List[dict] = Field(default=[], description="Role, name, call time")
    
    # Talent
    talent_calls: List[dict] = Field(default=[], description="Name, character, call time, set time")
    
    # Location
    location_name: str
    location_address: str
    parking_instructions: str
    nearest_hospital: str
    
    # Schedule
    scenes_shooting: List[dict] = Field(default=[], description="Scene, description, cast, pages")
    
    # Notes
    director_notes: Optional[str] = None
    safety_notes: Optional[str] = None
    weather_forecast: Optional[str] = None
    
    created_by: str
    approved_by: Optional[str] = None


class DailyProductionReportForm(BaseModel):
    """Daily Production Report - End of day wrap."""
    production_title: str
    shoot_date: date
    report_prepared_by: str
    
    # Schedule vs Actual
    scenes_planned: List[str]
    scenes_completed: List[str]
    scenes_delayed: List[str]
    delay_reasons: Optional[str] = None
    
    # Times
    first_unit_call: str
    first_shot: str
    wrap_time: str
    total_hours: float
    
    # Talent
    talent_worked: List[dict] = Field(default=[], description="Name, in time, out time, meals")
    
    # Crew
    crew_worked: List[dict] = Field(default=[])
    
    # Equipment
    equipment_issues: List[str] = Field(default=[])
    film_or_digital_used: Optional[str] = None
    
    # Location
    location_issues: Optional[str] = None
    
    # Safety
    accidents_incidents: Optional[str] = "None"
    safety_meeting_held: bool = True
    
    # Notes for tomorrow
    notes_for_next_day: Optional[str] = None
    
    approved_by: Optional[str] = None


class SafetyBriefingForm(BaseModel):
    """Safety Briefing - Daily safety meeting."""
    production_title: str
    briefing_date: date
    safety_officer: str
    
    attendees: List[str]  # Names of all present
    
    # Today's Hazards
    identified_hazards: List[str]
    mitigation_measures: List[str]
    
    # Special Considerations
    stunts_involved: bool = False
    stunt_coordinator: Optional[str] = None
    special_effects: bool = False
    sfx_supervisor: Optional[str] = None
    
    # Weather
    weather_conditions: str
    heat_cold_stress: Optional[str] = None
    
    # PPE Requirements
    ppe_required: List[str] = Field(default=["Hard hats", "Safety glasses", "Closed-toe shoes"])
    
    # Emergency Info
    nearest_hospital: str
    hospital_address: str
    emergency_contact: str
    
    acknowledgments: List[dict] = Field(default=[], description="Name, signature, date")


class RiskAssessmentForm(BaseModel):
    """Risk Assessment - Production risk analysis."""
    production_title: str
    assessment_date: date
    assessed_by: str
    
    # Risk Categories
    risks: List[dict] = Field(default=[], description=[
        {"activity": "", "hazard": "", "likelihood": "LOW/MED/HIGH", "severity": "LOW/MED/HIGH", 
         "risk_level": "", "controls": "", "responsible": ""}
    ])
    
    # High Risk Activities
    high_risk_activities: List[str] = Field(default=[])
    stunt_performer_count: int = 0
    special_equipment: List[str] = Field(default=[])
    
    # Control Measures
    safety_meetings_schedule: str
    emergency_procedures: str
    first_aid_location: str
    
    # Sign-off
    safety_officer_sign: Optional[str] = None
    producer_sign: Optional[str] = None
    date_signed: Optional[date] = None


class CateringGuidelinesForm(BaseModel):
    """Catering Guidelines - Food service standards."""
    production_title: str
    
    # Service Details
    meal_times: dict = Field(default={
        "breakfast": "06:30",
        "lunch": "12:00", 
        "dinner": "18:00",
        "second_meal": ""
    })
    
    headcount: int
    dietary_restrictions: List[str] = Field(default=[])
    special_requirements: Optional[str] = None
    
    # Vendor
    caterer_name: str
    caterer_contact: str
    caterer_license: Optional[str] = None
    
    # Standards
    food_safety_cert: bool = True
    water_station_locations: List[str] = Field(default=[])
    hand_wash_stations: int = 2
    
    # Rules
    no_food_areas: List[str] = Field(default=[])
    waste_disposal_plan: str


class WalkieChannelGuideForm(BaseModel):
    """Walkie Channel Guide - Radio communication plan."""
    production_title: str
    shoot_date: date
    
    channels: List[dict] = Field(default=[
        {"channel": 1, "name": "Production", "users": "Producers, ADs, Director"},
        {"channel": 2, "name": "Camera", "users": "DP, ACs, DIT"},
        {"channel": 3, "name": "Lighting", "users": "Gaffer, Electricians"},
        {"channel": 4, "name": "Grip", "users": "Key Grip, Grips"},
        {"channel": 5, "name": "Sound", "users": "Sound Mixer, Boom Op"},
        {"channel": 6, "name": "Art", "users": "PD, Art Director"},
        {"channel": 7, "name": "Wardrobe", "users": "Costume Dept"},
        {"channel": 8, "name": "Makeup/Hair", "users": "MUA/Hair"},
        {"channel": 9, "name": "Transport", "users": "Drivers, Transpo"},
        {"channel": 10, "name": "Open", "users": ""},
    ])
    
    emergency_channel: int = 1
    emergency_code_word: str = "CODE RED"
    
    radio_distribution: List[dict] = Field(default=[])


class WeatherBackupPlanForm(BaseModel):
    """Weather Backup Plan - Contingency for bad weather."""
    production_title: str
    primary_shoot_dates: List[date]
    location: str
    
    # Weather Monitoring
    weather_service: str = "Weather.com"
    decision_timeframe: str = "24 hours before"
    
    # Scenarios
    rain_plan: str
    extreme_heat_plan: str
    extreme_cold_plan: str
    high_wind_plan: str
    
    # Alternative Options
    backup_location: Optional[str] = None
    cover_set_options: Optional[str] = None
    reschedule_policy: str
    
    # Communication
    who_decides: str
    notification_method: str
    crew_notification_time: str


class OnSetLegalChecklistForm(BaseModel):
    """On-Set Legal Checklist - Daily compliance."""
    production_title: str
    shoot_date: date
    legal_liaison: str
    
    checklist: List[dict] = Field(default=[
        {"item": "All talent releases signed", "required": True, "completed": False},
        {"item": "Location agreements in place", "required": True, "completed": False},
        {"item": "Permits posted/available", "required": True, "completed": False},
        {"item": "Insurance certificates current", "required": True, "completed": False},
        {"item": "Union rules being followed", "required": True, "completed": False},
        {"item": "Meal penalties tracked", "required": True, "completed": False},
        {"item": "Minor permits (if applicable)", "required": False, "completed": False},
        {"item": "Animal handler licenses (if applicable)", "required": False, "completed": False},
        {"item": "Drone operator licensed (if applicable)", "required": False, "completed": False},
    ])
    
    incidents: Optional[str] = None
    legal_notes: Optional[str] = None


# ============================================================================
# 04_POST_PRODUCTION (7 Templates)
# ============================================================================

class AudioColorSpecsForm(BaseModel):
    """Audio & Color Specifications - Post technical specs."""
    project_name: str
    
    # Color Specs
    color_grading_approach: str
    reference_images: List[str] = Field(default=[])
    lut_to_use: Optional[str] = None
    skin_tone_preferences: str
    contrast_approach: str
    saturation_level: str
    
    # Audio Specs
    mixing_format: str  # Stereo, 5.1, 7.1, Atmos
    dialogue_treatment: str
    music_bed_level: str
    sfx_style: str
    
    # Deliverables
    delivery_specs: dict = Field(default={
        "color_space": "Rec. 709",
        "gamma": "2.4",
        "audio_sample_rate": "48kHz",
        "audio_bit_depth": "24-bit",
        "master_format": "ProRes 422 HQ"
    })
    
    # Notes
    client_preferences: Optional[str] = None
    avoidance_notes: Optional[str] = None


class ClientApprovalWorkflowForm(BaseModel):
    """Client Approval Workflow - Review process."""
    project_name: str
    
    # Review Rounds
    review_rounds: List[dict] = Field(default=[
        {"round": "Assembly", "description": "Rough cut for structure", "reviewers": [], "deadline": None},
        {"round": "Director's Cut", "description": "Director's vision", "reviewers": [], "deadline": None},
        {"round": "Client Review 1", "description": "First client feedback", "reviewers": [], "deadline": None},
        {"round": "Client Review 2", "description": "Revisions", "reviewers": [], "deadline": None},
        {"round": "Final Approval", "description": "Locked picture", "reviewers": [], "deadline": None},
    ])
    
    # Approval Authority
    who_approves: List[str]
    approval_method: str  # Frame.io, Vimeo, in-person, etc.
    
    # Feedback Process
    feedback_deadline_days: int = 2
    revision_rounds_included: int = 2
    additional_revisions_rate: Optional[float] = None
    
    # Final Delivery
    final_delivery_format: str
    final_delivery_method: str


class DITHandoffLogForm(BaseModel):
    """DIT Handoff Log - Media management record."""
    production_title: str
    shoot_date: date
    dit_name: str
    
    # Media Received
    cards_received: List[dict] = Field(default=[], description="Card ID, A/Cam or B/Cam, capacity, serial")
    footage_size_gb: float
    clips_count: int
    
    # Processing
    backup_verified: bool = False
    backup_locations: List[str] = Field(default=[])
    checksums_verified: bool = False
    
    # Transcoding
    proxies_created: bool = False
    proxy_format: Optional[str] = None
    color_temp_applied: Optional[str] = None
    
    # Handoff
    handed_to: str
    handed_off_time: datetime
    media_copies_made: int = 3
    
    issues_noted: Optional[str] = None


class PostProductionPackForm(BaseModel):
    """Post Production Pack - Everything post needs."""
    project_name: str
    
    # Project Info
    edit_system: str
    project_frame_rate: str
    timecode_start: str
    
    # Assets Included
    footage_breakdown: str
    sound_roll_logs: str
    camera_reports: str
    continuity_photos: Optional[str] = None
    
    # Edit Instructions
    director_notes: Optional[str] = None
    client_mandatories: List[str] = Field(default=[])
    music_suggestions: Optional[str] = None
    
    # Contact Info
    editor_name: str
    editor_contact: str
    director_contact: str
    producer_contact: str
    
    # Schedule
    edit_start_date: date
    rough_cut_date: date
    final_cut_date: date
    color_date: date
    final_delivery_date: date


class RevisionAndAssetTrackerForm(BaseModel):
    """Revision & Asset Tracker - Version control."""
    project_name: str
    
    # Versions
    versions: List[dict] = Field(default=[], description="Version, date, changes, approved by")
    
    # Assets Status
    assets: List[dict] = Field(default=[], description=[
        {"type": "Music", "description": "", "status": "PENDING/APPROVED", "source": "", "license_confirmed": False},
        {"type": "VO", "description": "", "status": "PENDING/APPROVED", "talent": "", "session_date": None},
        {"type": "GFX", "description": "", "status": "PENDING/APPROVED", "designer": ""},
        {"type": "VFX", "description": "", "status": "PENDING/APPROVED", "vendor": ""},
        {"type": "Stock Footage", "description": "", "status": "PENDING/APPROVED", "source": ""},
    ])
    
    # Client Feedback
    pending_feedback_items: List[str] = Field(default=[])
    completed_revisions: List[str] = Field(default=[])
    
    lock_date: Optional[date] = None


class SubtitleGuidelinesForm(BaseModel):
    """Subtitle Guidelines - For translation/closed captions."""
    project_name: str
    
    # Technical Specs
    subtitle_format: str  # SRT, VTT, SCC, etc.
    max_chars_per_line: int = 42
    max_lines: int = 2
    min_duration: float = 1.0  # seconds
    max_duration: float = 7.0
    
    # Style
    font: str = "Arial"
    size: str = "48pt"
    color: str = "White with black outline"
    position: str = "Bottom center"
    
    # Languages
    source_language: str
    target_languages: List[str] = Field(default=[])
    
    # Content Guidelines
    speaker_identification: bool = True
    sound_effect_description: bool = False
    music_lyrics: bool = False
    
    # Vendor
    subtitling_vendor: Optional[str] = None
    delivery_format: str


class TranscriptTemplateForm(BaseModel):
    """Transcript Template - Interview/documentary transcripts."""
    project_name: str
    interview_subject: str
    interview_date: date
    interviewer: str
    
    # Transcript
    transcript_type: Literal["VERBATIM", "CLEAN", "SUMMARY"]
    speakers: List[str]
    
    # Timecode
    timecode_interval: str = "30 seconds"
    start_tc: str
    
    # Content
    transcript_text: str  # Or sections
    
    # Markers
    key_quotes: List[dict] = Field(default=[], description="Timecode, quote, topic")
    b_roll_suggestions: List[dict] = Field(default=[])
    
    transcriber: Optional[str] = None
    review_status: Optional[Literal["PENDING", "APPROVED"]] = None


# ============================================================================
# 05_DELIVERY (5 Templates)
# ============================================================================

class DeliveryChecklistForm(BaseModel):
    """Delivery Checklist - Final delivery requirements."""
    project_name: str
    delivery_date: date
    
    # Deliverables
    deliverables: List[dict] = Field(default=[
        {"item": "Master File (ProRes)", "format": "ProRes 422 HQ", "required": True, "delivered": False},
        {"item": "Broadcast File", "format": "XDCAM HD", "required": False, "delivered": False},
        {"item": "Web File", "format": "H.264", "required": True, "delivered": False},
        {"item": "Audio Stems", "format": "WAV", "required": True, "delivered": False},
        {"item": "Subtitle Files", "format": "SRT", "required": False, "delivered": False},
        {"item": "Closed Caption File", "format": "SCC", "required": False, "delivered": False},
        {"item": "Thumbnail", "format": "JPG", "required": True, "delivered": False},
        {"item": "Key Art", "format": "PSD", "required": False, "delivered": False},
    ])
    
    # Delivery Method
    delivery_method: str  # Hard drive, FTP, Aspera, etc.
    recipient_contact: str
    
    # QC
    qc_passed: bool = False
    qc_notes: Optional[str] = None
    
    all_deliverables_complete: bool = False


class ArchiveStructureTemplateForm(BaseModel):
    """Archive Structure Template - How to organize project files."""
    project_name: str
    archive_date: date
    
    # Structure Definition
    folder_structure: str = Field(default="""
PROJECT_NAME/
├── 01_CAMERA_NEGATIVES/
├── 02_SOUND/
├── 03_POST/
│   ├── EDIT/
│   ├── AUDIO/
│   ├── VFX/
│   └── COLOR/
├── 04_DOCUMENTS/
├── 05_DELIVERABLES/
└── 06_ARCHIVE_INFO/
""")
    
    # Archive Details
    primary_archive_location: str
    backup_archive_location: str
    archive_format: str  # LTO, Hard Drive, Cloud
    
    # Metadata
    project_metadata: dict = Field(default={})
    tags: List[str] = Field(default=[])
    
    retention_period: str = "7 years"


class FileNamingGuideForm(BaseModel):
    """File Naming Guide - Standard naming conventions."""
    project_name: str
    
    # Convention
    naming_convention: str = Field(default="PROJECT_SHOT_CAM_REEL_VERSION.ext")
    
    # Examples
    examples: List[dict] = Field(default=[
        {"type": "Camera Original", "example": "PROJ_001_A001_C001_0001R.mov"},
        {"type": "Audio", "example": "PROJ_001_A001_AUD_001.wav"},
        {"type": "Proxy", "example": "PROJ_001_A001_C001_0001R_Proxy.mov"},
        {"type": "VFX Shot", "example": "PROJ_VFX_001_v01.mov"},
        {"type": "Final Output", "example": "PROJ_Master_20240315_v03.mov"},
    ])
    
    # Rules
    rules: List[str] = Field(default=[
        "No spaces in filenames",
        "Use uppercase for project code",
        "Version with v01, v02, etc.",
        "Date format: YYYYMMDD"
    ])
    
    # Version Control
    version_protocol: str
    latest_version_indicator: str = "_LATEST"


class ProjectWrapReportForm(BaseModel):
    """Project Wrap Report - Final project summary."""
    project_name: str
    wrap_date: date
    
    # Overview
    project_description: str
    shoot_dates: str
    final_delivery_date: date
    
    # Team
    key_crew: List[dict] = Field(default=[])
    
    # Statistics
    total_shoot_days: int
    total_budget: float
    final_cost: float
    budget_variance: Optional[float] = None
    
    # Deliverables Summary
    what_was_delivered: str
    client_reception: str
    
    # Challenges & Solutions
    challenges_faced: List[str]
    how_solved: List[str]
    
    # Learnings
    what_went_well: List[str]
    what_to_improve: List[str]
    
    # Follow-up
    outstanding_items: List[str]
    warranty_period: Optional[str] = None


class TestimonialRequestForm(BaseModel):
    """Testimonial Request - For client feedback."""
    client_name: str
    project_name: str
    request_date: date
    
    # Request Details
    testimonial_purpose: str
    preferred_format: Literal["Written", "Video", "Audio"]
    
    # Prompts
    suggested_questions: List[str] = Field(default=[
        "What was your favorite part of working with us?",
        "How did we help achieve your goals?",
        "What would you say to someone considering working with us?"
    ])
    
    # Usage Rights
    where_used: List[str] = Field(default=["Website", "Pitch Decks", "Social Media"])
    usage_period: str = "Perpetuity"
    
    # Logistics
    deadline: date
    contact_person: str
    contact_email: str
    
    # Compensation (optional)
    offering_compensation: bool = False
    compensation_details: Optional[str] = None


# ============================================================================
# 06_CLIENT_MANAGEMENT (6 Templates)
# ============================================================================

class ScopeOfWorkForm(BaseModel):
    """Scope Of Work - Project definition and boundaries."""
    project_title: str
    client_name: str
    sow_date: date
    
    # Project Overview
    project_description: str
    project_objectives: List[str]
    target_audience: str
    
    # Deliverables
    detailed_deliverables: List[dict] = Field(default=[], description="Item, description, format, due date")
    
    # Timeline
    project_start: date
    project_end: date
    key_milestones: List[dict]
    
    # Budget
    total_project_cost: float
    payment_schedule: List[dict]
    expenses_policy: str
    
    # What's Included
    services_included: List[str]
    revision_rounds: int
    
    # What's Not Included
    out_of_scope: List[str]
    additional_rates: dict
    
    # Terms
    approval_process: str
    change_order_process: str
    cancellation_policy: str
    
    # Signatures
    client_signature: Optional[str] = None
    vendor_signature: Optional[str] = None


class InvoiceTemplateForm(BaseModel):
    """Invoice - Billing document."""
    invoice_number: str
    invoice_date: date
    due_date: date
    
    # Vendor
    vendor_name: str
    vendor_address: str
    vendor_email: str
    vendor_tax_id: Optional[str] = None
    
    # Client
    client_name: str
    client_address: str
    client_contact: str
    
    # Line Items
    line_items: List[dict] = Field(default=[], description="Description, quantity, rate, amount")
    
    # Totals
    subtotal: float
    tax_rate: Optional[float] = None
    tax_amount: Optional[float] = None
    total: float
    
    # Payment
    payment_terms: str = "Net 30"
    payment_methods: List[str] = Field(default=["Check", "Wire Transfer", "ACH"])
    bank_details: Optional[str] = None
    
    # Notes
    notes: Optional[str] = None
    purchase_order: Optional[str] = None


class ChangeOrderForm(BaseModel):
    """Change Order - Project modifications."""
    project_name: str
    original_sow_date: date
    co_number: str
    co_date: date
    
    # Change Details
    change_description: str
    reason_for_change: str
    requested_by: str
    
    # Impact
    scope_changes: List[str]
    timeline_impact: str
    budget_impact: float
    
    # Revised Totals
    original_contract_amount: float
    previous_change_orders: float
    this_change_order: float
    new_contract_total: float
    
    # Approvals
    client_approval_required: bool = True
    client_signature: Optional[str] = None
    client_approval_date: Optional[date] = None
    
    vendor_signature: Optional[str] = None
    vendor_approval_date: Optional[date] = None


class ClientCommunicationScriptsForm(BaseModel):
    """Client Communication Scripts - Standardized messaging."""
    project_name: Optional[str] = None
    
    # Scripts
    scripts: List[dict] = Field(default=[
        {
            "situation": "Project Kickoff",
            "channel": "Email",
            "subject": "Project Kickoff - [PROJECT_NAME]",
            "body": """Hi [CLIENT_NAME],

We're excited to begin work on [PROJECT_NAME]!

Next steps:
- Creative brief review meeting: [DATE]
- Location scout: [DATE]
- Shoot dates: [DATES]

Please confirm your availability for the kickoff meeting.

Best,
[PRODUCER_NAME]"""
        },
        {
            "situation": "Delay Notification",
            "channel": "Email/Call",
            "subject": "Schedule Update - [PROJECT_NAME]",
            "body": """Hi [CLIENT_NAME],

I wanted to reach out regarding the timeline for [PROJECT_NAME].

Due to [REASON], we need to adjust our schedule by [TIMEFRAME].

New timeline:
[NEW TIMELINE]

We're implementing [MITIGATION] to minimize impact.

Let's schedule a call to discuss.

Best,
[PRODUCER_NAME]"""
        },
        {
            "situation": "Budget Overrun Warning",
            "channel": "Call then Email",
            "script_notes": "Call first, follow up with written summary"
        }
    ])
    
    escalation_protocol: str
    emergency_contact: str


class ContractNegotiationTipsForm(BaseModel):
    """Contract Negotiation Tips - Internal reference."""
    # This is a reference guide, not a form to fill
    title: str = "Contract Negotiation Best Practices"
    
    # Key Principles
    key_principles: List[str] = Field(default=[
        "Always get it in writing",
        "Understand the kill fee",
        "Clarify revision rounds",
        "Define 'final approval' authority",
        "Protect your IP until payment"
    ])
    
    # Red Flags
    red_flags: List[str] = Field(default=[
        "Unlimited revisions",
        "Work-for-hire without premium",
        "Net 60+ payment terms",
        "No kill fee clause",
        "Vague deliverables"
    ])
    
    # Negotiable Points
    negotiables: List[dict] = Field(default=[
        {"item": "Payment Terms", "standard": "Net 30", "ideal": "50% upfront, 50% on delivery"},
        {"item": "Kill Fee", "standard": "25%", "ideal": "50% after pre-production"},
        {"item": "Revision Rounds", "standard": "2 rounds", "ideal": "2 rounds + hourly after"},
    ])
    
    # When to Walk Away
    walk_away_triggers: List[str]


# ============================================================================
# TEMPLATE REGISTRY
# ============================================================================

ALL_TEMPLATES = [
    # 01_Development
    DocumentTemplate(id="creative_brief", name="Creative Brief", folder="development", category="CUSTOM", description="Project concept and vision", icon="💡"),
    DocumentTemplate(id="feasibility", name="Feasibility Assessment", folder="development", category="CUSTOM", description="Can we do this project?", icon="📊"),
    DocumentTemplate(id="pitch_deck", name="Pitch Deck", folder="development", category="CUSTOM", description="Present to clients/investors", icon="🎯"),
    DocumentTemplate(id="decision_matrix", name="Project Decision Matrix", folder="development", category="CUSTOM", description="Evaluate project opportunities", icon="⚖️"),
    DocumentTemplate(id="treatment", name="Treatment", folder="development", category="CUSTOM", description="Visual and narrative plan", icon="🎬"),
    
    # 02_Pre_Production
    DocumentTemplate(id="coi_request", name="COI Request", folder="pre-production", category="INSURANCE", description="Certificate of Insurance request", icon="🛡️"),
    DocumentTemplate(id="insurance_checklist", name="Insurance Checklist", folder="pre-production", category="INSURANCE", description="Coverage verification", icon="✓"),
    DocumentTemplate(id="location_agreement", name="Location Agreement", folder="pre-production", category="CONTRACT", description="Contract with location owner", icon="📍"),
    DocumentTemplate(id="location_scout", name="Location Scout Checklist", folder="pre-production", category="TECHNICAL_SPEC", description="Scouting evaluation form", icon="🔍"),
    DocumentTemplate(id="master_budget", name="Master Budget", folder="pre-production", category="TECHNICAL_SPEC", description="Complete budget and schedule", icon="💰"),
    DocumentTemplate(id="crew_deal_memo", name="Crew Deal Memo", folder="pre-production", category="CONTRACT", description="Individual crew contracts", icon="👥"),
    DocumentTemplate(id="talent_release", name="Talent Appearance Release", folder="pre-production", category="CONTRACT", description="On-camera talent release", icon="🎭"),
    DocumentTemplate(id="equipment_manifest", name="Equipment Manifest", folder="pre-production", category="TECHNICAL_SPEC", description="Complete gear list", icon="🎥"),
    DocumentTemplate(id="permit_checklist", name="Permit Checklist", folder="pre-production", category="PERMIT", description="All required permits", icon="📋"),
    DocumentTemplate(id="tech_specs", name="Tech Specs Quick Reference", folder="pre-production", category="TECHNICAL_SPEC", description="Technical specifications", icon="⚙️"),
    
    # 03_Production
    DocumentTemplate(id="callsheet", name="Call Sheet", folder="production", category="SAFETY_DOCUMENT", description="Daily production schedule", icon="📅"),
    DocumentTemplate(id="daily_report", name="Daily Production Report", folder="production", category="SAFETY_DOCUMENT", description="End of day wrap report", icon="📈"),
    DocumentTemplate(id="safety_briefing", name="Safety Briefing", folder="production", category="SAFETY_DOCUMENT", description="Daily safety meeting", icon="⚠️"),
    DocumentTemplate(id="risk_assessment", name="Risk Assessment", folder="production", category="SAFETY_DOCUMENT", description="Production risk analysis", icon="⚡"),
    DocumentTemplate(id="catering", name="Catering Guidelines", folder="production", category="SAFETY_DOCUMENT", description="Food service standards", icon="🍽️"),
    DocumentTemplate(id="walkie_guide", name="Walkie Channel Guide", folder="production", category="SAFETY_DOCUMENT", description="Radio communication plan", icon="📻"),
    DocumentTemplate(id="weather_backup", name="Weather Backup Plan", folder="production", category="SAFETY_DOCUMENT", description="Bad weather contingency", icon="🌦️"),
    DocumentTemplate(id="legal_checklist", name="On-Set Legal Checklist", folder="production", category="SAFETY_DOCUMENT", description="Daily compliance check", icon="⚖️"),
    
    # 04_Post_Production
    DocumentTemplate(id="audio_color_specs", name="Audio & Color Specs", folder="post-production", category="CUSTOM", description="Post technical specs", icon="🎨"),
    DocumentTemplate(id="approval_workflow", name="Client Approval Workflow", folder="post-production", category="CUSTOM", description="Review process definition", icon="✅"),
    DocumentTemplate(id="dit_handoff", name="DIT Handoff Log", folder="post-production", category="CUSTOM", description="Media management record", icon="💾"),
    DocumentTemplate(id="post_pack", name="Post Production Pack", folder="post-production", category="CUSTOM", description="Everything post needs", icon="📦"),
    DocumentTemplate(id="revision_tracker", name="Revision & Asset Tracker", folder="post-production", category="CUSTOM", description="Version control", icon="🔄"),
    DocumentTemplate(id="subtitle_guide", name="Subtitle Guidelines", folder="post-production", category="CUSTOM", description="Translation/CC specs", icon="💬"),
    DocumentTemplate(id="transcript", name="Transcript Template", folder="post-production", category="CUSTOM", description="Interview transcripts", icon="📝"),
    
    # 05_Delivery
    DocumentTemplate(id="delivery_checklist", name="Delivery Checklist", folder="delivery", category="CUSTOM", description="Final delivery requirements", icon="📤"),
    DocumentTemplate(id="archive_structure", name="Archive Structure", folder="delivery", category="CUSTOM", description="File organization guide", icon="🗄️"),
    DocumentTemplate(id="naming_guide", name="File Naming Guide", folder="delivery", category="CUSTOM", description="Naming conventions", icon="🏷️"),
    DocumentTemplate(id="wrap_report", name="Project Wrap Report", folder="delivery", category="CUSTOM", description="Final project summary", icon="🏁"),
    DocumentTemplate(id="testimonial", name="Testimonial Request", folder="delivery", category="CUSTOM", description="Client feedback request", icon="⭐"),
    
    # 06_Client_Management
    DocumentTemplate(id="sow", name="Scope Of Work", folder="client-management", category="CONTRACT", description="Project definition", icon="📄"),
    DocumentTemplate(id="invoice", name="Invoice", folder="client-management", category="CONTRACT", description="Billing document", icon="💵"),
    DocumentTemplate(id="change_order", name="Change Order", folder="client-management", category="CONTRACT", description="Project modifications", icon="🔄"),
    DocumentTemplate(id="comm_scripts", name="Communication Scripts", folder="client-management", category="CUSTOM", description="Standardized messaging", icon="💬"),
    DocumentTemplate(id="negotiation_tips", name="Negotiation Tips", folder="client-management", category="CUSTOM", description="Internal reference guide", icon="💡"),
]

TEMPLATE_FORMS = {
    "creative_brief": CreativeBriefForm,
    "feasibility": FeasibilityAssessmentForm,
    "pitch_deck": PitchDeckForm,
    "decision_matrix": ProjectDecisionMatrixForm,
    "treatment": TreatmentForm,
    "coi_request": COIRequestForm,
    "insurance_checklist": InsuranceChecklistForm,
    "location_agreement": LocationAgreementForm,
    "location_scout": LocationScoutChecklistForm,
    "master_budget": MasterBudgetForm,
    "crew_deal_memo": CrewDealMemoForm,
    "talent_release": TalentAppearanceReleaseForm,
    "equipment_manifest": EquipmentManifestForm,
    "permit_checklist": PermitChecklistForm,
    "tech_specs": TechSpecsQuickRefForm,
    "callsheet": CallsheetForm,
    "daily_report": DailyProductionReportForm,
    "safety_briefing": SafetyBriefingForm,
    "risk_assessment": RiskAssessmentForm,
    "catering": CateringGuidelinesForm,
    "walkie_guide": WalkieChannelGuideForm,
    "weather_backup": WeatherBackupPlanForm,
    "legal_checklist": OnSetLegalChecklistForm,
    "audio_color_specs": AudioColorSpecsForm,
    "approval_workflow": ClientApprovalWorkflowForm,
    "dit_handoff": DITHandoffLogForm,
    "post_pack": PostProductionPackForm,
    "revision_tracker": RevisionAndAssetTrackerForm,
    "subtitle_guide": SubtitleGuidelinesForm,
    "transcript": TranscriptTemplateForm,
    "delivery_checklist": DeliveryChecklistForm,
    "archive_structure": ArchiveStructureTemplateForm,
    "naming_guide": FileNamingGuideForm,
    "wrap_report": ProjectWrapReportForm,
    "testimonial": TestimonialRequestForm,
    "sow": ScopeOfWorkForm,
    "invoice": InvoiceTemplateForm,
    "change_order": ChangeOrderForm,
    "comm_scripts": ClientCommunicationScriptsForm,
    "negotiation_tips": ContractNegotiationTipsForm,
}
