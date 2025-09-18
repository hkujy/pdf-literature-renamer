#!/usr/bin/env python3
"""
Setup script for PDF Literature Renamer
Makes the tool executable from anywhere on the system
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def create_executable_script():
    """Create an executable script that can be run from anywhere."""
    script_dir = Path(__file__).parent
    rename_script = script_dir / "Rename.py"
    
    if sys.platform.startswith('win'):
        # Windows batch file
        batch_content = f'''@echo off
python "{rename_script}" %*
'''
        batch_file = script_dir / "pdf-rename.bat"
        with open(batch_file, 'w') as f:
            f.write(batch_content)
        print(f"Created Windows batch file: {batch_file}")
        print("Add this directory to your PATH to use 'pdf-rename' from anywhere.")
        
    else:
        # Unix/Linux/macOS shell script
        shell_content = f'''#!/bin/bash
python3 "{rename_script}" "$@"
'''
        shell_file = script_dir / "pdf-rename"
        with open(shell_file, 'w') as f:
            f.write(shell_content)
        os.chmod(shell_file, 0o755)
        print(f"Created shell script: {shell_file}")
        print("Add this directory to your PATH to use 'pdf-rename' from anywhere.")

def main():
    """Main setup function."""
    print("Setting up PDF Literature Renamer...")
    print("=" * 40)
    
    # Check if Python is available
    try:
        result = subprocess.run([sys.executable, "--version"], 
                              capture_output=True, text=True)
        print(f"Python version: {result.stdout.strip()}")
    except Exception as e:
        print(f"Error checking Python: {e}")
        return False
    
    # Install dependencies
    print("\nInstalling dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True)
        print("Dependencies installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        return False
    
    # Create executable script
    print("\nCreating executable script...")
    create_executable_script()
    
    # Test the installation
    print("\nTesting installation...")
    try:
        result = subprocess.run([sys.executable, "Rename.py", "--help"], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("✅ Installation test passed!")
        else:
            print("⚠️  Installation test failed, but script might still work.")
    except Exception as e:
        print(f"⚠️  Could not test installation: {e}")
    
    print("\n" + "=" * 40)
    print("Setup completed!")
    print("\nQuick start:")
    print("1. Navigate to a directory with PDF files")
    print("2. Run: python Rename.py --dry-run")
    print("3. If satisfied, run: python Rename.py")
    print("\nFor more options, run: python Rename.py --help")
    
    return True

if __name__ == "__main__":
    main()