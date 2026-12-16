import io, json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen, Request
from PIL import Image
import streamlit as st

@st.cache_resource
def _model():
    try:
        from tensorflow.keras.models import load_model
    except ImportError as e: raise RuntimeError("TensorFlow is not installed. Install requirements to use model inference.") from e
    path=Path(__file__).with_name("plant_disease_model.keras")
    if not path.exists(): raise RuntimeError("Trained model file plant_disease_model.keras is missing. Add your trained model to the project.")
    return load_model(path)

def predict_disease(upload):
    try:
        image=Image.open(upload).convert("RGB").resize((128,128))
    except Exception as e: raise ValueError("Please upload or capture a clear plant leaf image.") from e
    model=_model()
    import numpy as np
    x=np.asarray(image,dtype="float32")[None,...]/255.0
    result=np.asarray(model.predict(x,verbose=0))[0]
    classes_path=Path(__file__).with_name("class_names.json")
    if not classes_path.exists(): raise RuntimeError("class_names.json is required to map model predictions.")
    classes=json.loads(classes_path.read_text(encoding="utf-8"))
    idx=int(result.argmax()); labels=classes if isinstance(classes,list) else classes.get("classes",[])
    if idx>=len(labels): raise RuntimeError("Model output does not match class_names.json.")
    return str(labels[idx]).replace("___"," — ").replace("_"," "),float(result[idx]*100)

def weather_for_city(city, country=""):
    search_text=", ".join(x.strip() for x in (city,country) if x and x.strip())
    q=urlencode({"name":search_text,"count":10,"language":"en","format":"json"})
    places=[]
    try:
        with urlopen("https://geocoding-api.open-meteo.com/v1/search?"+q,timeout=15) as r: geo=json.load(r)
        places=geo.get("results") or []
    except Exception:
        pass
    if places:
        p=places[0]; lat,lon=p["latitude"],p["longitude"]
        place_name=", ".join(x for x in [p.get("name"),p.get("admin1"),p.get("country")] if x)
    else:
        # Open-Meteo's index can miss small villages. Try OpenStreetMap Nominatim as a fallback.
        q=urlencode({"q":search_text,"format":"jsonv2","limit":1})
        req=Request("https://nominatim.openstreetmap.org/search?"+q,headers={"User-Agent":"SmartAgricultureDemo/1.0 (weather geocoding)"})
        try:
            with urlopen(req,timeout=15) as r: found=json.load(r)
        except Exception as e:
            raise RuntimeError("Location search is unavailable. Check internet, or enter village, district, and country.") from e
        if not found: raise ValueError("Village not found. Try 'village, district, state, country' or a nearby town.")
        p=found[0]; lat,lon=float(p["lat"]),float(p["lon"]); place_name=p.get("display_name",search_text)
    q=urlencode({"latitude":lat,"longitude":lon,"current":"temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m","timezone":"auto"})
    with urlopen("https://api.open-meteo.com/v1/forecast?"+q,timeout=12) as r: data=json.load(r)
    c=data["current"]
    return {"place":place_name,"lat":lat,"lon":lon,"temperature":c.get("temperature_2m"),"humidity":c.get("relative_humidity_2m"),"wind":c.get("wind_speed_10m"),"condition":f"Weather code {c.get('weather_code')}; precipitation {c.get('precipitation')} mm"}

def pdf_report(rows):
    try: from reportlab.pdfgen import canvas
    except ImportError as e: raise RuntimeError("Install reportlab to make PDF reports.") from e
    buf=io.BytesIO(); c=canvas.Canvas(buf); c.setTitle("Farm detection report")
    c.setFont("Helvetica-Bold",16); c.drawString(50,790,"Smart Agriculture — Detection Summary")
    y=755; c.setFont("Helvetica",10)
    for row in rows[:45]:
        line=f"#{row[0]} | {row[1]} | {row[2]} | {row[3]} | {float(row[4]):.1f}%"
        c.drawString(45,y,line[:110]); y-=15
        if y<50: c.showPage(); y=790; c.setFont("Helvetica",10)
    c.save(); return buf.getvalue()
