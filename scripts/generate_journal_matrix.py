"""
Generates JOURNAL_SELECTION_MATRIX.csv with detailed evaluation across
the 6 target peer-reviewed journals based on official aims, scope, and author guidelines.
"""
import csv

journals = [
    {
        "Journal_Name": "IEEE Access",
        "Publisher": "IEEE",
        "Impact_Factor": "3.4 (Q1/Q2 Multidisciplinary)",
        "Scope_Compatibility": "HIGH (Full alignment with multidisciplinary engineering, applied cryptography, and IoT networking)",
        "Novelty_Expectations": "MODERATE (Focuses on practical engineering rigor, technical correctness, and working implementations)",
        "Technical_Expectations": "HIGH (Requires rigorous experimental benchmarks, statistical validation, and reproducible methodology)",
        "Main_Rejection_Risks": "Reviewer skepticism regarding simulated QKD if not clearly positioned as an architectural reference testbed",
        "Additional_Work_Needed": "None. Manuscript fully meets all article guidelines, format criteria, and experimental standards",
        "Recommendation": "SUITABLE (Top Recommended Venue)"
    },
    {
        "Journal_Name": "IEEE Internet of Things Journal (IoT-J)",
        "Publisher": "IEEE (Sensors Council / ComSoc / CS)",
        "Impact_Factor": "8.2 (Q1 Flagship IoT)",
        "Scope_Compatibility": "HIGH (Directly aligns with IoT systems architecture, security, privacy, and communication protocols)",
        "Novelty_Expectations": "VERY HIGH (Requires groundbreaking protocol mechanisms or fundamental architectural paradigm shifts)",
        "Technical_Expectations": "VERY HIGH (Demands physical embedded microcontroller testbeds or hardware optical QKD validation)",
        "Main_Rejection_Risks": "Reviewer objection to simulated Qiskit Aer statevectors without physical optical fiber / FPGA deployment",
        "Additional_Work_Needed": "Deploy on physical microcontrollers (e.g., ESP32/ARM Cortex) and test over real-world LPWAN/cellular links",
        "Recommendation": "CONDITIONAL (High Risk of Major Revision or Reject without physical hardware testbed)"
    },
    {
        "Journal_Name": "IEEE Transactions on Network and Service Management (TNSM)",
        "Publisher": "IEEE Communications Society",
        "Impact_Factor": "4.7 (Q1 Network Management)",
        "Scope_Compatibility": "MODERATE (Focuses primarily on autonomic network management, SDN/NFV orchestration, and QoS telemetry)",
        "Novelty_Expectations": "HIGH (Expects autonomic lifecycle policies, intent-based management, and large-scale orchestration)",
        "Technical_Expectations": "HIGH (Requires multi-node scalability benchmarks, control plane overhead analysis, and failure recovery)",
        "Main_Rejection_Risks": "Out-of-primary-scope rejection if viewed purely as a cryptographic protocol rather than network service management",
        "Additional_Work_Needed": "Refocus narrative around autonomic SDN key orchestration and multi-broker clustering management",
        "Recommendation": "UNSUITABLE (Misaligned primary focus; better suited for networking/security venues)"
    },
    {
        "Journal_Name": "Elsevier Computer Networks (COMNET)",
        "Publisher": "Elsevier",
        "Impact_Factor": "4.4 (Q1 Networking)",
        "Scope_Compatibility": "HIGH (Aligned with transport protocol engineering, MQTT pub-sub, and applied network security)",
        "Novelty_Expectations": "HIGH (Requires rigorous protocol analysis, network performance modeling, and communication overhead evaluation)",
        "Technical_Expectations": "HIGH (Requires detailed packet timing, queueing models, and wide-area network latency analysis)",
        "Main_Rejection_Risks": "Exclusion policy against 'pure theoretical cryptography' unless network communication impact is paramount",
        "Additional_Work_Needed": "Add multi-client concurrent network scaling experiments and graphical abstract (mandatory for Elsevier)",
        "Recommendation": "SUITABLE (Strong Contender if framed around MQTT transport and in-band signaling)"
    },
    {
        "Journal_Name": "MDPI Sensors",
        "Publisher": "MDPI",
        "Impact_Factor": "3.4 (Q1/Q2 Sensors & Networks)",
        "Scope_Compatibility": "VERY HIGH (Explicitly covers sensor networks, IoT security, cyber-physical systems, and data pipelines)",
        "Novelty_Expectations": "MODERATE (Values complete system implementations, thorough benchmarks, and open software artifacts)",
        "Technical_Expectations": "HIGH (Requires comprehensive experimental controls, baseline comparisons, and full data availability)",
        "Main_Rejection_Risks": "High Article Processing Charge (APC); occasional reviewer requests for hardware energy profiling",
        "Additional_Work_Needed": "None. Manuscript already contains comprehensive baseline comparison tables and open datasets",
        "Recommendation": "SUITABLE (High Acceptance Probability; Rapid Review Cycle)"
    },
    {
        "Journal_Name": "MDPI Computation",
        "Publisher": "MDPI",
        "Impact_Factor": "1.9 (Q2/Q3 Computational Science)",
        "Scope_Compatibility": "MODERATE (Covers quantum simulation, discrete mathematical algorithms, and universal hashing)",
        "Novelty_Expectations": "MODERATE (Focuses on algorithm implementation, computational models, and simulation accuracy)",
        "Technical_Expectations": "MODERATE (Satisfied by Qiskit Aer circuit scaling, Toeplitz hashing, and Leftover Hash Lemma bounds)",
        "Main_Rejection_Risks": "Lower prestige/impact factor; under-appreciates the MQTT networking and IoT systems engineering contributions",
        "Additional_Work_Needed": "None, but suboptimal target venue given the extensive IoT transport and networking work",
        "Recommendation": "CONDITIONAL (Backup Venue only; underestimates the systems networking contribution)"
    }
]

with open("JOURNAL_SELECTION_MATRIX.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=[
        "Journal_Name", "Publisher", "Impact_Factor", "Scope_Compatibility",
        "Novelty_Expectations", "Technical_Expectations", "Main_Rejection_Risks",
        "Additional_Work_Needed", "Recommendation"
    ])
    writer.writeheader()
    for j in journals:
        writer.writerow(j)

print("Generated JOURNAL_SELECTION_MATRIX.csv successfully.")
