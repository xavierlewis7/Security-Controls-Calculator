# Security Controls Cost Calculator
A Python web application that helps security and GRC analysts track control costs, quantify risk exposure, and model return on investment using industry-standard frameworks.

## What is GRC?
GRC stands for Governance, Risk & Compliance. It is the structured approach organisations use to align IT security with business objectives, manage risk, and meet regulatory requirements. This tool supports that process by turning security spending decisions into data-driven business cases — making it easier to justify investment to senior stakeholders.

## Features
- ✅ Track security controls by category, cost, priority, and implementation status
- ✅ Calculate Annual Loss Expectancy (ALE) using breach probability and cost
- ✅ Risk scoring using industry-standard likelihood × impact methodology
- ✅ Visual risk heatmap to identify high-priority controls at a glance
- ✅ 3-year cost-benefit modelling with ROI and payback period
- ✅ Auto-generated executive summary for board or CISO reporting
- ✅ Export controls data to CSV

## How It Works

**Risk quantification (ALE):**
```
Breach probability:  23%
Estimated breach cost:  £2,100,000
Annual Loss Expectancy:  0.23 × £2,100,000  =  £483,000
```

**Risk scoring:**
```
Likelihood (1–5) × Impact (1–5)  =  Risk score
       4          ×      4        =      16  →  High risk
```

**Return on investment:**
```
Annual benefit:   £483,000 × 65% risk reduction  =  £313,950
Annual cost:      £45,600
3-year ROI:       ((£313,950 × 3) − total cost) ÷ total cost  =  427%
```

## Usage
```python
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```
Then open `http://localhost:8501` in your browser.

## Tech Stack
- `streamlit` — turns Python scripts into interactive web apps
- `pandas` — handles all data and calculations, like Excel inside Python
- `plotly` — creates interactive charts and visualisations

## Project Structure
```
security-controls-calculator/
├── .streamlit/
│   └── config.toml       # Theme configuration
├── app.py                # Main application
├── requirements.txt      # Dependencies
└── README.md
```

## GRC Concepts Applied
| Concept | Description |
|---|---|
| Annual Loss Expectancy (ALE) | Quantifies expected yearly financial loss from a breach |
| Likelihood × Impact scoring | Standard risk matrix used in ISO 27001 and NIST CSF |
| Residual risk | Risk remaining after security controls are applied |
| Cost-benefit analysis | Models 3-year investment return to justify security spend |

## Live Demo
[View live app](https://security-controls-calculator-wzht78a9bl5czybqp8egwn.streamlit.app/)

## Author
**Xavier Lewis**
[LinkedIn](https://linkedin.com/xavier-lewis-59121a302) 
