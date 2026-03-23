# O/I Agent Telephony Cost Simulator

A local Streamlit app for simulating and comparing telephony provider costs for the AI-powered Outreach & Intake (O/I) Agent across best, average, and worst-case retrigger scenarios.

## What it simulates

Compares three telephony providers across three attempt scenarios:

| Provider | Number/mo | Branding/call |
|---|---|---|
| **Retell** | $2.00 | $0.10 |
| **Twilio** | $1.15 | $0.12 |
| **First Orion** | $1.15 | $0.06 |

| Scenario | Attempts/patient | Total calls (base) |
|---|---|---|
| Best case | 1 | 1,800 |
| Average case | 6 | 10,800 |
| Worst case | 12 | 21,600 |

> LLM cost of $0.06275/min is fixed across all providers.

### Retrigger logic
- Attempt 1: Always answered, full duration (default 5 min 11 sec)
- Attempts 2+: 25% answered (full duration), 75% unanswered (default 30 sec)

---

## Requirements

- Python 3.9+
- pip

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/oi-cost-simulator.git
cd oi-cost-simulator
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:
- **macOS / Linux:** `source venv/bin/activate`
- **Windows:** `venv\Scripts\activate`

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
streamlit run app.py
```

The app opens automatically at `http://localhost:8501`.

---

## Running in IntelliJ IDEA

1. Open the project folder in IntelliJ
2. Go to **File → Project Structure → SDKs** and point it to your Python interpreter (or the venv above)
3. Open the **Terminal** tab and run:
   ```bash
   streamlit run app.py
   ```

> **Tip:** Create a persistent Run Configuration via **Run → Edit Configurations → + → Shell Script**, set script to `streamlit` and arguments to `run app.py`.

---

## Adjustable parameters

Use the **sidebar** to change:

| Parameter | Default | Description |
|---|---|---|
| Patients per day | 10 | New patients entering the O/I workflow daily |
| Simulation timeframe | 6 months | Total months to simulate |
| Answered call duration | 5.18 min | Duration when a call is answered |
| Unanswered call duration | 0.5 min | Duration when a call goes unanswered |
| % of follow-up calls answered | 25% | Answer rate for attempts 2+ |

---

## Key findings (baseline assumptions)

| Scenario | Retell | Twilio | First Orion |
|---|---|---|---|
| Best (1 attempt) | $777.36 | $808.26 | $700.26 |
| Average (6 attempts) | $2,621.04 | $2,831.94 | $2,183.94 |
| Worst (12 attempts) | $4,833.34 | $5,260.24 | $3,964.24 |

First Orion is the most cost-effective provider across all scenarios, driven by its lower branding cost per call.

---

## Notes

- This simulation covers the O/I Agent only. Separate simulations should be created per agent based on their retrigger frequency.
- LLM cost becomes the dominant expense in average and worst-case scenarios — branding is the primary differentiator between providers.
- Volume discounts and minimum commitments for Retell and Twilio have not been factored in and should be explored before final provider selection.
