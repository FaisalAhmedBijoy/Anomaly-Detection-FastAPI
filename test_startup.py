#!/usr/bin/env python
"""Test server startup"""
import sys
import asyncio
from app.main import app
from app.core.database import init_db

async def test_startup():
    try:
        print("Testing FastAPI app instantiation...")
        print(f"✓ App name: {app.title}")
        print(f"✓ App version: {app.version}")
        print(f"✓ Routes: {len(app.routes)} endpoints registered")
        
        # List all routes
        print("\nRegistered routes:")
        for route in app.routes:
            if hasattr(route, 'path'):
                methods = getattr(route, 'methods', {'GET'})
                print(f"  {', '.join(sorted(methods))} {route.path}")
        
        return True
    except Exception as e:
        print(f"✗ Error: {e}", file=sys.stderr)
        return False

if __name__ == "__main__":
    success = asyncio.run(test_startup())
    sys.exit(0 if success else 1)
