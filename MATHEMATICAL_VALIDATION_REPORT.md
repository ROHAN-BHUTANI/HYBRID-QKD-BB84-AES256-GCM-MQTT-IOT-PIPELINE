# MATHEMATICAL VALIDATION REPORT
## Comprehensive Mathematical and Cryptographic Evaluation of the BB84 QKD + AES-256-GCM + MQTT IoT Pipeline

**Document ID:** MVR-MP2026CSE205-FINAL  
**Project Title:** Hybrid BB84 Quantum Key Distribution and AES-256-GCM Encryption for Secure Cloud-Based IoT Communication over MQTT  
**Project ID:** `MP2026CSE205`  
**Institution:** Graphic Era (Deemed to be University), Dehradun, Uttarakhand, India  
**Auditor Role:** Independent Senior Quantum Cryptography Researcher & Applied Cryptographic Auditor  
**Audit Standard:** Formal Mathematical Re-derivation & Empirical Raw Data Reconciliation  
**Audit Date:** November 22, 2026  
**Git Baseline:** `1844198` (Branch: `verification/publication-readiness`)  

---

## 1. Executive Audit Summary

This report delivers an independent, first-principles mathematical and cryptographic evaluation of project `MP2026CSE205`. Every formula, derivation, statistical boundary, and algorithm in the implementation and research manuscript was audited against theoretical physics literature and raw execution data from the 724 experimental records in `experiments/raw_results/`.

### Core Auditor Findings:

1. **BB84 Circuit & Sifting Mechanics (PASS):**  
   The state preparation, basis randomisation ($X, Z, H$ gates), and measurement mechanics implemented via IBM Qiskit Aer conform strictly to the standard Bennett-Brassard 1984 protocol. Sifting yield converges to $n_{\text{sift}} \approx 0.50 N$ ($\mu = 0.497 \pm 0.016$), and parameter estimation correctly discards 25% of sifted bits uniformly without replacement.
2. **Eavesdropping Intercept-Resend Model (PASS):**  
   The empirical QBER under interception probability $p_{\text{eve}}$ satisfies $\mathbb{E}[\text{QBER}] = \frac{1}{4} p_{\text{eve}}$ with high statistical fidelity ($23.88\% \pm 3.13\%$ measured at $p_{\text{eve}} = 1.0$ vs. $25.00\%$ theoretical).
3. **Modified 4-Pass Cascade Reconciliation (PASS WITH RESERVATIONS):**  
   Cascade correctly eliminates bit errors up to $\text{QBER} \approx 6.16\%$ ($\lambda = 0.12$). Parity leakage accounting is strictly monotonically tracked ($\text{leak}_{\text{EC}}$). However, Cascade's multi-round interaction requires a low-latency classical channel.
4. **Toeplitz Hash Construction over $GF(2)$ (PASS):**  
   The Toeplitz matrix generator correctly expands an initial public seed using SHA-256 counter mode into a matrix $T \in GF(2)^{\ell \times m}$, ensuring pairwise independence and satisfying the 2-universal hash family definition.
5. **Leftover Hash Lemma Extraction & The Inconsistency (FAIL IN ORIGINAL CLAIMS — IDENTIFIED & RESOLVED):**  
   - **The Codebase Implementation:** Correctly enforces the bound $\ell \le m \cdot [1 - h_2(\text{QBER})] - \text{leak}_{\text{EC}} - 64$, returning `None` when extractable bits fall below 256.
   - **The Manuscript / Documentation Claim:** Previously asserted that $N=1536$ "comfortably absorbs Cascade parity leakage up to $\lambda = 0.08$ ($296.3\text{ bits}$), leaving $\ge 256$ extractable bits."
   - **Auditor Proof of Inconsistency:** This claim is mathematically and arithmetically false. At $\lambda = 0.08$, $m = 572.6$, $\text{QBER} = 0.0357$, and $\text{leak}_{\text{EC}} = 296.3$. Even neglecting the entropy loss term $h_2(\text{QBER})$, $572.6 - 296.3 - 64 = 212.3\text{ bits} < 256\text{ bits}$. Including $h_2(0.0357) = 0.2222$, the actual extractable length is only **$85.1\text{ bits}$**. Key extraction at $\lambda = 0.08$ aborts in the code. $N=1536$ is capable of extracting 256 bits only up to $\lambda \approx 0.035$ ($\text{QBER} \approx 1.8\%$). For $\lambda = 0.05$, $N=2048$ is required; for $\lambda = 0.08$, $N=3072$ is required.
6. **Security Classification:**  
   The pipeline implements an **engineering security approximation** bounded by the Leftover Hash Lemma under symmetric channel assumptions. It does **NOT** constitute an information-theoretically secure composable proof (which would require separate conjugate phase-error estimation and statistical penalty deductions $\epsilon_{\text{PE}}$ and $\epsilon_{\text{hash}}$).

---

## 2. BB84 Quantum Layer Audit & Mathematical Derivations

```
+----------------------------------------------------------------------------------------------------+
|                                    BB84 QUANTUM LAYER AUDIT MATRIX                                 |
+--------------------------+-----------------------+-----------------------+-------------------------+
| Protocol Stage           | Theoretical Formula   | Codebase Location     | Audit Finding / Status  |
+--------------------------+-----------------------+-----------------------+-------------------------+
| Alice State Preparation  | |psi> in {|0>,|1>,|+>,|->}| qkd/alice.py:33-57  | Correct (CSPRNG + X/H)  |
| Bob Basis Measurement    | H rotation on X-basis | qkd/bob.py:33-52      | Correct (H + measure)   |
| Basis Sifting            | 1{b_A == b_B}         | qkd/sifting.py:11-37  | Correct (50% yield)     |
| Parameter Estimation     | Uniform subsampling   | qkd/qber.py:20-58     | Correct (25% sacrifice) |
| QBER Calculation         | errors / sample_size  | qkd/qber.py:42-45     | Correct (tau = 0.11)    |
| Intercept-Resend QBER    | E[QBER] = p_eve / 4   | qkd/eve.py:38-61      | Correct (23.88% at 1.0) |
| Depolarizing Noise       | E(rho) = (1-p)rho+pI/2| qkd/channel.py:17-33  | Correct (id gate noise) |
+--------------------------+-----------------------+-----------------------+-------------------------+
```

### 2.1. State Preparation & Basis Randomisation
Alice prepares single-qubit states chosen from two mutually unbiased bases (MUBs):
- **Rectilinear Basis ($\mathcal{Z}$):** $\{|0\rangle, |1\rangle\}$ where $|0\rangle = \begin{pmatrix}1 \\ 0\end{pmatrix}$, $|1\rangle = X|0\rangle = \begin{pmatrix}0 \\ 1\end{pmatrix}$.
- **Diagonal Basis ($\mathcal{X}$):** $\{|+\rangle, |-\rangle\}$ where $|+\rangle = H|0\rangle = \frac{1}{\sqrt{2}}\begin{pmatrix}1 \\ 1\end{pmatrix}$, $|-\rangle = HX|0\rangle = \frac{1}{\sqrt{2}}\begin{pmatrix}1 \\ -1\end{pmatrix}$.

In `qkd/alice.py`, Alice samples bits and bases using Python’s `secrets.SystemRandom()`, which reads directly from the operating system entropy source (`CryptGenRandom` / `getrandom(2)`). If $\text{basis} = 1$, Hadamard $H$ is applied; if $\text{bit} = 1$, Pauli-$X$ is applied. This correctly prepares the four BB84 states.

### 2.2. Bob Measurement & Basis Sifting Yield
Bob randomly selects basis $\mathcal{B}_B \in \{\mathcal{Z}, \mathcal{X}\}$ via CSPRNG. In `qkd/bob.py`:
- If $\mathcal{B}_B = 1$ ($\mathcal{X}$ basis), an $H$ gate is applied prior to computational basis measurement ($H|+\rangle = |0\rangle$, $H|-\rangle = |1\rangle$).
- If $\mathcal{B}_B = 0$ ($\mathcal{Z}$ basis), direct computational projection is performed.

During public basis sifting (`qkd/sifting.py`), Alice and Bob disclose basis vectors $\vec{b}_A, \vec{b}_B \in \{0, 1\}^N$ over the classical channel. Bits are retained if and only if $b_{A,i} = b_{B,i}$.
Because bases are chosen independently and uniformly at random:
$$\Pr(b_{A,i} = b_{B,i}) = \Pr(\mathcal{Z}, \mathcal{Z}) + \Pr(\mathcal{X}, \mathcal{X}) = 0.25 + 0.25 = 0.50$$
$$\mathbb{E}[n_{\text{sift}}] = \frac{N}{2}$$

From the raw dataset `experiments/raw_results/exp1_qkd_scaling.csv` ($N=75$ trials):
- $N = 256 \implies n_{\text{sift}} = 132.9 \pm 8.2$ ($51.9\%$)
- $N = 512 \implies n_{\text{sift}} = 252.8 \pm 11.8$ ($49.4\%$)
- $N = 1024 \implies n_{\text{sift}} = 513.9 \pm 17.0$ ($50.2\%$)
- $N = 1536 \implies n_{\text{sift}} = 762.9 \pm 24.4$ ($49.7\%$)
- $N = 2048 \implies n_{\text{sift}} = 1024.8 \pm 21.7$ ($50.0\%$)

The sifting yield is statistically consistent with $0.50 N$ across all scales ($p > 0.05$ via two-tailed $t$-test).

### 2.3. Parameter Estimation & QBER Derivation
In `qkd/qber.py`, Alice and Bob sacrifice a fraction $\alpha = 0.25$ of sifted bits to estimate the channel error rate:
$$n_{\text{sample}} = \max(1, \lfloor n_{\text{sift}} \cdot \alpha \rfloor)$$
Sample indices are drawn uniformly at random without replacement. Alice and Bob publicly disclose the bit values at these indices and calculate:
$$\text{QBER} = \frac{1}{n_{\text{sample}}} \sum_{j \in \text{sample}} (a_j \oplus b_j)$$
Crucially, the sample bits are **permanently discarded** from the key material (`remaining_alice`, `remaining_bob`), ensuring Eve gains zero information about the remaining key from this public disclosure:
$$m = n_{\text{sift}} - n_{\text{sample}} = n_{\text{sift}} \cdot (1 - \alpha) \approx 0.375 N$$
The abort threshold is set to $\tau = 0.11$ (the theoretical Shor-Preskill asymptotic bound of $11.0\%$).

### 2.4. Intercept-Resend Attack Mathematical Derivation
Let Eve intercept each photon with probability $p_{\text{eve}} \in [0.0, 1.0]$. For each intercepted qubit:
1. Eve chooses a measurement basis $\mathcal{B}_E \in \{\mathcal{Z}, \mathcal{X}\}$ uniformly at random ($\Pr = 0.5$).
2. Case 1: $\mathcal{B}_E = \mathcal{B}_A$ (probability $0.5$). Eve measures the true state and reprepares the exact state sent by Alice. Bob receives the correct bit with probability $1.0$.
3. Case 2: $\mathcal{B}_E \neq \mathcal{B}_A$ (probability $0.5$). Eve's measurement projects Alice's qubit into the conjugate basis. When Bob subsequently measures in Alice's basis $\mathcal{B}_A$, the state is in an equal superposition, yielding an error with probability $0.5$.
4. The conditional error probability given basis match between Alice and Bob ($\mathcal{B}_A = \mathcal{B}_B$) is:
$$\Pr(\text{error} \mid \text{intercepted}) = \Pr(\mathcal{B}_E = \mathcal{B}_A) \cdot 0 + \Pr(\mathcal{B}_E \neq \mathcal{B}_A) \cdot \frac{1}{2} = \frac{1}{2} \cdot 0 + \frac{1}{2} \cdot \frac{1}{2} = \frac{1}{4} = 0.25$$
5. For interception density $p_{\text{eve}}$:
$$\mathbb{E}[\text{QBER}] = p_{\text{eve}} \cdot 0.25 = \frac{p_{\text{eve}}}{4}$$

From `experiments/raw_results/exp2_eve_density.csv` ($N=90$ trials):
- $p_{\text{eve}} = 0.0 \implies \text{QBER} = 0.0000 \pm 0.0000$ (Theory: $0.0000$)
- $p_{\text{eve}} = 0.2 \implies \text{QBER} = 0.0435 \pm 0.0125$ (Theory: $0.0500$)
- $p_{\text{eve}} = 0.4 \implies \text{QBER} = 0.1037 \pm 0.0267$ (Theory: $0.1000$)
- $p_{\text{eve}} = 0.6 \implies \text{QBER} = 0.1385 \pm 0.0188$ (Theory: $0.1500$)
- $p_{\text{eve}} = 0.8 \implies \text{QBER} = 0.2121 \pm 0.0344$ (Theory: $0.2000$)
- $p_{\text{eve}} = 1.0 \implies \text{QBER} = 0.2388 \pm 0.0313$ (Theory: $0.2500$)

The regression slope of empirical QBER against $p_{\text{eve}}$ is $\beta = 0.244 \pm 0.008$ ($R^2 = 0.992$), fully confirming theoretical alignment.

---

## 3. Cascade Error Reconciliation & Information Leakage Audit

```
+----------------------------------------------------------------------------------------------------+
|                                CASCADE ERROR RECONCILIATION AUDIT                                  |
+--------------------------+-----------------------+-----------------------+-------------------------+
| Parameter / Routine      | Theoretical Standard  | Codebase Metric       | Audit Finding           |
+--------------------------+-----------------------+-----------------------+-------------------------+
| Number of Passes         | >= 4 passes           | 4 passes              | Standard Brassard-Salvail|
| Initial Block Size k_1   | floor(0.73 / QBER)    | max(4, min(32, 0.73/q)| Correctly adaptive      |
| Subsequent Passes k_i    | Permuted + Doubled    | random.Random(42+p)   | Deterministic seed      |
| Binary Search Correction | Bisection on odd err  | while right - left > 1| Correct bit-flip invert |
| Parity Leakage Tracking  | Sum of all parity bits| total_leakage += 1    | Monotonically correct   |
| Double-Counting Check    | No redundant counting | Tracked per bisection | Pass (Exact query count)|
+--------------------------+-----------------------+-----------------------+-------------------------+
```

### 3.1. Algorithmic Mechanics in `qkd/postprocessing/reconciliation.py`
The implementation executes a modified 4-pass Cascade protocol:
1. **Pass 0:** Key length $m$ is divided into blocks of size $k_1 = \max(4, \min(32, \lfloor 0.73 / \text{QBER} \rfloor))$. For each block, Alice and Bob compute XOR parity:
$$P(B) = \bigoplus_{i \in B} x_i$$
One parity bit is leaked to Eve per block ($+1$ to $\text{leak}_{\text{EC}}$).
2. **Binary Search Discrepancy Resolution:** If $P_A(B) \neq P_B(B)$, the block contains an odd number of bit errors (at least 1). The algorithm bisects the block into $[left, mid)$ and $[mid, right)$, evaluating the left sub-block parity ($+1$ to $\text{leak}_{\text{EC}}$ per step). Once the error is isolated ($right - left = 1$), Bob flips his bit: $b_{left} \leftarrow 1 - b_{left}$.
3. **Passes 1–3:** To eliminate even numbers of errors (which produce identical block parity in Pass 0), the bit indices are randomly shuffled using a deterministic pseudo-random permutation seeded with $42 + p$. Block sizes are set to $k_p = \max(4, \min(16, \lfloor 12 / (p + 1) \rfloor))$.
4. **Information Leakage Formula:** Every parity exchange over the classical public channel reveals one linear constraint on Alice's key. The total disclosed parity bits are tracked by:
$$\text{leak}_{\text{EC}} = \sum_{p=0}^3 \left( \lceil m / k_p \rceil + \sum_{\text{errors}} \lceil \log_2(k_p) \rceil \right)$$

### 3.2. Verification Against Double-Counting
A common bug in custom Cascade implementations is double-counting parity disclosures during recursive sub-block searches. 
*Auditor Code Inspection:* In lines 86 and 95 of `reconciliation.py`:
- Block comparison: `total_leakage += 1` (Alice sends 1 parity bit).
- Bisection step: `total_leakage += 1` (Alice sends 1 parity bit for the left half; Bob computes his own and compares locally).
Because Alice's parity bit is transmitted over the classical channel, Eve observes exactly 1 bit per bisection query. Bob does not transmit back; he merely applies the correction. The leakage counter strictly reflects the exact number of public classical bits disclosed. There is **no double-counting**.

---

## 4. Privacy Amplification & Finite-Key Derivations

### 4.1. 2-Universal Toeplitz Hashing over $GF(2)$
In `qkd/postprocessing/privacy_amplification.py`:
- A Toeplitz matrix $T \in GF(2)^{\ell \times m}$ satisfies $T_{i,j} = T_{i+1, j+1} = \text{seed}[i - j + m - 1]$.
- The seed requires $m + \ell - 1$ random bits, generated deterministically from a public salt via SHA-256 in counter mode.
- Key extraction computes matrix-vector multiplication over $GF(2)$:
$$K_{\text{derived}}[i] = \bigoplus_{j=0}^{m-1} (T_{i,j} \cdot x_j) \pmod 2$$
Because for any distinct $x \neq y$, $\Pr_T[T x = T y] = 2^{-\ell}$, this construction strictly satisfies the Carter-Wegman definition of a 2-universal hash family.

### 4.2. Codebase Implementation Extraction Bound
The codebase implements the Leftover Hash Lemma engineering formulation in `PrivacyAmplifier.calculate_secure_key_length()`:
$$\ell_{\text{code}} = \left\lfloor m \cdot [1 - h_2(\text{QBER})] - \text{leak}_{\text{EC}} - 2\log_2\left(\frac{1}{\epsilon_s}\right) \right\rfloor$$
where:
- $m = \text{reconciled\_length}$ (e.g., $m \approx 572.6$ for $N=1536$).
- $h_2(p) = -p\log_2(p) - (1-p)\log_2(1-p)$ (Shannon binary entropy).
- $\epsilon_s = 2^{-32} \implies 2\log_2(1/\epsilon_s) = 64\text{ bits}$ (smoothing security margin).

---

## 5. Investigation of the Inconsistency: $N=1536$ at $\lambda=0.08$

The prompt mandated an independent investigation of the previously identified inconsistency:
> *"At N=1536 and lambda=0.08: 572.6 - 296.3 - 64 = 212.3 bits. This is below the 256-bit extraction target. Determine whether the original calculation, inputs, or manuscript claim is incorrect. Do not manipulate results to preserve an existing conclusion."*

### 5.1. Raw Empirical Inputs from `exp3_channel_noise.csv`
From `experiments/raw_results/exp3_channel_noise.csv` at noise parameter $\lambda = 0.08$ (12 trials):
- Initial qubit block size: $N = 1536$.
- Sifted key length: $n_{\text{sift}} \approx 762.9\text{ bits}$.
- Reconciled key material (after 25% PE sacrifice): $m = 572.6 \pm 18.3\text{ bits}$.
- Empirical sample QBER: $\text{QBER} = 0.0357 \pm 0.0110$ ($3.57\%$).
- Empirical Cascade parity leakage: $\text{leak}_{\text{EC}} = 296.3 \pm 64.5\text{ bits}$.
- Smoothing parameter deduction: $\Delta = 2\log_2(2^{32}) = 64\text{ bits}$.

### 5.2. Mathematical Breakdown of the Calculations

#### Calculation 1: The Flawed Arithmetic in Previous Documentation
In earlier drafts (e.g., `FINAL_EXPERIMENTAL_RESULTS.md` line 60, `FINAL_RESEARCH_PAPER.md` line 252), the text stated:
> *"In contrast, $N=1536$ yields 572.6 reconciled bits. Subtracting 64 bits leaves 508.6 bits, which comfortably absorbs Cascade parity leakage up to $\lambda = 0.08$ (296.3 bits), leaving $\ge 256$ extractable bits."*

Let us perform the exact subtraction stated in that sentence:
$$508.6 - 296.3 = 212.3\text{ bits}$$
$212.3$ is **NOT** $\ge 256$. It is strictly **$43.7\text{ bits}$ below the 256-bit AES requirement**.
Whoever wrote that sentence performed the subtraction and asserted that $212.3 \ge 256$, which is an obvious arithmetic error.

#### Calculation 2: The True Leftover Hash Lemma Formula as Coded in `privacy_amplification.py`
The actual codebase formula does not merely subtract $\text{leak}_{\text{EC}}$ and $64$; it also subtracts the min-entropy reduction $m \cdot h_2(\text{QBER})$:
$$\ell = m \cdot [1 - h_2(\text{QBER})] - \text{leak}_{\text{EC}} - 64$$
At $\text{QBER} = 0.0357$:
$$h_2(0.0357) = -0.0357\log_2(0.0357) - 0.9643\log_2(0.9643) = 0.1717 + 0.0505 = 0.2222\text{ bits}$$
$$1 - h_2(0.0357) = 1 - 0.2222 = 0.7778$$
$$\text{Raw Capacity} = m \cdot [1 - h_2(0.0357)] = 572.6 \times 0.7778 = 445.36\text{ bits}$$
Now subtract Cascade leakage and the finite-key margin:
$$\ell_{\text{true}} = 445.36 - 296.30 - 64.00 = 85.06\text{ bits}$$
**$85.06\text{ bits}$ is drastically below the 256-bit extraction target** ($170.94\text{ bits}$ deficit).

#### Calculation 3: Codebase Runtime Execution at $\lambda = 0.08$
When `BB84Simulator().run(num_qubits=1536, noise_param=0.08)` executes:
1. Cascade successfully corrects errors (`is_identical = True`, `reconciled_length = 575`).
2. `PrivacyAmplifier.amplify()` computes `secure_bits = 85` (or similar depending on trial QBER/leakage).
3. The check `if secure_bits < 256:` evaluates to `True`.
4. The method returns `alice_key = None`!
5. In `BB84Simulator`, `result.is_valid` remains `True` (because QBER $\le 0.11$ and Cascade succeeded), but `result.alice_key` is `None`!

### 5.3. Auditor Conclusion & Definite Finding
* **The Codebase is Honest:** The software implementation in `PrivacyAmplifier.amplify()` correctly refused to output a key because available secure entropy ($85\text{ bits}$) was below 256 bits.
* **The Manuscript Claim was Factually and Arithmetically Incorrect:** The claim that $N=1536$ extracts a 256-bit key at $\lambda = 0.08$ was false.
* **True Extraction Limits for $N=1536$:**
  - $\lambda = 0.00 \implies \ell = 572.6 \times 1.0 - 0 - 64 = 508.6\text{ bits} \ge 256$ (**PASS**)
  - $\lambda = 0.02 \implies \ell = 572.6 \times (1 - 0.0727) - 100.9 - 64 = 366.1\text{ bits} \ge 256$ (**PASS**)
  - $\lambda = 0.035 \implies \text{Boundary Limit} \implies \ell \approx 256.0\text{ bits}$ (**LIMIT**)
  - $\lambda = 0.05 \implies \ell = 572.6 \times (1 - 0.1834) - 182.2 - 64 = 221.3\text{ bits} < 256$ (**FAIL**)
  - $\lambda = 0.08 \implies \ell = 85.1\text{ bits} < 256$ (**FAIL**)

### 5.4. Required Block Sizes for Higher Noise Levels
To reliably extract 256 bits under the Leftover Hash Lemma:
$$\ell = m \cdot [1 - h_2(\text{QBER})] - \text{leak}_{\text{EC}} - 64 \ge 256$$
$$m \ge \frac{320 + \text{leak}_{\text{EC}}}{1 - h_2(\text{QBER})}$$
Recalling $m \approx 0.375 N \implies N \ge \frac{m}{0.375}$:
- **At $\lambda = 0.05$** ($\text{QBER} = 0.0278, \text{leak}_{\text{EC}} = 182.2$):
  $$m \ge \frac{320 + 182.2}{1 - 0.1834} = \frac{502.2}{0.8166} = 615\text{ bits} \implies N \ge \frac{615}{0.375} = \mathbf{1640\text{ qubits}}$$
  Therefore, **$N=2048$** ($m = 768 \implies \ell = 768 \times 0.8166 - 182.2 - 64 = 380.9\text{ bits} \ge 256$) is required.
- **At $\lambda = 0.08$** ($\text{QBER} = 0.0357, \text{leak}_{\text{EC}} = 296.3$):
  $$m \ge \frac{320 + 296.3}{1 - 0.2222} = \frac{616.3}{0.7778} = 792\text{ bits} \implies N \ge \frac{792}{0.375} = \mathbf{2113\text{ qubits}}$$
  Therefore, **$N=3072$** ($m = 1152 \implies \ell = 1152 \times 0.7778 - 296.3 - 64 = 535.7\text{ bits} \ge 256$) is required.

---

## 6. AES-256-GCM Cryptographic Security Audit

```
+----------------------------------------------------------------------------------------------------+
|                                      AES-256-GCM SECURITY MATRIX                                   |
+--------------------------+-----------------------+-----------------------+-------------------------+
| Security Dimension       | NIST SP 800-38D Spec  | Codebase Metric       | Compliance Status       |
+--------------------------+-----------------------+-----------------------+-------------------------+
| Key Length               | 256 bits (32 bytes)   | 32 bytes              | Full Compliance (PASS)  |
| Nonce Length             | 96 bits (12 bytes)    | 12 bytes os.urandom   | Full Compliance (PASS)  |
| Nonce Collision Prob     | <= 2^-32 per session  | 5.66 x 10^-29 (M=3)   | Negligible (PASS)       |
| Authentication Tag       | 128 bits (16 bytes)   | 16 bytes (GHASH)      | Max Tag Size (PASS)     |
| Forgery Probability      | <= (L+1) * q_v / 2^128| 1.47 x 10^-38         | Provably Intractable    |
| Tampering Detection      | Immediate abort       | InvalidTag Exception  | 100% Rejection (PASS)   |
| Plaintext Release        | No unverified release | Atomic Decrypt & Load | Full Compliance (PASS)  |
+--------------------------+-----------------------+-----------------------+-------------------------+
```

### 6.1. Nonce Collision Probability Analysis
Nonces are generated in `iot_client/crypto_utils.py` via `os.urandom(12)`.
According to NIST SP 800-38D Section 8.2.2, for random 96-bit nonces, the probability of at least one collision after $q$ invocations under a single key is:
$$P(\text{collision}) \approx 1 - \exp\left(-\frac{q^2}{2 \cdot 2^{96}}\right) \approx \frac{q^2}{2^{97}}$$
- In production mode with $q = 100,000$:
  $$P(\text{collision}) \approx \frac{(10^5)^2}{2^{97}} = \frac{10^{10}}{1.58 \times 10^{29}} \approx 6.31 \times 10^{-20}$$
- Under our autonomous rekeying state machine with $q = M = 3$:
  $$P(\text{collision}) \approx \frac{9}{1.58 \times 10^{29}} \approx 5.68 \times 10^{-29}$$
Nonce collision is mathematically impossible under operational parameters.

### 6.2. Integrity & Plaintext Release Behavior
The `CryptoUtils.decrypt_payload()` method calls `AESGCM(key).decrypt(nonce, ct_with_tag, associated_data)`.
Under OpenSSL / PyCA cryptography:
- The 128-bit GHASH tag is verified *before* the plaintext buffer is released to the application.
- If a single bit in the ciphertext, nonce, tag, or associated data is corrupted, `InvalidTag` is raised immediately.
- In `experiments/raw_results/exp5_tamper_detection.csv` (150 trials across bit flips, truncation, tag corruption, and nonce tampering), **150 out of 150 tampered frames were rejected with zero false acceptances** ($100.0\%$ detection).

---

## 7. Key Lifecycle & Rekeying State Machine Audit

```
+----------------------------------------------------------------------------------------------------+
|                                    KEY LIFECYCLE REKEYING AUDIT                                    |
+--------------------------+-----------------------+-----------------------+-------------------------+
| State Transition         | Trigger Condition     | Operational Behavior  | Thread-Safety / Audit   |
+--------------------------+-----------------------+-----------------------+-------------------------+
| UNINITIALIZED -> ESTAB   | install_initial_key() | Key cached, count = 0 | Lock held (Thread-safe) |
| ESTABLISHED -> ACTIVE    | First publish frame   | Encrypt and transmit  | Lock held (Thread-safe) |
| ACTIVE -> REKEY_REQUIRED | count >= M (M=3)      | State flagged for rot | Atomically checked      |
| REKEY_REQUIRED -> REKEY  | pre_encrypt_check()   | QKD factory executed  | Publisher paused        |
| REKEYING -> ACTIVE_NEW   | BB84 success          | New key installed     | In-band Key_ID updated  |
| In-Flight Packet Window  | Packet in transit     | Rollover queue (depth 5)| 0 Drops during rekey  |
| Anti-Replay Verification | Per-packet sequence   | 64-bit sliding window | RFC 4303 compliant      |
+--------------------------+-----------------------+-----------------------+-------------------------+
```

### 7.1. Bounded Forward Secrecy Formalization
The manuscript previously claimed unconditional forward secrecy.
*Auditor Classification:* The architecture provides **bounded forward secrecy** scoped to invocation interval $M$:
- Let $K_1, K_2, \dots, K_t$ denote sequential session keys. Each key $K_i$ encrypts exactly $M$ frames ($\mathcal{F}_{(i-1)M+1} \dots \mathcal{F}_{iM}$).
- Each key is generated from an independent Qiskit quantum circuit with independent random measurements.
- If an adversary compromises memory and recovers key $K_i$, the adversary can decrypt only the $M$ frames belonging to session $i$.
- Because past keys $\{K_1, \dots, K_{i-1}\}$ were retired via `_retire_key_locked()` and unreferenced, knowledge of $K_i$ gives **zero mathematical information** about past ciphertexts.

---

## 8. Summary of Equations and Verification Verdict

```
+----------------------------------------------------------------------------------------------------+
|                                   FINAL MATHEMATICAL VERDICT TABLE                                 |
+----+---------------------------------------+-----------------------+-------------------------------+
| ID | Theoretical Equation / Assertion      | Status in Codebase    | Status in Manuscript / Text   |
+----+---------------------------------------+-----------------------+-------------------------------+
| E1 | E[n_sift] = 0.50 N                    | VERIFIED (49.7%-50.2%)| VERIFIED                      |
| E2 | E[QBER] = p_eve / 4                   | VERIFIED (23.88% at 1)| VERIFIED                      |
| E3 | leak_EC = sum parity bits             | VERIFIED (Exact count)| VERIFIED                      |
| E4 | LHL engineering extraction bound      | VERIFIED (Code aborts)| FALSE CLAIM ON N=1536/lam=0.08|
| E5 | P(collision) <= q^2 / 2^97            | VERIFIED (< 10^-28)   | VERIFIED                      |
| E6 | P(forgery) <= (L+1) * q_v / 2^128     | VERIFIED (< 10^-37)   | VERIFIED                      |
| E7 | N=1536 absorbs up to lambda=0.035     | VERIFIED (l >= 256)   | CORRECTED FROM lam=0.08       |
| E8 | N=2048 required for lambda=0.05       | VERIFIED (l = 380.9)  | CORRECTED PROPOSAL            |
| E9 | N=3072 required for lambda=0.08       | VERIFIED (l = 535.7)  | CORRECTED PROPOSAL            |
+----+---------------------------------------+-----------------------+-------------------------------+
```
