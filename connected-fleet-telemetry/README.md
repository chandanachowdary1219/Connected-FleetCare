# FleetCare – Connected Fleet Telemetry & Condition-Based Maintenance

A student prototype built with Python and Streamlit. Users can create accounts, register vehicles, enter or simulate telemetry, calculate transparent rule-based health scores, maintain service history, review alerts and export reports.

## Run locally (Windows PowerShell)

1. Extract the ZIP and open the folder containing `app.py` and `requirements.txt` in VS Code.
2. Create an environment:
   ```powershell
   py -m venv .venv
   ```
3. Install dependencies (activation is not required):
   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
4. Start:
   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```
5. Open `http://localhost:8501`.

## Features
- Account registration and login (PBKDF2 password hashing; prototype authentication).
- Per-user vehicle registration and deletion.
- Manual telemetry entry and simulated scenarios.
- Rule-based engine, thermal and duty-cycle health scoring.
- Maintenance history and alert acknowledgement.
- Telemetry charts and CSV exports.
- Optional SQS message publishing and SNS alert publishing.

## Health score
Overall health = 45% engine + 35% thermal + 20% duty-cycle. The thresholds and formulas in `health_calculator.py` are illustrative prototype rules, not certified diagnostics. Calibrate them against manufacturer specifications and labelled data before real-world use.

## AWS integration
AWS is optional for local use. Set `AWS_REGION`, `SQS_QUEUE_URL`, `DYNAMODB_TABLE`, and `SNS_TOPIC_ARN` as environment variables (or use a `.env` loader if you add one). On EC2, prefer an attached IAM instance role instead of access keys.

- SQS: the telemetry page sends a message when a queue URL is configured.
- SNS: publishes a message for HIGH risk when a topic ARN is configured.
- DynamoDB: `aws/aws_integration.py` includes a sample write function; wire it into the telemetry save path and create the table with partition key `vehicle_id` (String) and sort key `timestamp` (String) before using it.
- The local SQLite database remains the application source of truth in this starter. For a cloud deployment, migrate the repository layer to DynamoDB or add a deliberate sync/worker process. Do not assume the local SQLite file is shared across EC2 instances.

## Important limitations
This is an educational prototype, not a production fleet product. It does not connect to actual vehicle hardware or OBD-II devices. Sensor values are manually entered or simulated. The risk engine is rule-based, not a trained ML model. Do not use its output as a substitute for professional vehicle inspection. For public deployment, add HTTPS, stronger session/auth controls, secrets management, backups, logging, and least-privilege IAM.
