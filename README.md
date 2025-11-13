
# PV Array Dimensioning — Streamlit Starter App

A beginner-friendly Streamlit app that estimates how many PV modules can fit on a rectangular roof,
the system's DC capacity (kWp), expected energy, and simple economics. Use it as a template and
customize the inputs/outputs to match your project.

## Quickstart

1. Create and activate a virtual environment (Windows example):

   ```bash
   py -m venv .venv
   .venv\Scripts\activate
   ```

   macOS/Linux:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the app:

   ```bash
   streamlit run app.py
   ```

   The terminal will show a local URL (usually http://localhost:8501). Open it in your browser.

## Deploy to Streamlit Community Cloud

1. Push this folder to a new GitHub repository.
2. Go to https://share.streamlit.io/ (Streamlit Community Cloud) and create a new app.
3. Select your repo, branch, and set `app.py` as the entry file.
4. Add any secrets if needed (not required for this starter).
5. Click **Deploy**. The app will build and then provide you a shareable URL.

## Notes

- This is a simplified scoping tool. For detailed engineering, include more precise shade/tariff/tilt/azimuth/string calculations, structural checks, and code compliance.
- Modify `app.py` to add or change inputs and outputs to your use case.
