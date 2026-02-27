"""Reset database - run this to clean everything"""
import os
os.environ['DATABASE_URL'] = 'postgresql://postgres:CyberRonin123!@34.79.25.151/cyber_ronin'

from sqlalchemy import create_engine, text

engine = create_engine(os.environ['DATABASE_URL'])

with engine.begin() as conn:
    # Drop all tables
    tables = [
        'alembic_version', 'call_sheet_crew', 'call_sheet_equipment', 
        'call_sheet_risks', 'call_sheets', 'equipment', 'locations',
        'milestones', 'org_members', 'organizations', 'refresh_tokens',
        'users', 'user_documents', 'audit_logs', 'alert_events',
        'alert_subscriptions', 'alert_definitions', 'shogun_decisions',
        'projects', 'crew_members', 'cast_members'
    ]
    
    types = [
        'risk_severity', 'risk_status', 'call_sheet_status', 'milestone_status',
        'org_tier', 'org_member_role', 'verification_status', 'equipment_owner',
        'compliance_status', 'permit_status', 'severity_level', 'project_status',
        'project_type', 'project_scale', 'phase_name', 'phase_status'
    ]
    
    for table in tables:
        try:
            conn.execute(text(f'DROP TABLE IF EXISTS {table} CASCADE'))
            print(f'Dropped table: {table}')
        except Exception as e:
            print(f'Error dropping {table}: {e}')
    
    for t in types:
        try:
            conn.execute(text(f'DROP TYPE IF EXISTS {t} CASCADE'))
            print(f'Dropped type: {t}')
        except Exception as e:
            print(f'Error dropping {t}: {e}')

print('✅ Database reset complete!')
