# Table 8: EXP-8 Autonomous Rekey Overhead & Frame Streaming Dynamics

| Frame # | Active Key ID | Invocations Under Key | Rekey Trigger | Encryption Time (ms) | Decryption / Auth Status | Telemetry Drop? |
|---|---|---|---|---|---|---|
| Frame 1 | `KID-93640B4E3D0B` | 1/3 | No | 0.040 ms | AUTHENTICATED | **0 (Delivered)** |
| Frame 2 | `KID-93640B4E3D0B` | 2/3 | No | 0.042 ms | AUTHENTICATED | **0 (Delivered)** |
| Frame 3 | `KID-93640B4E3D0B` | 3/3 | No | 0.042 ms | AUTHENTICATED | **0 (Delivered)** |
| Frame 4 | `KID-8D653F013092` | 1/3 | **YES (Background BB84)** | 0.041 ms | AUTHENTICATED | **0 (Delivered)** |
| Frame 5 | `KID-8D653F013092` | 2/3 | No | 0.043 ms | AUTHENTICATED | **0 (Delivered)** |
| Frame 6 | `KID-8D653F013092` | 3/3 | No | 0.041 ms | AUTHENTICATED | **0 (Delivered)** |
| Frame 7 | `KID-B2F58F1BBDDE` | 1/3 | **YES (Background BB84)** | 0.063 ms | AUTHENTICATED | **0 (Delivered)** |
| Frame 8 | `KID-B2F58F1BBDDE` | 2/3 | No | 0.060 ms | AUTHENTICATED | **0 (Delivered)** |
