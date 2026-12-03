# Cost-per-Stream Estimator

A beginner-friendly Flask dashboard that estimates video streaming costs from storage, bandwidth, and compute usage. It runs locally and is structured for deployment to Azure App Service.

> **Pricing notice:** All rates are illustrative assumptions in Indian rupees (INR), not Azure prices, a quotation, or billing advice. Actual cloud charges depend on region, service tier, discounts, taxes, and usage details.

## Requirements

- Python 3.9 or later
- `pip`


## Run locally

Open a terminal in this project folder and run:

### Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

If PowerShell prevents virtual-environment activation, run the commands below in Command Prompt instead:

```bat
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000> in your browser. Stop the local server with **Ctrl+C**.

## Cost model and assumptions

The calculation is intentionally kept in the `calculate_cost` function in `app.py`:

- **Storage** = video size (GB) × storage duration (months) × storage rate
- **Bandwidth** = video size (GB) × viewers × bandwidth rate
- **Compute** = viewers × streaming duration (hours) × compute rate
- **Total** = storage + bandwidth + compute
- **Cost per stream/viewer** = total ÷ viewers

The model assumes each viewer watches the complete video once and one stored copy is kept for the requested storage duration. It does not account for encoding, requests, caching, egress tiers, taxes, or other provider-specific charges.

Initial sample rates in `app.py`:

| Cost component | Illustrative rate |
| --- | ---: |
| Storage | ₹2.00 per GB-month |
| Bandwidth | ₹5.00 per GB delivered |
| Compute | ₹3.00 per viewer-hour |

Change the values in `PRICING_RATES` in `app.py` to use your own assumptions. The dashboard displays the configured rates.

## Input validation

All values must be finite and greater than zero. Viewer count must be a whole number. To keep estimates within reasonable bounds, the app accepts up to 10,000 GB per video, 1,000,000 viewers, 10,000 streaming hours, and 1,200 storage months. Validation runs in the browser and is repeated by the Flask API.

## Azure App Service deployment

No Azure resources are created by this project. The Flask application object is `app` in the root-level `app.py`. `requirements.txt` includes Flask (the application framework) and Gunicorn (the production WSGI server); all other imports are from Python's standard library. The template and static assets are loaded through Flask's `render_template` and `url_for('static', ...)`, so keep `templates/` and `static/` alongside `app.py` when deploying.

For a Linux App Service deployment, use Python 3.9+ and set this startup command in **Configuration → General settings → Startup Command**:

```text
gunicorn --bind=0.0.0.0 --timeout 600 app:app
```

Gunicorn listens on all interfaces and uses its default port (8000), as expected by App Service's Python Linux container. App Service can install dependencies from the root `requirements.txt` during deployment build automation. For local development, the Flask server uses port 5000 by default; you can override it with the `PORT` environment variable. Keep the Flask development server and debug mode for local use only—App Service should start the app with Gunicorn. Review the illustrative rates and update them before using estimates for planning.
