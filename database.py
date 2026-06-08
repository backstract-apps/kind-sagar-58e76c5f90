

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-ee880e08a5844156bd50761916c0b07b-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA5NTgyMDcsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhOTYxLTk1MDEtNzAzYS04OTZmLWFmZjZiZjdmMjE2MiJdfSwicnciOnsibnMiOlsiMDE5ZWE5NjEtOTUwMS03MDNhLTg5NmYtYWZmNmJmN2YyMTYyIl19fSwicmlkIjoiM2U5ZjFiNGItMGFlMC00ZWIwLWJiOGMtMzY5ODJhNTVlZjdhIn0.zQjLZccwmlwwiRgJZKZTw4rnyX9ZBh9I5xXsb4A4H1P_oRAG5bnrD7CqAeQ-ZjGyXEJTC1c99E1auZRa96aGBQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

