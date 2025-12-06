#!/usr/bin/env python3
"""Quick script to check Gemini File API status"""

import google.generativeai as genai
from dotenv import load_dotenv
import os
from pathlib import Path

# Load environment variables from src/backend/.env file
backend_dir = Path(__file__).parent.parent / "src" / "backend"
load_dotenv(backend_dir / ".env")

# Configure Gemini
api_key = os.getenv('GOOGLE_API_KEY')
if not api_key:
    print("ERROR: GOOGLE_API_KEY not found in .env file")
    exit(1)

genai.configure(api_key=api_key)

# List all files
print("=" * 60)
print("Gemini File API - Current Files")
print("=" * 60)

files = list(genai.list_files())
print(f"\nTotal files in Gemini: {len(files)}\n")

if files:
    for f in files:
        print(f"📄 {f.display_name}")
        print(f"   ID: {f.name}")
        print(f"   State: {f.state.name}")
        print(f"   MIME: {f.mime_type}")
        if hasattr(f, 'create_time'):
            print(f"   Created: {f.create_time}")
        if hasattr(f, 'expiration_time'):
            print(f"   Expires: {f.expiration_time}")
        print()
else:
    print("✅ No files currently in Gemini File API")
    print("   (All previous uploads have expired)")

print("=" * 60)
