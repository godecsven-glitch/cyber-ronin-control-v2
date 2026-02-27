"""Drop all PostgreSQL ENUM types"""
import os
os.environ['DATABASE_URL'] = 'postgresql://postgres:CyberRonin123!@34.79.25.151/cyber_ronin'

from sqlalchemy import create_engine, text

engine = create_engine(os.environ['DATABASE_URL'])

with engine.begin() as conn:
    result = conn.execute(text("SELECT typname FROM pg_type WHERE typtype = 'e'"))
    types = [row[0] for row in result]
    
    for t in types:
        try:
            conn.execute(text(f'DROP TYPE IF EXISTS "{t}" CASCADE'))
            print(f'Dropped: {t}')
        except Exception as e:
            print(f'Error: {e}')

print('✅ All ENUMs dropped!')
