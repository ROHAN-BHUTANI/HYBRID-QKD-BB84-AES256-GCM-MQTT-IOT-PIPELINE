"""
Generate publication-quality architectural diagrams and supplementary tables.
All figures output in both high-resolution PNG (300 DPI) and vector PDF.
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

FIGURES_DIR = "FIGURES"
TABLES_DIR = "TABLES"
os.makedirs(FIGURES_DIR, exist_ok=True)
os.makedirs(TABLES_DIR, exist_ok=True)

# Set font styling
plt.rcParams.update({
    'font.sans-serif': 'DejaVu Sans',
    'font.family': 'sans-serif',
    'font.size': 10,
    'axes.labelsize': 11,
    'axes.titlesize': 12,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'figure.titlesize': 13
})

def create_system_architecture_diagram():
    fig, ax = plt.subplots(figsize=(12, 6.5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Color palette
    c_edge = '#EBF5FB'
    c_edge_b = '#2980B9'
    c_qkd = '#E8F8F5'
    c_qkd_b = '#16A085'
    c_broker = '#FEF9E7'
    c_broker_b = '#F39C12'
    c_cloud = '#F4ECF7'
    c_cloud_b = '#8E44AD'

    # 1. IoT Sensor Node (Alice)
    rect_iot = patches.FancyBboxPatch((4, 20), 26, 72, boxstyle="round,pad=1.5", fc=c_edge, ec=c_edge_b, lw=2)
    ax.add_patch(rect_iot)
    ax.text(17, 88, "IoT Edge Device (Alice)", fontsize=11, fontweight='bold', ha='center', color=c_edge_b)
    
    # Submodules in Alice
    ax.add_patch(patches.Rectangle((6, 73), 22, 10, fc='#FFFFFF', ec='#AEC6CF', lw=1.5))
    ax.text(17, 78, "Environmental Sensor Engine\n(Telemetry Source: JSON)", fontsize=8.5, ha='center', va='center')

    ax.add_patch(patches.Rectangle((6, 57), 22, 12, fc='#FFFFFF', ec='#AEC6CF', lw=1.5))
    ax.text(17, 63, "NIST SP 800-38D AES-GCM\n- 256-bit Symmetric Key\n- 96-bit CSPRNG Nonce\n- 128-bit GHASH Tag (AAD)", fontsize=8, ha='center', va='center')

    ax.add_patch(patches.Rectangle((6, 42), 22, 11, fc='#FFFFFF', ec='#AEC6CF', lw=1.5))
    ax.text(17, 47.5, "Lifecycle FSM & Counter\n(Bounded M = 3 Invocations)\n- In-band Key ID Signaling", fontsize=8, ha='center', va='center')

    ax.add_patch(patches.Rectangle((6, 25), 22, 13, fc=c_qkd, ec=c_qkd_b, lw=1.5))
    ax.text(17, 31.5, "QKD Peer A (Alice)\n- State Prep (Z, X Bases)\n- Sifting & QBER Check\n- Cascade & Toeplitz PA", fontsize=8, ha='center', va='center', fontweight='bold', color=c_qkd_b)

    # 2. Eclipse Mosquitto Broker (Center)
    rect_broker = patches.FancyBboxPatch((38, 48), 24, 44, boxstyle="round,pad=1.5", fc=c_broker, ec=c_broker_b, lw=2)
    ax.add_patch(rect_broker)
    ax.text(50, 88, "Eclipse Mosquitto Broker", fontsize=11, fontweight='bold', ha='center', color=c_broker_b)
    ax.text(50, 84, "Native v2.0.18 Daemon", fontsize=8.5, ha='center', color='#7D6608')

    ax.add_patch(patches.Rectangle((40, 68), 20, 12, fc='#FFFFFF', ec='#FAD7A0', lw=1.5))
    ax.text(50, 74, "TCP Socket (Port 1883)\nTLS Socket (Port 8883)\nQoS 1 PUBACK Guarantee", fontsize=8, ha='center', va='center')

    ax.add_patch(patches.Rectangle((40, 52), 20, 12, fc='#FFFFFF', ec='#FAD7A0', lw=1.5))
    ax.text(50, 58, "Topic Demux / Routing:\n• iot/telemetry/encrypted\n• iot/control/rekey", fontsize=8, ha='center', va='center')

    # Simulated Quantum Channel (Bottom Center)
    rect_qchan = patches.FancyBboxPatch((36, 12), 28, 26, boxstyle="round,pad=1.5", fc=c_qkd, ec=c_qkd_b, lw=2, linestyle='--')
    ax.add_patch(rect_qchan)
    ax.text(50, 34, "Simulated Quantum Channel", fontsize=10, fontweight='bold', ha='center', color=c_qkd_b)
    ax.text(50, 24, "Qiskit Aer Statevector Simulation\n- Depolarizing Channel (noise <= 0.08)\n- Intercept-Resend Attacker (p <= 1.0)\n- Noisy Polarization Basis States", fontsize=8, ha='center', va='center')

    # 3. Cloud Receiver Node (Bob)
    rect_cloud = patches.FancyBboxPatch((70, 20), 26, 72, boxstyle="round,pad=1.5", fc=c_cloud, ec=c_cloud_b, lw=2)
    ax.add_patch(rect_cloud)
    ax.text(83, 88, "Cloud Ingestion (Bob)", fontsize=11, fontweight='bold', ha='center', color=c_cloud_b)

    ax.add_patch(patches.Rectangle((72, 73), 22, 10, fc='#FFFFFF', ec='#D2B4DE', lw=1.5))
    ax.text(83, 78, "MQTT Receiver & Consumer\n- Paho-MQTT 2.x Client\n- QoS 1 Acknowledgement", fontsize=8.5, ha='center', va='center')

    ax.add_patch(patches.Rectangle((72, 57), 22, 12, fc='#FFFFFF', ec='#D2B4DE', lw=1.5))
    ax.text(83, 63, "AEAD Integrity & Decryptor\n- GHASH Verification\n- Constant-time Tag Check\n- Nonce Deduplication", fontsize=8, ha='center', va='center')

    ax.add_patch(patches.Rectangle((72, 42), 22, 11, fc='#FFFFFF', ec='#D2B4DE', lw=1.5))
    ax.text(83, 47.5, "Dual-Key Acceptance Window\n- In-flight Grace Period (K_i, K_i+1)\n- Ephemeral Key Zeroization", fontsize=8, ha='center', va='center')

    ax.add_patch(patches.Rectangle((72, 25), 22, 13, fc=c_qkd, ec=c_qkd_b, lw=1.5))
    ax.text(83, 31.5, "QKD Peer B (Bob)\n- Basis Choice (Z, X Bases)\n- Parity Reconciliation\n- Toeplitz Extraction", fontsize=8, ha='center', va='center', fontweight='bold', color=c_qkd_b)

    # Connecting Arrows
    ax.annotate("", xy=(38, 74), xytext=(30, 74),
                arrowprops=dict(facecolor=c_edge_b, edgecolor=c_edge_b, width=2, headwidth=7))
    ax.text(34, 76, "MQTT\nPublish", fontsize=8, ha='center', color=c_edge_b, fontweight='bold')

    ax.annotate("", xy=(70, 74), xytext=(62, 74),
                arrowprops=dict(facecolor=c_cloud_b, edgecolor=c_cloud_b, width=2, headwidth=7))
    ax.text(66, 76, "MQTT\nDelivery", fontsize=8, ha='center', color=c_cloud_b, fontweight='bold')

    ax.annotate("", xy=(36, 25), xytext=(28, 28),
                arrowprops=dict(arrowstyle="<->", color=c_qkd_b, lw=2))
    ax.annotate("", xy=(72, 28), xytext=(64, 25),
                arrowprops=dict(arrowstyle="<->", color=c_qkd_b, lw=2))

    ax.annotate("", xy=(72, 35), xytext=(28, 35),
                arrowprops=dict(arrowstyle="<->", color='#5D6D7E', lw=1.5, linestyle=':'))
    ax.text(50, 39, "Classical Public Channel (Basis Sifting, Cascade Parities, Seed)", fontsize=7.5, ha='center', color='#34495E', style='italic')

    plt.savefig(os.path.join(FIGURES_DIR, "fig_arch_system.png"), dpi=300, bbox_inches='tight')
    plt.savefig(os.path.join(FIGURES_DIR, "fig_arch_system.pdf"), bbox_inches='tight')
    plt.close()
    print("Created fig_arch_system.png/pdf")

def create_bb84_workflow_diagram():
    fig, ax = plt.subplots(figsize=(10, 7), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    steps = [
        ("1. Quantum State Preparation", "Alice generates raw random bits a in {0,1}^N\nAlice selects random bases b_A in {Z, X}^N\nPrepares quantum states: |0>, |1>, |+>, |->", 90, '#EBF5FB', '#2980B9'),
        ("2. Quantum Channel Transmission", "Qubits sent over quantum channel (simulated Aer statevector)\nChannel introduces noise lambda; optional Eve intercepts with probability p", 74, '#E8F8F5', '#16A085'),
        ("3. Quantum Measurement & Basis Sifting", "Bob chooses random bases b_B in {Z, X}^N and measures qubits\nAlice and Bob broadcast bases b_A, b_B over classical public channel\nDiscard incompatible bases (b_A != b_B); retain Sifted Key (m ~ N/2)", 56, '#FEF9E7', '#F39C12'),
        ("4. Parameter Estimation & QBER Evaluation", "Randomly sample 50% of sifted key to test error rate:\nQBER = e / k_sample. Disclosed sample bits are discarded.\nAbort threshold evaluation: Is QBER <= 11%?", 37, '#FDEDEC', '#E74C3C'),
        ("5. Post-Processing: Error Reconciliation & PA", "If QBER <= 11%, proceed to 4-Pass Cascade Reconciliation\nand 2-Universal Toeplitz Privacy Amplification over GF(2)\nFinal output: Shared secret key K in {0,1}^256", 18, '#F4ECF7', '#8E44AD')
    ]

    for title, desc, y, fc, ec in steps:
        rect = patches.FancyBboxPatch((15, y - 6), 70, 13, boxstyle="round,pad=1.0", fc=fc, ec=ec, lw=2)
        ax.add_patch(rect)
        ax.text(50, y + 4.5, title, fontsize=10, fontweight='bold', ha='center', color=ec)
        ax.text(50, y - 0.5, desc, fontsize=8.5, ha='center', va='center', color='#2C3E50')

    for y in [84, 68, 50, 31]:
        ax.annotate("", xy=(50, y - 7), xytext=(50, y),
                    arrowprops=dict(facecolor='#7F8C8D', edgecolor='#7F8C8D', width=2, headwidth=6))

    ax.annotate("", xy=(92, 37), xytext=(85, 37),
                arrowprops=dict(facecolor='#E74C3C', edgecolor='#E74C3C', width=1.5, headwidth=5))
    rect_abort = patches.FancyBboxPatch((88, 32), 10, 10, boxstyle="round,pad=0.5", fc='#FADBD8', ec='#C0392B', lw=1.5)
    ax.add_patch(rect_abort)
    ax.text(93, 37, "ABORT\nQBER > 11%\n(Eve Alert)", fontsize=7.5, fontweight='bold', ha='center', va='center', color='#922B21')

    plt.savefig(os.path.join(FIGURES_DIR, "fig_bb84_workflow.png"), dpi=300, bbox_inches='tight')
    plt.savefig(os.path.join(FIGURES_DIR, "fig_bb84_workflow.pdf"), bbox_inches='tight')
    plt.close()
    print("Created fig_bb84_workflow.png/pdf")

def create_reconciliation_pa_diagram():
    fig, ax = plt.subplots(figsize=(10, 7.5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    ax.text(50, 96, "Classical Post-Processing Pipeline: Error Reconciliation & Privacy Amplification",
            fontsize=11, fontweight='bold', ha='center', color='#2C3E50')

    rect1 = patches.FancyBboxPatch((15, 82), 70, 9, boxstyle="round,pad=0.8", fc='#EBF5FB', ec='#2980B9', lw=1.5)
    ax.add_patch(rect1)
    ax.text(50, 88, "Sifted Reconciled Key Candidate (m bits)", fontsize=9.5, fontweight='bold', ha='center', color='#2980B9')
    ax.text(50, 84.5, "Raw sifted bits post-parameter estimation (m ~ N/4 after 50% sample discard)", fontsize=8, ha='center')

    ax.annotate("", xy=(50, 78), xytext=(50, 82), arrowprops=dict(facecolor='#7F8C8D', edgecolor='#7F8C8D', width=1.5, headwidth=5))

    rect2 = patches.FancyBboxPatch((10, 48), 80, 29, boxstyle="round,pad=1.0", fc='#FEF9E7', ec='#F39C12', lw=2)
    ax.add_patch(rect2)
    ax.text(50, 73.5, "Modified 4-Pass Cascade Error Reconciliation", fontsize=10, fontweight='bold', ha='center', color='#B9770E')

    passes = [
        "Pass 1: Block partitioning k_1 = ceil(0.73 / QBER). Parity exchange. Binary search locates errors.",
        "Pass 2: Block size k_2 = 2 * k_1. Random permutation pi_2. Parity check and recursive correction.",
        "Pass 3: Block size k_3 = 4 * k_1. Random permutation pi_3. Backtracking corrects residual errors.",
        "Pass 4: Block size k_4 = 8 * k_1. Random permutation pi_4. Final verification and exact parity count."
    ]
    for idx, p_text in enumerate(passes):
        y_p = 67.5 - idx * 5.2
        ax.text(14, y_p, p_text, fontsize=8, ha='left', va='center')

    rect_leak = patches.Rectangle((14, 49.5), 72, 4.5, fc='#FFFFFF', ec='#E67E22', lw=1)
    ax.add_patch(rect_leak)
    ax.text(50, 51.7, "Exact Leakage Tracking: leak_EC = Sum of bits revealed across all 4 passes (Public Classical Log)",
            fontsize=8, fontweight='bold', ha='center', va='center', color='#D35400')

    ax.annotate("", xy=(50, 43), xytext=(50, 48), arrowprops=dict(facecolor='#7F8C8D', edgecolor='#7F8C8D', width=1.5, headwidth=5))

    rect3 = patches.FancyBboxPatch((10, 16), 80, 26, boxstyle="round,pad=1.0", fc='#E8F8F5', ec='#16A085', lw=2)
    ax.add_patch(rect3)
    ax.text(50, 39, "Privacy Amplification via 2-Universal Toeplitz Hashing", fontsize=10, fontweight='bold', ha='center', color='#117A65')

    pa_desc = [
        "1. Construct Toeplitz Matrix T in GF(2)^(l x m) defined by random seed S in {0,1}^(l + m - 1).",
        "2. Finite-Key Leftover Hash Lemma Extraction Bound (eps_sec = 10^-10):",
        "   l = floor( m * [1 - h_2(QBER_max)] - leak_EC - 2 * log_2(1 / eps_sec) )",
        "3. Finite-Key Regimes: N=1536 yields l >= 256 for lambda <= 0.035; lambda=0.05 requires N=2048; lambda=0.08 requires N=3072.",
        "4. GF(2) Matrix Multiplication: K_final = T * K_reconciled (mod 2) in {0,1}^256."
    ]
    for idx, d_text in enumerate(pa_desc):
        y_d = 34.5 - idx * 4.2
        ax.text(14, y_d, d_text, fontsize=7.8, ha='left', va='center')

    ax.annotate("", xy=(50, 11), xytext=(50, 16), arrowprops=dict(facecolor='#16A085', edgecolor='#16A085', width=1.5, headwidth=5))

    rect_out = patches.FancyBboxPatch((25, 2), 50, 8, boxstyle="round,pad=0.8", fc='#D5F5E3', ec='#27AE60', lw=2)
    ax.add_patch(rect_out)
    ax.text(50, 6, "256-Bit Cryptographically Secure Key (K_final)\nDispatched to AES-256-GCM Session Key Store",
            fontsize=8.5, fontweight='bold', ha='center', va='center', color='#196F3D')

    plt.savefig(os.path.join(FIGURES_DIR, "fig_reconciliation_pa.png"), dpi=300, bbox_inches='tight')
    plt.savefig(os.path.join(FIGURES_DIR, "fig_reconciliation_pa.pdf"), bbox_inches='tight')
    plt.close()
    print("Created fig_reconciliation_pa.png/pdf")

def create_rekey_fsm_diagram():
    fig, ax = plt.subplots(figsize=(10, 6.5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    ax.text(50, 96, "Autonomous Rekey Finite State Machine (FSM) & Dual-Key Ingestion",
            fontsize=11, fontweight='bold', ha='center', color='#2C3E50')

    states = [
        ("ACTIVE_KEY\n(K_i Active, Counter c < M)", 16, 75, '#D4EFDF', '#229954'),
        ("REKEY_TRIGGERED\n(c >= M=3 Bound Reached)", 50, 75, '#FCF3CF', '#F1C40F'),
        ("BB84_NEGOTIATION\n(Qiskit Circuit + Cascade + PA)", 84, 75, '#E8F8F5', '#16A085'),
        ("KEY_SWAP_PENDING\n(K_i+1 Derived, Frame Tagged)", 84, 30, '#EBF5FB', '#2980B9'),
        ("DUAL_KEY_INGESTION\n(Accept K_i or K_i+1, In-Flight Grace)", 50, 30, '#F4ECF7', '#8E44AD'),
        ("KEY_RETIREMENT\n(Zeroize K_i, Promote K_i+1, Reset c=1)", 16, 30, '#FDEDEC', '#E74C3C')
    ]

    for label, x, y, fc, ec in states:
        rect = patches.FancyBboxPatch((x - 14, y - 8), 28, 16, boxstyle="round,pad=1.0", fc=fc, ec=ec, lw=2)
        ax.add_patch(rect)
        ax.text(x, y, label, fontsize=8.5, fontweight='bold', ha='center', va='center', color='#1A252F')

    # Transitions
    ax.annotate("", xy=(36, 75), xytext=(30, 75),
                arrowprops=dict(facecolor='#27AE60', edgecolor='#27AE60', width=2, headwidth=6))
    ax.text(33, 81, "Invocation\nc = 3", fontsize=7.5, ha='center', fontweight='bold', color='#1E8449')

    ax.annotate("", xy=(70, 75), xytext=(64, 75),
                arrowprops=dict(facecolor='#F39C12', edgecolor='#F39C12', width=2, headwidth=6))
    ax.text(67, 81, "Synchronous\nRequest", fontsize=7.5, ha='center', fontweight='bold', color='#B9770E')

    ax.annotate("", xy=(84, 38), xytext=(84, 67),
                arrowprops=dict(facecolor='#16A085', edgecolor='#16A085', width=2, headwidth=6))
    ax.text(91, 52, "QKD Success\nQBER <= 11%\nPA l >= 256", fontsize=7.5, ha='center', color='#117A65')

    ax.annotate("", xy=(64, 30), xytext=(70, 30),
                arrowprops=dict(facecolor='#2980B9', edgecolor='#2980B9', width=2, headwidth=6))
    ax.text(67, 36, "Send K_i+1\nTagged Frame", fontsize=7.5, ha='center', fontweight='bold', color='#1F618D')

    ax.annotate("", xy=(30, 30), xytext=(36, 30),
                arrowprops=dict(facecolor='#8E44AD', edgecolor='#8E44AD', width=2, headwidth=6))
    ax.text(33, 36, "Verify Tag\nACK Received", fontsize=7.5, ha='center', fontweight='bold', color='#6C3483')

    ax.annotate("", xy=(16, 67), xytext=(16, 38),
                arrowprops=dict(facecolor='#E74C3C', edgecolor='#E74C3C', width=2, headwidth=6))
    ax.text(9, 52, "Zeroize K_i\nCycle Next\nGeneration", fontsize=7.5, ha='center', color='#922B21')

    ax.annotate("", xy=(12, 83), xytext=(20, 83),
                arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=-1.2", lw=1.5, color='#27AE60'))
    ax.text(16, 92, "Encrypt message (c < 3)", fontsize=7.5, ha='center', color='#1E8449')

    plt.savefig(os.path.join(FIGURES_DIR, "fig_rekey_fsm.png"), dpi=300, bbox_inches='tight')
    plt.savefig(os.path.join(FIGURES_DIR, "fig_rekey_fsm.pdf"), bbox_inches='tight')
    plt.close()
    print("Created fig_rekey_fsm.png/pdf")

def create_supplementary_tables():
    lit_md = """# Table Lit-Comp: Comprehensive Systematic Prior-Art Comparison Matrix

| Ref | First Author & Year | Quantum Layer | Execution Environment | Error Reconciliation | Parity Leakage Accounted | Privacy Amplification | Finite-Key LHL Bounds | Symmetric Cipher | AEAD Mode | Nonce Strategy | MQTT Broker Transport | Rekeying Trigger | Stream Continuity | Open Tests |
|:---|:---|:---|:---|:---|:---:|:---|:---:|:---|:---:|:---|:---|:---|:---:|:---:|
| **P1** | Alshowkan et al. (2022) | Physical Entanglement | ORNL Fiber Testbed | Proprietary Hardware | Yes | Hardware Toeplitz | Pool Bounds | AES-128 GMAC | Auth Only | Monotonic Counter | Custom SCADA/MQTT | Pre-shared Pool | No In-Stream Rekey | None |
| **P2** | Farooq et al. (2024) | Simulated BB84/B92 | Qiskit Aer | Basic Parity Sifting | No | Heuristic Truncation | None | ChaCha20 / AES | AEAD | Static / Undisclosed | WebSockets (Simulated) | Manual Session | Stream Paused | None |
| **P3** | Aloun et al. (2026) | Simulated Network | SimPy / NetworkX | Simulated Model | No | Algorithmic Extraction | Heuristic | Adaptive (OTP/AES) | AEAD | Sim Timestamp | Simulated Topology | Adaptive FSM | Sim Transitions | Scripts |
| **P4** | Rakshit et al. (2025) | None (Classical) | ESP32 / RPi 5 | N/A (Classical) | N/A | HKDF-SHA256 | N/A | AES-GCM (128/256) | AEAD | Counter + Timestamp | Mosquitto TCP | DSEKP Invocations | Continuous Header | Preprint |
| **P5** | Rao et al. (2026) | Simulated BB84+QRNG | Gateway Hardware | Hamming Codes | No | Truncated SHA-3 | Heuristic | ASCON-128 / Kyber | AEAD | Timestamp + Salt | Mosquitto TLS | Periodic Timer | Stream Pauses | Closed |
| **P6** | Kaganurmath (2023) | Simulated BB84/B92 | Qiskit Simulation | Parity Checks | No | SHA-256 Hash | None | AES-128-CBC | None | Fixed IV | In-Memory Channel | None | N/A (Single Key) | None |
| **P7** | Sun et al. (2023) | Mathematical Model | Theory Only | Information Bound | Yes | Shannon Deduction | Bounds | AES-256-GCM | AEAD | Counter | CoAP / MQTT Model | Periodic Dynamic | Theoretical Model | Theory |
| **P8** | Razzaq et al. (2021) | Basic BB84 Model | Python Script | None (Ideal) | No | Direct Bit Truncation | None | AES-128-ECB | None | None (ECB) | HiveMQ Public Broker | None | N/A (Single Key) | None |
| **P9** | Perez-Pena (2024) | Synthetic QRNG Stream | Sensor Testbed | N/A (QRNG) | N/A | Matrix Mult | N/A | AES-256-CBC | None | Sequential IV | Mosquitto TCP | Fixed Timer | Stream Pauses | Paper |
| **P10**| Soni & Sharma (2025) | Literature Survey | Survey (140+ papers)| Comprehensive Survey | N/A | Surveyed Methods | N/A | Multiple Ciphers | Surveyed | Surveyed Nonces | MQTT / CoAP / DDS | Surveyed KMS | Identified Gap | Survey |
| **P11**| **Our Work (2026)** | **Simulated BB84** | **Qiskit Aer + OS Sockets** | **4-Pass Mod. Cascade** | **Yes** | **2-Universal Toeplitz** | **Rigorous** | **AES-256-GCM** | **AEAD** | **96-bit CSPRNG** | **Mosquitto TCP/TLS** | **Invocation ($M=3$)** | **Zero Loss In-Band** | **59 Tests** |
"""
    with open(os.path.join(TABLES_DIR, "Table_Lit_Comparison.md"), "w", encoding="utf-8") as f:
        f.write(lit_md)

    sec_md = """# Table Sec-Assump: Cryptographic and Operational Security Assumptions & Limitations

| Dimension | Scope / Assumption | Technical Justification & Bound | Failure Mode / Boundary |
|:---|:---|:---|:---|
| **Quantum Layer** | Simulated Statevectors via IBM Qiskit Aer | Evaluates protocol dynamics, QBER response, and post-processing without physical optical fiber artifacts | Does not model detector dead time, dark count rates, or continuous-variable thermal dispersion |
| **Classical Channel** | Authenticated Classical Channel | Required for BB84 basis sifting and Cascade parity exchange to prevent active man-in-the-middle manipulation | If unauthenticated, Eve can split communication via classical MITM; assumes pre-shared seed or PQC digital signature |
| **Error Reconciliation** | Modified 4-Pass Cascade Algorithm | Parity leakage strictly tracked: leak_EC = sum of revealed bits. Corrects error rates up to QBER <= 11% | Beyond 11%, protocol aborts deterministically; double-counting avoided by tracking unique parity disclosures |
| **Privacy Amplification** | 2-Universal Toeplitz Hashing over GF(2) | Leftover Hash Lemma ensures information-theoretic security against Eve: l = m[1 - h_2(QBER)] - leak_EC - 2*log_2(1/eps_sec) | Finite-key bound constraint: N=1536 operates up to lambda <= 0.035; lambda=0.05 requires N=2048; lambda=0.08 requires N=3072 |
| **Symmetric Cipher** | NIST SP 800-38D AES-256-GCM | Authenticated Encryption with Associated Data (AEAD); provides IND-CCA2 confidentiality and INT-CTXT integrity | Nonce reuse catastrophically breaks GHASH authenticity; eliminated via 96-bit CSPRNG per packet + M=3 rekeying |
| **Key Lifecycle** | Invocation Bounding (M=3) & Dual-Key Window | Limits key exposure to exactly 3 messages before autonomous rollover; receiver dual-key window tolerates out-of-order in-flight frames | Forward secrecy is bounded per 3-message epoch; requires secure volatile memory zeroization upon retirement |
| **Transport Security** | Native Eclipse Mosquitto v2.0.18 | Real OS TCP/IP and TLS sockets; QoS 1 PUBACK guarantees message delivery over lossy channels | Broker is untrusted for data confidentiality (payload encrypted end-to-end); broker availability is relied upon |
| **Endpoint Hardware** | Trusted Node Boundary | Assumes IoT microcontroller and Cloud Server internal memory are not compromised by rootkits or cold-boot attacks | If endpoint RAM is physically compromised, active symmetric keys can be extracted; hardware enclave (TEE) advised |
"""
    with open(os.path.join(TABLES_DIR, "Table_Security_Assumptions.md"), "w", encoding="utf-8") as f:
        f.write(sec_md)

    exp_md = """# Table Exp-Config: Hardware, Software, and Protocol Parameter Configuration

| Parameter Category | Configuration Attribute | Specification / Value |
|:---|:---|:---|
| **Host Environment** | Operating System / Kernel | Windows 11 Education 64-bit (OS Build 26100.3194) |
| | Processor / Microarchitecture | AMD Ryzen / x86_64 @ 3.20 GHz, Multi-core |
| | Physical Memory | 16.0 GB DDR4 RAM |
| | Python Runtime | Python 3.12.3 (CPython 64-bit) |
| **Quantum Simulation** | Simulator Backend | IBM Qiskit Aer 0.14.2 (Statevector Simulator) |
| | Quantum Protocol | 4-State BB84 (Polarization / Phase Bases: Z, X) |
| | Circuit Block Sizes (N) | 512, 1024, 1536, 2048, 3072, 4096 qubits |
| | Channel Noise Model | Depolarizing channel with bit/phase flip parameter lambda in [0.00, 0.08] |
| | Adversary Model | Intercept-resend eavesdropper with interception probability p in [0.0, 1.0] |
| | Abort Threshold | QBER_abort = 11.00% (0.11) |
| **Post-Processing** | Error Reconciliation | Modified 4-Pass Cascade Algorithm with block size k_1 = ceil(0.73 / QBER) |
| | Parity Tracking | Exact classical bit accounting: leak_EC = sum of revealed bits across passes 1-4 |
| | Universal Hashing | 2-Universal Toeplitz matrix multiplication over GF(2) |
| | Security Parameter | eps_sec = 10^-10 (2 * log_2(1 / eps_sec) ~ 66.44 bits) |
| | Derived Key Length | 256 bits (32 bytes) |
| **Cryptography** | Cipher Specification | AES-256 in Galois/Counter Mode (NIST SP 800-38D) |
| | Cryptographic Backend | `cryptography` Python library (OpenSSL 3.0+ engine) |
| | Nonce (IV) Construction | 96-bit (12-byte) Cryptographically Secure Pseudo-Random Number Generator (CSPRNG) |
| | Authentication Tag | 128-bit (16-byte) GHASH GMAC Tag over GF(2^128) |
| | Associated Data (AAD) | Canonical JSON: {"device_id": ..., "timestamp": ..., "seq": ..., "key_id": ...} |
| **MQTT Transport** | Broker Software | Native Eclipse Mosquitto v2.0.18 Daemon (C binary) |
| | Transport Protocols | Plain TCP (Port 1883) & TLS v1.3 with Mutual Certificate Auth (Port 8883) |
| | Client Library | Eclipse Paho-MQTT 2.1.0 (Python) |
| | Quality of Service (QoS) | QoS 1 (At least once with PUBACK handshake) |
| | Telemetry Payload Sizes | 64, 128, 256, 512, 1024, 2048 bytes |
| **Key Lifecycle** | Invocation Threshold | Deterministic rollover at M = 3 encrypted transmissions |
| | Grace Window | Dual-key receiver cache (K_i, K_i+1) for in-flight packet deduplication |
| | Storage Persistence | SQLite 3 (iot_telemetry.db) with WAL mode; zeroization in RAM |
"""
    with open(os.path.join(TABLES_DIR, "Table_Exp_Config.md"), "w", encoding="utf-8") as f:
        f.write(exp_md)

    print("Created Table_Lit_Comparison.md, Table_Security_Assumptions.md, and Table_Exp_Config.md")

if __name__ == "__main__":
    create_system_architecture_diagram()
    create_bb84_workflow_diagram()
    create_reconciliation_pa_diagram()
    create_rekey_fsm_diagram()
    create_supplementary_tables()
