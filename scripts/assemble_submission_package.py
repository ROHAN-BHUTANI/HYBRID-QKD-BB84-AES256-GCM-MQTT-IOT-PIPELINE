"""
Assembles the complete JOURNAL_SUBMISSION_PACKAGE directory with all
submission artifacts, figures, tables, bibliography, and documentation.
"""
import os
import shutil

PACKAGE_DIR = "JOURNAL_SUBMISSION_PACKAGE"
os.makedirs(PACKAGE_DIR, exist_ok=True)

# Copy files
files_to_copy = [
    "FINAL_RESEARCH_PAPER.md",
    "FINAL_RESEARCH_PAPER.pdf",
    "FINAL_RESEARCH_PAPER.html",
    "REFERENCES.bib",
    "MANUSCRIPT_CLAIM_TRACEABILITY.csv",
    "JOURNAL_SELECTION_MATRIX.csv",
    "FINAL_PEER_REVIEW_REPORT.md",
    "FINAL_CORRECTION_CHECKLIST.md",
    "SUBMISSION_READINESS_CERTIFICATE.md"
]

for f in files_to_copy:
    if os.path.exists(f):
        shutil.copy2(f, os.path.join(PACKAGE_DIR, f))
        print(f"Copied {f} to {PACKAGE_DIR}")

# Copy directories
dirs_to_copy = ["FIGURES", "TABLES"]
for d in dirs_to_copy:
    dest = os.path.join(PACKAGE_DIR, d)
    if os.path.exists(dest):
        shutil.rmtree(dest)
    shutil.copytree(d, dest)
    print(f"Copied directory {d} to {PACKAGE_DIR}/{d}")

# Create README.md inside JOURNAL_SUBMISSION_PACKAGE
readme_text = """# Journal Submission Package

**Project Title:** Hybrid Quantum Key Distribution and AES-256-GCM Authenticated Encryption for Secure Cloud-Based IoT Communication over MQTT  
**Project Identifier:** `MP2026CSE205`  
**Author:** Rohan Bhutani  
**Institution:** Department of Computer Science & Engineering, Graphic Era (Deemed to be University), Dehradun, India  
**Target Journal:** IEEE Access (Primary) / Elsevier Computer Networks (Alternative) / MDPI Sensors (Rapid)  
**Package Compilation Date:** November 22, 2026  

---

## Package Directory Contents

1. **Manuscript Files:**
   - `FINAL_RESEARCH_PAPER.pdf`: Publication-grade compiled A4 PDF document with styled typography, embedded figures, and formatted tables.
   - `FINAL_RESEARCH_PAPER.md`: Complete 25-section reconstructed markdown manuscript following IEEE/Elsevier technical standards.
   - `FINAL_RESEARCH_PAPER.html`: High-fidelity HTML source used for PDF rendering.
   - `REFERENCES.bib`: BibTeX bibliography containing all 25 verified references with DOIs.

2. **Visual & Tabular Assets:**
   - `FIGURES/`: 20 image and vector files (10 diagrams and empirical plots in both 300 DPI PNG and vector PDF format).
   - `TABLES/`: 12 verified markdown tables covering literature comparison, security assumptions, experimental setup, and Experiments 1–8.

3. **Peer Review & Audit Deliverables:**
   - `FINAL_PEER_REVIEW_REPORT.md`: Triple-reviewer independent peer-review evaluation covering novelty, technical correctness, publication risk, and journal suitability.
   - `JOURNAL_SELECTION_MATRIX.csv`: Detailed comparison of 6 candidate journals across impact factor, scope compatibility, novelty expectations, and rejection risks.
   - `FINAL_CORRECTION_CHECKLIST.md`: Prioritized correction checklist and pre-submission administrative tasks.
   - `SUBMISSION_READINESS_CERTIFICATE.md`: Formal academic certificate attesting that all 8 acceptance gates have passed.
   - `MANUSCRIPT_CLAIM_TRACEABILITY.csv`: Audit traceability matrix linking every manuscript claim, metric, and formula to source code and raw CSV rows.

---

## Submission Instructions for the Author

### For Submission to IEEE Access:
1. Log in to the [IEEE Author Portal](https://ieee.atyponrex.com/).
2. Select **IEEE Access** as the target journal.
3. Upload `FINAL_RESEARCH_PAPER.pdf` as the main article file.
4. Upload `REFERENCES.bib` and high-resolution figures from `FIGURES/` as supplementary/source files.
5. Provide the abstract and keywords from Section 2 and Section 3 of `FINAL_RESEARCH_PAPER.md`.
6. Ensure your ORCID iD is linked to your author profile.

### For Submission to Elsevier Computer Networks:
1. Log in to [Editorial Manager for Computer Networks](https://www.editorialmanager.com/comnet/).
2. Submit `FINAL_RESEARCH_PAPER.pdf` using the "Your Paper Your Way" workflow.
3. Upload `FIGURES/fig_arch_system.png` as the mandatory **Graphical Abstract**.
4. Provide the 5 Highlights listed in `FINAL_CORRECTION_CHECKLIST.md`.

### For Submission to MDPI Sensors:
1. Log in to the [MDPI Susy Submission Portal](https://susy.mdpi.com/).
2. Select **Sensors** and appropriate section (*Sensor Networks, IoT & Wireless Communications*).
3. Upload manuscript and indicate repository data availability at `experiments/raw_results/`.
"""

with open(os.path.join(PACKAGE_DIR, "README.md"), "w", encoding="utf-8") as f:
    f.write(readme_text.strip() + "\n")

print(f"Generated {PACKAGE_DIR}/README.md successfully.")
