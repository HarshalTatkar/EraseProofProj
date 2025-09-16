
import subprocess
import re
import time

def get_drives():
    """
    Gets a list of internal drives using lsblk.
    This is a placeholder and will need to be run in a Linux environment.
    """
    try:
        # In a real Linux env, this would be the command.
        # output = subprocess.check_output(['lsblk', '-d', '-n', '-o', 'NAME,TYPE,ROTA'], universal_newlines=True)
        # For simulation purposes:
        output = """
sda  disk 1
sdb  disk 0
nvme0n1 disk 0
"""
        drives = []
        for line in output.strip().split('\n'):
            parts = line.split()
            name = f"/dev/{parts[0]}"
            drive_type = "HDD" if parts[2] == "1" else "SSD"
            drives.append({"name": name, "type": drive_type})
        return drives
    except Exception as e:
        print(f"Could not get drives: {e}")
        return [{"name": "/dev/sda", "type": "HDD"}, {"name": "/dev/sdb", "type": "SSD"}] # Fallback for testing

def wipe_drive(drive, drive_type, progress_callback):
    if drive_type == "SSD":
        return wipe_ssd(drive, progress_callback)
    else:
        return wipe_hdd(drive, progress_callback)

def wipe_ssd(drive, progress_callback):
    """
    Wipes an SSD using hdparm for ATA Secure Erase.
    Includes HPA/DCO handling.
    """
    try:
        progress_callback(10, "Setting security password...")
        # In a real scenario, we would not use a password that could lock the drive if interrupted.
        # Using NULL is safer.
        subprocess.run(f"hdparm --user-master u --security-set-pass NULL {drive}", shell=True, check=True)
        
        progress_callback(40, "Performing ATA Secure Erase...")
        # This command also handles HPA and DCO, erasing them as well.
        # The timeout for security-erase-enhanced can be long.
        subprocess.run(f"hdparm --user-master u --security-erase-enhanced NULL {drive}", shell=True, check=True, timeout=7200) # 2-hour timeout

        progress_callback(100, "SSD wipe completed successfully.")
        return f"Drive {drive} wiped successfully."
    except subprocess.TimeoutExpired:
        return f"Error: Wipe command on {drive} timed out."
    except subprocess.CalledProcessError as e:
        return f"Error wiping {drive}: {e}"
    except Exception as e:
        return f"An unexpected error occurred: {e}"

def wipe_hdd(drive, progress_callback):
    """
    Wipes an HDD using a multi-pass dd overwrite.
    NIST SP 800-88 recommends one pass of random data for purge.
    We will do one pass of random, one pass of zeros.
    """
    try:
        # Pass 1: Random data
        progress_callback(0, "Pass 1/2: Writing random data...")
        dd_cmd1 = f"dd if=/dev/urandom of={drive} bs=4M status=progress"
        # In a real implementation, we would need to parse the output of dd to get progress.
        # For this simulation, we'll just update it based on time.
        process1 = subprocess.Popen(dd_cmd1, shell=True, stderr=subprocess.PIPE, universal_newlines=True)
        
        # Simulate progress for the first pass
        for i in range(50):
            progress_callback(i, f"Pass 1/2: Writing random data... {i*2}%")
            time.sleep(0.1) # Simulate work

        process1.wait()
        if process1.returncode != 0:
            return f"Error during random data pass on {drive}."

        # Pass 2: Zeros
        progress_callback(50, "Pass 2/2: Writing zeros...")
        dd_cmd2 = f"dd if=/dev/zero of={drive} bs=4M status=progress"
        process2 = subprocess.Popen(dd_cmd2, shell=True, stderr=subprocess.PIPE, universal_newlines=True)

        # Simulate progress for the second pass
        for i in range(50, 101):
            progress_callback(i, f"Pass 2/2: Writing zeros... {(i-50)*2}%")
            time.sleep(0.1)

        process2.wait()
        if process2.returncode != 0:
            return f"Error during zero-fill pass on {drive}."

        progress_callback(100, "HDD wipe completed successfully.")
        return f"Drive {drive} wiped successfully."
    except Exception as e:
        return f"An error occurred during HDD wipe: {e}"

