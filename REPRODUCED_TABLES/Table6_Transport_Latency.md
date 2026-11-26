# Table 6: EXP-6 End-to-End Latency Across Transport Modes

| Transport Architecture | Trials ($N$) | Mean Latency (ms) | Median Latency (ms) | Std Dev (ms) | 95% CI (ms) | Min Latency (ms) | Max Latency (ms) | Socket & Security Profile |
|---|---|---|---|---|---|---|---|---|
| **In-Memory Queue (SimulatedBroker)** | 25 | 106.696 | 95.731 | 83.621 | [73.916, 139.475] | 0.000 | 231.970 | Zero-dependency offline thread queue |
| **Native Mosquitto TCP (Port 1883)** | 25 | 0.997 | 0.591 | 1.913 | [0.247, 1.747] | 0.000 | 10.126 | Native OS TCP socket (127.0.0.1:1883) |
| **Mosquitto MQTTS / TLS v1.3 (Port 8883)** | 25 | 1.417 | 0.925 | 2.772 | [0.330, 2.503] | 0.000 | 14.555 | CA verified X.509 cert + TLS v1.3 (Port 8883) |
