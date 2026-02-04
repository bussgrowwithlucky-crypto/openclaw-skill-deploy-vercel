#!/usr/bin/env python3
"""
deploy-vercel - Deploy projects to Vercel with one command
Zero config deployments for React, Node.js, static sites
"""
import sys
import json
import subprocess
import os
from pathlib import Path

CONFIG_FILE = Path(__file__).parent / "config.json"
VERCEL_CONFIG = Path("vercel.json")

def check_vercel_cli():
    """Check if Vercel CLI is installed"""
    try:
        result = subprocess.run(
            ["which", "vercel"],
            capture_output=True,
            text=True
        )
        return result.returncode == 0
    except:
        return False

def install_vercel_cli():
    """Install Vercel CLI via npm"""
    print("📦 Installing Vercel CLI...")
    try:
        result = subprocess.run(
            ["npm", "install", "-g", "vercel"],
            capture_output=True,
            text=True,
            timeout=120
        )
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Failed to install: {e}")
        return False

def login_vercel():
    """Login to Vercel (interactive)"""
    print("🔐 Please login to Vercel...")
    print("   A browser window will open.")
    try:
        result = subprocess.run(
            ["vercel", "login"],
            timeout=60
        )
        return result.returncode == 0
    except:
        return False

def detect_project_type(directory="."):
    """Auto-detect project type"""
    path = Path(directory)
    
    if (path / "package.json").exists():
        with open(path / "package.json") as f:
            pkg = json.load(f)
            deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
            
            if "next" in deps:
                return "nextjs"
            elif "react" in deps and "react-scripts" in deps:
                return "react"
            elif "vue" in deps:
                return "vue"
            elif "@angular/core" in deps:
                return "angular"
            elif "svelte" in deps:
                return "svelte"
            else:
                return "node"
    
    if (path / "index.html").exists():
        return "static"
    
    if (path / "Dockerfile").exists():
        return "docker"
    
    return "static"

def create_vercel_config(project_type, directory="."):
    """Create vercel.json config file"""
    configs = {
        "nextjs": {},  # Next.js auto-detected
        "react": {"buildCommand": "npm run build", "outputDirectory": "build"},
        "vue": {"buildCommand": "npm run build", "outputDirectory": "dist"},
        "static": {}
    }
    
    config = configs.get(project_type, {})
    
    with open(Path(directory) / "vercel.json", 'w') as f:
        json.dump(config, f, indent=2)
    
    return True

def deploy_project(directory=".", prod=False):
    """Deploy project to Vercel"""
    path = Path(directory)
    
    # Detect project type
    project_type = detect_project_type(directory)
    print(f"📁 Detected project type: {project_type}")
    
    # Create config if needed
    if not (path / "vercel.json").exists() and project_type in ["react", "vue"]:
        print("⚙️ Creating vercel.json config...")
        create_vercel_config(project_type, directory)
    
    # Build command
    cmd = ["vercel"]
    if prod:
        cmd.append("--prod")
    else:
        cmd.append("--yes")  # Auto-confirm for preview
    
    print(f"🚀 Deploying to Vercel...")
    print(f"   Directory: {path.absolute()}")
    print(f"   Production: {prod}")
    print("")
    
    try:
        result = subprocess.run(
            cmd,
            cwd=directory,
            capture_output=True,
            text=True,
            timeout=300
        )
        
        print(result.stdout)
        
        if result.stderr:
            print("Warnings:", result.stderr)
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"❌ Deployment failed: {e}")
        return False

def list_deployments():
    """List Vercel deployments"""
    try:
        result = subprocess.run(
            ["vercel", "list"],
            capture_output=True,
            text=True,
            timeout=30
        )
        print(result.stdout)
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    if len(sys.argv) < 2:
        print("🚀 Deploy to Vercel")
        print("")
        print("Usage:")
        print(f"  {sys.argv[0]} setup")
        print(f"  {sys.argv[0]} deploy [directory] [--prod]")
        print(f"  {sys.argv[0]} list")
        print("")
        print("Setup:")
        print("  1. First run: deploy-vercel setup")
        print("  2. Login to Vercel")
        print("  3. Then deploy projects")
        print("")
        print("Examples:")
        print(f'  {sys.argv[0]} deploy ./my-app')
        print(f'  {sys.argv[0]} deploy ./my-app --prod')
        sys.exit(0)
    
    command = sys.argv[1]
    
    if command == "setup":
        if not check_vercel_cli():
            if not install_vercel_cli():
                print("❌ Failed to install Vercel CLI")
                print("   Try: npm install -g vercel")
                sys.exit(1)
        
        print("✅ Vercel CLI installed")
        login_vercel()
    
    elif command == "deploy":
        directory = sys.argv[2] if len(sys.argv) > 2 else "."
        prod = "--prod" in sys.argv
        
        if not check_vercel_cli():
            print("❌ Vercel CLI not found. Run: deploy-vercel setup")
            sys.exit(1)
        
        success = deploy_project(directory, prod)
        sys.exit(0 if success else 1)
    
    elif command == "list":
        list_deployments()
    
    else:
        print(f"❌ Unknown command: {command}")
        sys.exit(1)

if __name__ == "__main__":
    main()
