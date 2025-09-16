
from fpdf import FPDF
import json
import subprocess
import datetime
import os
import re

def get_drive_details(drive_name):
    """
    Gathers drive details like model and serial number using hdparm.
    This is a placeholder and needs a real Linux environment.
    """
    details = {
        "Model Number": "Unknown",
        "Serial Number": "Unknown",
        "Wipe Timestamp": datetime.datetime.utcnow().isoformat() + "Z"
    }
    try:
        # In a real env:
        # output = subprocess.check_output(['hdparm', '-I', drive_name], universal_newlines=True)
        # For simulation:
        output = """
Model Number:       Samsung SSD 860 EVO 500GB
Serial Number:      S123456789
        """
        details["Model Number"] = re.search(r"Model Number:\s+(.*)", output).group(1).strip()
        details["Serial Number"] = re.search(r"Serial Number:\s+(.*)", output).group(1).strip()
    except Exception as e:
        print(f"Could not get drive details for {drive_name}: {e}")
    return details

def generate_certificates(drive_info, usb_mount_path):
    """
    Generates and signs PDF and JSON certificates.
    """
    drive_name = drive_info.get("drive", "unknown_drive").split(" ")[0].replace("/dev/", "")
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Create a unique folder for this wipe session on the USB drive
    session_folder = os.path.join(usb_mount_path, f"wipe_session_{drive_name}_{timestamp}")
    os.makedirs(session_folder, exist_ok=True)

    base_filename = f"certificate_{drive_name}_{timestamp}"
    
    pdf_path = os.path.join(session_folder, f"{base_filename}.pdf")
    json_path = os.path.join(session_folder, f"{base_filename}.json")

    full_drive_info = {**drive_info, **get_drive_details(drive_info.get("drive"))}

    # Generate PDF
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', size=16)
    pdf.cell(200, 10, txt="Secure Wipe Verification Certificate", ln=True, align='C')
    pdf.set_font("Arial", size=12)
    for key, value in full_drive_info.items():
        pdf.cell(200, 10, txt=f"{key.replace('_', ' ').title()}: {value}", ln=True)
    pdf.output(pdf_path)

    # Generate JSON
    with open(json_path, 'w') as f:
        json.dump(full_drive_info, f, indent=4)

    # Sign files (placeholder for actual signing)
    sign_file(pdf_path)
    sign_file(json_path)

    return session_folder

def sign_file(file_path):
    """
    Placeholder for digitally signing a file.
    In a real application, this would use a library like PyOpenSSL
    with a private key stored securely.
    """
    print(f"Simulating digital signature for {file_path}")
    # For example, create a dummy signature file
    signature_file = file_path + ".sig"
    with open(signature_file, 'w') as f:
        f.write("---BEGIN SIMULATED SIGNATURE---")
    print(f"Generated signature file: {signature_file}")

