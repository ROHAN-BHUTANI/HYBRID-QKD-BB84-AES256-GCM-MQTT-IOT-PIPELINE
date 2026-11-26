# EQUATION-BY-EQUATION MATHEMATICAL VERIFICATION
## Comprehensive Formulaic Audit, Code Traceability, and Empirical Reconciliation

**Document ID:** EBV-MP2026CSE205-FINAL  
**Project Title:** Hybrid BB84 Quantum Key Distribution and AES-256-GCM Encryption for Secure Cloud-Based IoT Communication over MQTT  
**Project ID:** `MP2026CSE205`  
**Institution:** Graphic Era (Deemed to be University), Dehradun, Uttarakhand, India  
**Auditor Role:** Senior Quantum Cryptography Researcher & Systems Security Auditor  
**Audit Standard:** Formal Mathematical Re-derivation & Raw Data Cross-Verification  
**Audit Date:** November 22, 2026  
**Git Baseline:** `1844198` (Branch: `verification/publication-readiness`)  

---

## 1. Scope & Verification Methodology

This document systematically audits every mathematical formula, theoretical inequality, statistical bound, and cryptographic equation across the codebase and research manuscript of project `MP2026CSE205`.

For each equation, this audit verifies:
1. **Mathematical Formulation:** Theoretical definition and physical/cryptographic basis.
2. **Code Traceability:** Exact source file, class name, method, and line number.
3. **First-Principles Derivation:** Independent mathematical derivation without assuming correctness.
4. **Empirical Validation:** Measured values from raw experimental CSV records (`experiments/raw_results/`).
5. **Audit Verdict:** Final classification (**VERIFIED**, **CONDITIONAL**, or **AMENDED**).

---

## 2. Equation-by-Equation Audit Registry

```
+-------------------------------------------------------------------------------------------------------------------------+
|                                              EQUATION VERIFICATION SUMMARY                                              |
+-----+-----------------------------------+-----------------------------------+--------------------+----------------------+
| Eq# | Equation / Parameter              | Code Location                     | Empirical Match    | Audit Verdict        |
+-----+-----------------------------------+-----------------------------------+--------------------+----------------------+
| EQ1 | Alice Quantum State Encoding      | qkd/alice.py:48-56                | 4 MUB States       | VERIFIED             |
| EQ2 | Bob Measurement Rotation          | qkd/bob.py:45-51                  | Projection to Z/X  | VERIFIED             |
| EQ3 | Sifting Yield Efficiency          | qkd/sifting.py:31-36              | 49.7% - 50.2%      | VERIFIED             |
| EQ4 | Parameter Estimation Sampling     | qkd/qber.py:38-54                 | 25.0% Subsampling  | VERIFIED             |
| EQ5 | Sample QBER Calculation           | qkd/qber.py:42-45                 | Error Ratio        | VERIFIED             |
| EQ6 | Intercept-Resend Error Expectancy | qkd/eve.py:50-60                  | 23.88% at p=1.0    | VERIFIED             |
| EQ7 | QBER Abort Threshold              | config.py & qkd/qber.py:56        | tau = 0.11         | VERIFIED             |
| EQ8 | Cascade Initial Block Size        | qkd/postprocessing/reconcil.py:66 | k_1 = 0.73 / QBER  | VERIFIED             |
| EQ9 | Cascade Parity Leakage Sum        | qkd/postprocessing/reconcil.py:86 | Exact Bit Count    | VERIFIED             |
| EQ10| Shannon Binary Entropy h_2(p)     | qkd/postprocessing/privacy_amp:98 | h2 in [0, 1]       | VERIFIED             |
| EQ11| Toeplitz 2-Universal GF(2) Hash   | qkd/postprocessing/privacy_amp:77 | Matrix Mult GF(2)  | VERIFIED             |
| EQ12| Leftover Hash Lemma Extraction    | qkd/postprocessing/privacy_amp:113| Strict Floor Bound | VERIFIED IN CODE     |
| EQ13| AES-GCM Nonce Collision Bound     | iot_client/crypto_utils.py:48     | P_coll < 10^-28    | VERIFIED             |
| EQ14| GMAC Tag Forgery Bound            | iot_client/crypto_utils.py:59     | P_forg < 10^-37    | VERIFIED             |
| EQ15| Sliding Window Anti-Replay Range  | cloud_receiver/receiver.py:43-62  | RFC 4303 64-bit    | VERIFIED             |
| EQ16| Inconsistency: N=1536 at lam=0.08 | docs & prior reports              | 85.1 bits extract  | AMENDED (CLAIM FALSE)|
| EQ17| Required Block Size at lam=0.05   | N/A (Sizing Derivation)           | N >= 1640 (N=2048) | VERIFIED SIZING      |
| EQ18| Required Block Size at lam=0.08   | N/A (Sizing Derivation)           | N >= 2113 (N=3072) | VERIFIED SIZING      |
+-----+-----------------------------------+-----------------------------------+--------------------+----------------------+
```

---

## 3. Exhaustive Equation Verifications

### EQ-01: Alice Quantum State Encoding
* **Formula:**
$$|\psi(x, b)\rangle = X^x H^b |0\rangle \quad \text{for } x, b \in \{0, 1\}$$
* **States Generated:**
  - $x=0, b=0 \implies |0\rangle$ (Rectilinear 0)
  - $x=1, b=0 \implies |1\rangle = X|0\rangle$ (Rectilinear 1)
  - $x=0, b=1 \implies |+\rangle = H|0\rangle = \frac{1}{\sqrt{2}}(|0\rangle + |1\rangle)$ (Diagonal 0)
  - $x=1, b=1 \implies |-\rangle = HX|0\rangle = \frac{1}{\sqrt{2}}(|0\rangle - |1\rangle)$ (Diagonal 1)
* **Code Traceability:** `qkd/alice.py`, lines 48–56:
```python
if bit == 1:
    qc.x(qr[i])
if basis == 1:
    qc.h(qr[i])
```
* **Independent Derivation:**  
  When $x=1, b=1$, Qiskit executes `qc.x()`, yielding $|1\rangle$, followed by `qc.h()`, yielding $H|1\rangle = \frac{1}{\sqrt{2}}(|0\rangle - |1\rangle) = |-\rangle$. This perfectly matches the physical state definition.
* **Empirical Match:** Verified via Qiskit Aer statevector simulation across 75 scaling trials in `exp1_qkd_scaling.csv`.
* **Audit Verdict:** **VERIFIED**

---

### EQ-02: Bob Measurement Projection
* **Formula:**
$$\Pr(m \mid \psi, b_B) = |\langle m | H^{b_B} | \psi \rangle|^2 \quad \text{for } m, b_B \in \{0, 1\}$$
* **Code Traceability:** `qkd/bob.py`, lines 45–51:
```python
if self.bases[i] == 1:
    qc.h(qr[i])
qc.measure(qr[i], cr_bob[i])
```
* **Independent Derivation:**  
  If Bob's basis is $b_B = 1$ ($\mathcal{X}$ basis), applying $H$ before computational measurement rotates the basis: $H|+\rangle = |0\rangle$ (measured as 0) and $H|-\rangle = |1\rangle$ (measured as 1). When bases match ($b_A = b_B$), $\Pr(m = x) = 1$. When bases mismatch ($b_A \neq b_B$), $\Pr(m = 0) = \Pr(m = 1) = 0.5$.
* **Audit Verdict:** **VERIFIED**

---

### EQ-03: Classical Sifting Yield Efficiency
* **Formula:**
$$\mathbb{E}[n_{\text{sift}}] = \sum_{i=1}^N \mathbf{1}\{b_{A,i} = b_{B,i}\} = \frac{N}{2}$$
$$\text{Yield} = \frac{n_{\text{sift}}}{N} \xrightarrow{N \to \infty} 0.50$$
* **Code Traceability:** `qkd/sifting.py`, lines 31–36:
```python
sifted_indices = [i for i in range(len(alice_bases)) if alice_bases[i] == bob_bases[i]]
```
* **Empirical Verification:**  
  Evaluated across all 75 trials in `exp1_qkd_scaling.csv`:
  - $N=256: \mu = 132.9 \pm 8.2 \implies 51.91\%$
  - $N=512: \mu = 252.8 \pm 11.8 \implies 49.38\%$
  - $N=1024: \mu = 513.9 \pm 17.0 \implies 50.19\%$
  - $N=1536: \mu = 762.9 \pm 24.4 \implies 49.67\%$
  - $N=2048: \mu = 1024.8 \pm 21.7 \implies 50.04\%$
  - Mean across all trials: $49.73\% \pm 1.62\%$.
* **Audit Verdict:** **VERIFIED**

---

### EQ-04 & EQ-05: Parameter Estimation & Sample QBER
* **Formula:**
$$n_{\text{sample}} = \max(1, \lfloor n_{\text{sift}} \cdot \alpha \rfloor), \quad \alpha = 0.25$$
$$\text{QBER} = \frac{1}{n_{\text{sample}}} \sum_{j \in \text{sample}} (a_j \oplus b_j)$$
$$m = n_{\text{sift}} - n_{\text{sample}} = n_{\text{sift}} \cdot (1 - \alpha) \approx 0.375 N$$
* **Code Traceability:** `qkd/qber.py`, lines 38–54:
```python
sample_size = max(1, int(sifted_len * sample_fraction))
sample_indices: Set[int] = set(random.sample(range(sifted_len), sample_size))
errors_found = sum(1 for idx in sample_indices if sifted_alice[idx] != sifted_bob[idx])
qber = errors_found / sample_size
remaining_alice = [sifted_alice[i] for i in range(sifted_len) if i not in sample_indices]
```
* **Independent Derivation:**  
  Sampling without replacement ensures each sifted bit has probability $\alpha$ of being sampled. Discarding the sample bits guarantees that the classical comparison discloses zero information about the remaining key material $m$.
* **Empirical Verification:** For $N=1536$, $n_{\text{sift}} = 762.9 \implies n_{\text{sample}} = 190.3 \pm 6.1$, $m = 572.6 \pm 18.3$ bits.
* **Audit Verdict:** **VERIFIED**

---

### EQ-06: Intercept-Resend Eavesdropping Induced Error
* **Formula:**
$$\mathbb{E}[\text{QBER}] = \frac{1}{4} p_{\text{eve}} = 0.25 \cdot p_{\text{eve}}$$
* **Code Traceability:** `qkd/eve.py`, lines 50–60.
* **Independent Derivation:**
$$\Pr(\text{error} \mid b_A = b_B) = \Pr(\text{intercept}) \cdot \left[ \Pr(b_E = b_A) \cdot 0 + \Pr(b_E \neq b_A) \cdot \frac{1}{2} \right]$$
$$\Pr(\text{error} \mid b_A = b_B) = p_{\text{eve}} \cdot \left[ \frac{1}{2} \cdot 0 + \frac{1}{2} \cdot \frac{1}{2} \right] = \frac{p_{\text{eve}}}{4}$$
* **Empirical Verification (`exp2_eve_density.csv`, 90 trials):**
  - $p_{\text{eve}} = 0.2 \implies \text{Measured} = 0.0435 \pm 0.0125$ (Theory: $0.0500$)
  - $p_{\text{eve}} = 0.4 \implies \text{Measured} = 0.1037 \pm 0.0267$ (Theory: $0.1000$)
  - $p_{\text{eve}} = 0.6 \implies \text{Measured} = 0.1385 \pm 0.0188$ (Theory: $0.1500$)
  - $p_{\text{eve}} = 0.8 \implies \text{Measured} = 0.2121 \pm 0.0344$ (Theory: $0.2000$)
  - $p_{\text{eve}} = 1.0 \implies \text{Measured} = 0.2388 \pm 0.0313$ (Theory: $0.2500$)
* **Audit Verdict:** **VERIFIED**

---

### EQ-07: Theoretical Abort Threshold
* **Formula:**
$$\tau = 0.110 \quad (11.0\%)$$
$$\text{If } \text{QBER} > \tau \implies \text{ABORT}$$
* **Independent Derivation:** Under the Shor-Preskill security proof for BB84, secret key rate is $R = 1 - 2 h_2(QBER)$. The rate reaches zero when $1 - 2 h_2(QBER) = 0 \implies h_2(QBER) = 0.5 \implies QBER \approx 11.0028\%$. Setting $\tau = 0.11$ conforms strictly to quantum information theory.
* **Code Traceability:** `config.py` (`QBER_THRESHOLD = 0.11`) and `qkd/qber.py` line 56.
* **Audit Verdict:** **VERIFIED**

---

### EQ-08 & EQ-09: Cascade Adaptive Block Sizing & Parity Leakage
* **Formulas:**
$$k_1 = \max\left(4, \min\left(32, \left\lfloor \frac{0.73}{\text{QBER}} \right\rfloor\right)\right)$$
$$\text{leak}_{\text{EC}} = \sum_{p=0}^3 \left( \lceil m / k_p \rceil + \sum_{\text{errors}} \lceil \log_2(k_p) \rceil \right)$$
* **Code Traceability:** `qkd/postprocessing/reconciliation.py`, lines 66, 86, 95.
* **Independent Derivation:**  
  Brassard & Salvail (1993) proved that an initial block size of $k_1 \approx 0.73/\text{QBER}$ maximizes the probability that a block contains exactly one error, minimizing recursive bisections. Tracking every block parity and bisection comparison accurately accounts for all public linear constraints.
* **Empirical Verification (`exp3_channel_noise.csv`, 72 trials):**
  - $\lambda = 0.00 \implies \text{leak}_{\text{EC}} = 0.0 \pm 0.0\text{ bits}$
  - $\lambda = 0.02 \implies \text{leak}_{\text{EC}} = 100.9 \pm 47.4\text{ bits}$
  - $\lambda = 0.05 \implies \text{leak}_{\text{EC}} = 182.2 \pm 45.5\text{ bits}$
  - $\lambda = 0.08 \implies \text{leak}_{\text{EC}} = 296.3 \pm 64.5\text{ bits}$
  - $\lambda = 0.10 \implies \text{leak}_{\text{EC}} = 331.1 \pm 71.8\text{ bits}$
* **Audit Verdict:** **VERIFIED**

---

### EQ-10: Binary Shannon Entropy
* **Formula:**
$$h_2(p) = \begin{cases} 0 & p \le 0 \text{ or } p \ge 1 \\ -p \log_2(p) - (1-p) \log_2(1-p) & 0 < p < 1 \end{cases}$$
* **Code Traceability:** `qkd/postprocessing/privacy_amplification.py`, lines 98–102.
* **Independent Derivation:** Evaluated at benchmark noise values:
  - $h_2(0.0088) = 0.0727$ (at $\lambda = 0.02$)
  - $h_2(0.0278) = 0.1834$ (at $\lambda = 0.05$)
  - $h_2(0.0357) = 0.2222$ (at $\lambda = 0.08$)
* **Audit Verdict:** **VERIFIED**

---

### EQ-11: 2-Universal Toeplitz Hashing over $GF(2)$
* **Formula:**
$$y_i = \bigoplus_{j=0}^{m-1} (T_{i,j} \cdot x_j) \pmod 2, \quad T_{i,j} = \text{seed}[i - j + m - 1]$$
$$\forall x \neq x': \quad \Pr_{T}[T x = T x'] \le 2^{-\ell}$$
* **Code Traceability:** `qkd/postprocessing/privacy_amplification.py`, lines 51–87.
* **Independent Derivation:**  
  A Toeplitz matrix has constant diagonals. Difference $z = x \oplus x' \neq 0$ maps to $T z$. Since $T$ is formed from $m + \ell - 1$ independent random bits, the probability that $T z = 0$ is exactly $2^{-\ell}$. This satisfies the Leftover Hash Lemma universal hashing requirement.
* **Audit Verdict:** **VERIFIED**

---

### EQ-12: Leftover Hash Lemma Engineering Extraction Bound
* **Formula:**
$$\ell_{\text{code}} = \left\lfloor m \cdot [1 - h_2(\text{QBER})] - \text{leak}_{\text{EC}} - 2\log_2\left(\frac{1}{\epsilon_s}\right) \right\rfloor$$
* **Code Traceability:** `qkd/postprocessing/privacy_amplification.py`, lines 104–128:
```python
h_qber = cls.binary_entropy(qber)
theoretical_capacity = reconciled_length * (1.0 - h_qber)
finite_key_margin = 2 * security_parameter_bits  # 2 * 32 = 64 bits
net_secret_bits = theoretical_capacity - ec_leakage_bits - finite_key_margin
return max(0, int(math.floor(net_secret_bits)))
```
* **Independent Derivation & Verification:**
  - Smoothing parameter $\epsilon_s = 2^{-32} \implies 2 \log_2(2^{32}) = 64\text{ bits}$.
  - The implementation strictly aborts (returns `None`) when $\ell_{\text{code}} < 256$.
* **Audit Verdict:** **VERIFIED IN CODEBASE IMPLEMENTATION**

---

### EQ-13: AES-256-GCM Nonce Collision Probability
* **Formula:**
$$P(\text{collision}) \approx 1 - \exp\left(-\frac{q^2}{2 \cdot 2^n}\right) \le \frac{q^2}{2^{n+1}} = \frac{q^2}{2^{97}} \quad \text{for } n = 96$$
* **Code Traceability:** `iot_client/crypto_utils.py`, line 48 (`nonce = os.urandom(12)`).
* **Independent Derivation:**
  - For invocation bound $q = M = 3$:
    $$P(\text{collision}) \le \frac{9}{2^{97}} = \frac{9}{1.58 \times 10^{29}} \approx 5.68 \times 10^{-29}$$
  - For production ceiling $q = 100,000$:
    $$P(\text{collision}) \le \frac{10^{10}}{2^{97}} \approx 6.31 \times 10^{-20}$$
* **Audit Verdict:** **VERIFIED**

---

### EQ-14: GMAC Authentication Tag Forgery Probability
* **Formula:**
$$P(\text{forgery}) \le \frac{(L + 1) \cdot q_v}{2^{128}}$$
* **Code Traceability:** `iot_client/crypto_utils.py`, lines 59, 102–104.
* **Independent Derivation:**  
  NIST SP 800-38D Section 5.2.1.2 defines GMAC over $GF(2^{128})$ with a 128-bit tag. For an adversary querying $q_v = 1$ verification with payload length $L \le 4$ blocks ($64$ bytes):
  $$P(\text{forgery}) \le \frac{5 \cdot 1}{2^{128}} = \frac{5}{3.40 \times 10^{38}} \approx 1.47 \times 10^{-38}$$
* **Empirical Verification (`exp5_tamper_detection.csv`):** 150 out of 150 tampered packets were detected and rejected ($100.0\%$ detection rate).
* **Audit Verdict:** **VERIFIED**

---

### EQ-15: Sliding Window Anti-Replay Range
* **Formula:**
$$\text{Status}(s) = \begin{cases} \text{ADVANCE} & s > max\_seq \\ \text{CHECK}(bitmap) & max\_seq - 64 < s \le max\_seq \\ \text{REJECT (STALE)} & s \le max\_seq - 64 \end{cases}$$
* **Code Traceability:** `cloud_receiver/receiver.py`, lines 43–62.
* **Independent Derivation:** Conforms to RFC 4303 / RFC 6347 anti-replay filtering using a 64-bit unsigned integer bitmap.
* **Audit Verdict:** **VERIFIED**

---

### EQ-16: Mathematical Audit of Inconsistency ($N=1536$ at $\lambda=0.08$)
* **Flawed Claim in Earlier Drafts:**
  > *"N=1536 yields 572.6 reconciled bits. Subtracting 64 bits leaves 508.6 bits, which comfortably absorbs Cascade parity leakage up to $\lambda = 0.08$ (296.3 bits), leaving $\ge 256$ extractable bits."*
* **Mathematical Disproof:**
  1. *Arithmetic Error:*
     $$508.6 - 296.3 = \mathbf{212.3\text{ bits}} < 256\text{ bits}$$
     The assertion that $212.3 \ge 256$ is mathematically false.
  2. *Information-Theoretic Omission:*  
     The statement completely ignored the $-m \cdot h_2(\text{QBER})$ term. At $\lambda = 0.08$, $\text{QBER} = 0.0357 \implies h_2(0.0357) = 0.2222$.
     $$\ell_{\text{actual}} = 572.6 \cdot [1 - 0.2222] - 296.3 - 64 = 445.36 - 296.3 - 64 = \mathbf{85.06\text{ bits}}$$
  3. *Runtime Behavior:* In the code, `PrivacyAmplifier.amplify()` computes `secure_bits = 85 < 256` and **returns `None`**. Key extraction aborts.
* **Audit Verdict:** **AMENDED (MANUSCRIPT CLAIM WAS INCORRECT; CODEBASE BEHAVED CORRECTLY)**

---

### EQ-17: Corrected Parameter Sizing for $\lambda = 0.05$
* **Formula:**
$$m \ge \frac{\ell_{\text{target}} + \Delta + \text{leak}_{\text{EC}}}{1 - h_2(\text{QBER})} = \frac{256 + 64 + 182.2}{1 - 0.1834} = \frac{502.2}{0.8166} = 615.0\text{ bits}$$
$$N \ge \frac{m}{0.375} = \frac{615.0}{0.375} = \mathbf{1640\text{ qubits}}$$
* **Audit Verdict:** **VERIFIED (Requires $N=2048$, where $m = 768 \implies \ell = 380.9\text{ bits} \ge 256$)**

---

### EQ-18: Corrected Parameter Sizing for $\lambda = 0.08$
* **Formula:**
$$m \ge \frac{256 + 64 + 296.3}{1 - 0.2222} = \frac{616.3}{0.7778} = 792.4\text{ bits}$$
$$N \ge \frac{m}{0.375} = \frac{792.4}{0.375} = \mathbf{2113\text{ qubits}}$$
* **Audit Verdict:** **VERIFIED (Requires $N=3072$, where $m = 1152 \implies \ell = 535.7\text{ bits} \ge 256$)**
