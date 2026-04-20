import subprocess
import sys
import os

FILE_NAME = "android_studio_cleaner.py"
EXE_NAME = "AS_Cache_Cleaner"

def run_pyinstaller():
    if not os.path.exists(FILE_NAME):
        print(f"❌ File not found: {FILE_NAME}")
        return

    command = [
        "pyinstaller",
        "--noconsole",
        "--onefile",
        "--name",
        EXE_NAME,
        FILE_NAME
    ]

    print("🚀 Building EXE...")
    subprocess.run(command, shell=True)
    print("✅ Build finished!")

if __name__ == "__main__":
    run_pyinstaller()
