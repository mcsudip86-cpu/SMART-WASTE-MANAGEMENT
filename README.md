

Automated Smart Waste Management System
Sudip M C (s24040637) – BCO403/CYS403 System Automation, Ravensbourne University London

 What it does
- 4-way sensor sorting: Metal → Organic → Plastic → Paper
- Ultrasonic fill-level check
- Python pipeline in Google Colab: validates CSV logs, isolates bad data, alerts trucks at 85%+

 How to run
1. Open Smart_Waste_Automation_Colab.ipynb (click the "Open in Colab" badge)
2. Runtime → Run all
3. The notebook creates the data, runs the pipeline, plots the chart and runs 8 pytest tests
| File | Purpose |
| --- | --- |
| bin_settings.json | Thresholds (85% alert, 60% moisture) |
| sensor_telemetry.csv | Synthetic sensor data |
| rejected_telemetry.csv | Faulty readings with reasons |
| automation.log | Timestamped run log |

