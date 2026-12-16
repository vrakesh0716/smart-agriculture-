# Smart Agriculture

Streamlit starter for plant disease inference, crop records, local SQLite storage, weather lookup and PDF summaries.

## Run on Windows

```powershell
cd smart-agriculture-repo
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

Disease inference requires the trained `plant_disease_model.keras` and matching `class_names.json` next to `app.py`. No dummy predictions are generated. The model's expected input size and preprocessing must match the training code; adjust `services.py` if your model uses a different input shape or normalization.

Weather uses public Open-Meteo geocoding and forecast endpoints and therefore needs an internet connection. Location is manually entered; browser GPS is not implemented in this starter. SQLite data is stored locally in `agriculture.db` and is excluded from Git.

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub, including `plant_disease_model.keras` and `class_names.json`.
2. Sign in at [share.streamlit.io](https://share.streamlit.io/) with the GitHub account that owns the repository.
3. Choose **Create app**, select this repository and the `main` branch, and set the app file to `app.py`.
4. In **Advanced settings**, choose Python 3.12, then deploy.

The deployed app uses a local SQLite database with no farmer accounts. Detection and crop records can be seen by other visitors, and hosted local files may be reset by the platform. Use it as a public demonstration with non-sensitive sample data only. Do not upload real farmer or private farm records until user login and a persistent, access-controlled database are implemented.

This project does not yet provide farmer accounts, Supabase, browser GPS, a separate insect-pest model, or complete translations across every page. Weather uses public Open-Meteo services and needs an internet connection.
