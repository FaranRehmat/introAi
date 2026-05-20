"""
setup.py - One-click setup for CGD Help Desk
Run: python setup.py
"""
import os, sys, subprocess

def run(cmd, desc):
    print(f"\n{'='*50}")
    print(f"  {desc}")
    print('='*50)
    result = subprocess.run(cmd, shell=True)
    if result.returncode != 0:
        print(f"ERROR: {desc} failed!")
        sys.exit(1)
    print(f"  Done!")

print("\n" + "="*60)
print("  CGD HELP DESK - AUTOMATED SETUP")
print("  Air University Islamabad")
print("="*60)

# 1. Install dependencies
run("pip install flask scikit-learn numpy --break-system-packages -q", "Installing Python dependencies")

# 2. Train model
run("python train_model.py", "Training AI Model")

print("\n" + "="*60)
print("  SETUP COMPLETE!")
print("  Run: python app.py")
print("  Open: http://localhost:5000")
print("  Admin: http://localhost:5000/admin  (admin/admin123)")
print("="*60 + "\n")
