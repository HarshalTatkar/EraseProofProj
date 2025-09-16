
import PyInstaller.__main__
import os
import shutil

# The name of the final executable
APP_NAME = "EraseProof"

# The main script of the application
SCRIPT = os.path.join('app', 'main.py')

# --- PyInstaller Configuration ---
pyinstaller_options = [
    '--name=%s' % APP_NAME,
    '--onefile',
    '--windowed', # Use '--console' for debugging

    # Add data files: the entire 'resources' and 'boot_env' directories
    '--add-data=%s' % (os.path.join('resources', '') + os.pathsep + 'resources'),
    '--add-data=%s' % (os.path.join('boot_env', '') + os.pathsep + 'boot_env'),
    
    # Add PyQt5 hooks
    '--hidden-import=pyqt5',
]

# --- Build Execution ---
if __name__ == '__main__':
    # Execute PyInstaller
    PyInstaller.__main__.run([
        SCRIPT,
        *pyinstaller_options
    ])

    print("\n\nPyInstaller build complete.")
    print(f"Executable is located in the 'dist' folder as '{APP_NAME}.exe'")

    # Optional: Clean up build files
    # shutil.rmtree('build')
    # os.remove(f'{APP_NAME}.spec')
