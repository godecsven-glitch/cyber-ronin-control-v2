"""Nuclear option - drop everything"""
import os
os.environ['DATABASE_URL'] = 'postgresql://postgres:CyberRonin123!@34.79.25.151/cyber_ronin'

from sqlalchemy import create_engine, text

engine = create_engine(os.environ['DATABASE_URL'])

with engine.begin() as conn:
    # Drop all tables first (this should cascade to types)
    conn.execute(text('''
        DO $$ DECLARE
            r RECORD;
        BEGIN
            FOR r IN (SELECT tablename FROM pg_tables WHERE schemaname = 'public') LOOP
                EXECUTE 'DROP TABLE IF EXISTS ' || quote_ident(r.tablename) || ' CASCADE';
            END LOOP;
        END $$;
    '''))
    
    # Drop all types
    conn.execute(text('''
        DO $$ DECLARE
            r RECORD;
        BEGIN
            FOR r IN (SELECT typname FROM pg_type WHERE typtype = 'e') LOOP
                EXECUTE 'DROP TYPE IF EXISTS ' || quote_ident(r.typname) || ' CASCADE';
            END LOOP;
        END $$;
    '''))
    
    print('✅ Nuclear cleanup complete!')
