# Table 5: EXP-5 Cryptographic Tamper Detection Rate

| Attack Vector Evaluated | Total Trials | Rejections by OpenSSL GMAC | Detection Rate (%) | Theoretical Security Margin |
|---|---|---|---|---|
| **1-Bit Ciphertext Inversion** | 50 | 50 | **100.0%** | 128-bit Galois Message Auth Tag |
| **1-Byte Nonce Mutation** | 50 | 50 | **100.0%** | AEAD Associated Nonce Binding |
| **1-Byte Tag Modification** | 50 | 50 | **100.0%** | Tag Collision Intractability ($2^{-128}$) |
| **Total Adversarial Tests** | **150** | **150** | **100.0%** | Provably Negligible Forgery Margin |
