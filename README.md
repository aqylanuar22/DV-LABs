# Data Visualization Lab Portfolio (TFB3133/TEB3133, Sept 2026)

One multi-page Streamlit app with all 10 labs.
Student: MUHAMMAD AQIL BIN ANUAR (24000198), Bachelor of Information Technology.

## Run it on your computer

```bash
cd dv-labs
python -m pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501. Pick a lab from the sidebar.

## Project structure

```
app.py               entry point: sidebar navigation (Home + Lab 1–10)
utils.py             student details, colour palette, shared layout helpers
labs/home.py         home page
labs/lab01.py ...    one file per lab
data/                tips.csv, penguins.csv (Seaborn), Natural Earth map files
.streamlit/config.toml   theme
requirements.txt     Python packages for Streamlit Community Cloud
```

## Deploy to Streamlit Community Cloud (free)

1. **Create a GitHub repository.** On github.com, click **New repository**, name it e.g. `dv-labs`, and set it to **Public**.
   Do not add a README (this folder already has one).
2. **Upload the files.** In the new repo, click **uploading an existing file**, then drag in **everything inside** this
   folder (`app.py`, `utils.py`, `requirements.txt`, `README.md`, `.gitignore`, and the `labs/`, `data/` and `.streamlit/` folders),
   and click **Commit changes**.
   - On a Mac, `.streamlit` and `.gitignore` are hidden in Finder. Press **Cmd + Shift + .** to show them.
     The app still works without `.streamlit/config.toml` (it only sets the theme).
   - Or use the terminal: `git init && git add . && git commit -m "DV labs" && git branch -M main &&
     git remote add origin https://github.com/<your-username>/dv-labs.git && git push -u origin main`
3. **Deploy.** Go to https://share.streamlit.io, sign in with GitHub, and click **Create app** → **Deploy a public app from GitHub**.
   - Repository: `<your-username>/dv-labs`, Branch: `main`, Main file path: `app.py`
   - Optional: choose a custom URL under **App URL**, e.g. `aqil-dv-labs`.
   - **Advanced settings** → Python version **3.12** or newer.
   - Click **Deploy**. The first build takes 3–5 minutes (GeoPandas is large).
4. **Check every page** once it is live, especially the Lab 6 map (Folium needs internet in the browser, which works
   on Streamlit Cloud).
5. **Share the link** (e.g. `https://aqil-dv-labs.streamlit.app`) with your lecturer.

To update the app later, edit the files on GitHub (or push again). Streamlit Cloud redeploys automatically.
Free apps go to sleep after a few days without visitors. Opening the link wakes the app in about 30 seconds.

## Data sources

- Labs 1–4, 8–10: sample data from the lab briefs, or fictional data generated in code with fixed random seeds.
- Lab 5: Seaborn `tips` and `penguins` datasets.
- Lab 6: Natural Earth Admin-1 states/provinces 1:10m (Malaysia, simplified). Optional comparison data:
  Census 2020 state populations, Department of Statistics Malaysia (rounded).
- Lab 7: Natural Earth Admin-0 countries 1:110m, including `POP_EST`.
