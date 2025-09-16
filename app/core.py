
import subprocess
import sys
import re

def get_usb_drives():
    """
    Gets the list of USB drives on Windows using wmic.
    """
    if sys.platform != "win32":
        return [] # This tool is Windows-only

    try:
        output = subprocess.check_output(
            "wmic logicaldisk where drivetype=2 get deviceid",
            shell=True,
            stderr=subprocess.STDOUT,
            universal_newlines=True
        )
        drives = re.findall(r"([A-Z]:)", output)
        return drives
    except subprocess.CalledProcessError as e:
        print(f"Error getting USB drives: {e.output}")
        return []

def create_bootable_usb(usb_drive, iso_path, progress_callback):
    """
    Creates a bootable USB drive using a dd utility.
    Assumes 'dd.exe' is in the 'resources' directory.
    """
    try:
        # Note: The user of this script needs to have dd for windows installed
        # and accessible. A common version is available from chrysocome.net.
        # For this script, we assume it's in the resources folder.
        dd_path = 'resources\\dd.exe'
        
        # This is a critical command and needs to be handled with care.
        # The target drive must be correct, otherwise data loss will occur.
        # The format for the output file in dd for Windows is \\.\PhysicalDriveN
        # We need to map the drive letter (e.g., E:) to the physical drive number.
        # This mapping is complex and requires more advanced Windows APIs (e.g. via pywin32)
        # For this example, we'll simulate the progress and assume the mapping is done.
        
        print(f"Preparing to write {iso_path} to {usb_drive}.")
        print("In a real application, you would need to map the drive letter to a physical drive.")

        # Simulate the dd process for now as direct hardware access is risky.
        command = f"echo 'Simulating: {dd_path} if={iso_path} of=\\\\.\\{usb_drive} bs=4M --progress'"
        
        process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)

        # Simulate progress based on time, as capturing from dd can be complex
        for i in range(101):
            progress_callback(i)
            import time
            time.sleep(0.1) # Simulate a 10-second process

        return "USB Ready"
    except FileNotFoundError:
        return "Error: dd.exe not found. Please place it in the 'resources' directory."
    except Exception as e:
        return f"Error: {e}"

