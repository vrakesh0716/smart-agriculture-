import streamlit as st
import pandas as pd
from database import init_db, add_crop, list_crops, detections, save_detection, delete_detection, delete_crop
from services import predict_disease, weather_for_city, pdf_report

st.set_page_config(page_title="Smart Agriculture", page_icon="\U0001F331", layout="wide")
init_db()
st.markdown("""
<style>
.stApp{background:#f4f7ef;color:#1e3428}.block-container{padding-top:1.5rem;max-width:1200px}
[data-testid="stSidebar"]{background:#173e2e}[data-testid="stSidebar"] *{color:#f3f8ef}
h1,h2,h3{font-family:Arial,sans-serif;color:#1e3428}
.hero{background:linear-gradient(115deg,#143f2e,#286943 60%,#73a65b);border-radius:24px;padding:42px;color:white;margin:4px 0 26px;min-height:220px;box-shadow:0 16px 38px #1b50301c}
.hero h1{color:white!important;font-size:clamp(32px,4vw,48px);line-height:1.1;margin:14px 0 12px}
.hero p{color:#e6f0df;font-size:16px;max-width:540px;line-height:1.6}
.kicker{font-size:12px;letter-spacing:2px;text-transform:uppercase;color:#d5e7c9;font-weight:700}
div[data-testid="stMetric"]{background:white;border:1px solid #e8ede4;border-radius:16px;padding:16px 18px;box-shadow:0 5px 18px #183f2910}
.stButton>button{border-radius:11px;border:1px solid #dbe5d8;font-weight:600;min-height:42px}
</style>
""", unsafe_allow_html=True)
st.markdown("<style>.stApp{background:#f5f8f2}.block-container{padding-top:2rem}.metric-card{background:white;padding:1rem;border-radius:12px;border:1px solid #e2eadf}</style>", unsafe_allow_html=True)
st.sidebar.title("Smart Agriculture")
LANGUAGE_TEXT={
    "English":{"nav":"Navigation","Home Dashboard":"Home Dashboard","Disease Detection":"Disease Detection","AI Recommendations":"AI Recommendations","Live Weather":"Live Weather","Detection History":"Detection History","Crop Monitoring":"Crop Monitoring","Reports":"Reports","About":"About","analyze":"Analyze leaf","upload":"Upload a clear plant leaf image","farm":"Grow healthier crops with smarter insights.","hero_sub":"Check crop health, local weather, and keep your farm records organized in one simple place.","total":"Total checks","healthy":"Healthy results","review":"Needs a closer look","get_started":"Get started","choose":"Choose what you would like to do today.","leaf":"Check a leaf","weather":"Check local weather","add_crop":"Add a crop","recent":"Recent detections","none":"Your completed model detections will appear here.","crops":"Your crops","no_crops":"Add crops in Crop Monitoring.","cols":["ID","Date","Crop","Prediction","Confidence"]},
    "Hindi":{"nav":"\u0928\u0947\u0935\u093f\u0917\u0947\u0936\u0928","Home Dashboard":"\u092e\u0941\u0916\u094d\u092f \u0921\u0948\u0936\u092c\u094b\u0930\u094d\u0921","Disease Detection":"\u0930\u094b\u0917 \u092a\u0939\u091a\u093e\u0928","AI Recommendations":"AI \u0938\u0941\u091d\u093e\u0935","Live Weather":"\u092e\u094c\u0938\u092e","Detection History":"\u091c\u093e\u0901\u091a \u0907\u0924\u093f\u0939\u093e\u0938","Crop Monitoring":"\u092b\u0938\u0932 \u0928\u093f\u0917\u0930\u093e\u0928\u0940","Reports":"\u0930\u093f\u092a\u094b\u0930\u094d\u091f","About":"\u092a\u0930\u093f\u092f\u094b\u091c\u0928\u093e \u0915\u0947 \u092c\u093e\u0930\u0947 \u092e\u0947\u0902","analyze":"\u092a\u0924\u094d\u0924\u0940 \u0915\u0940 \u091c\u093e\u0901\u091a","upload":"\u0938\u093e\u092b \u092a\u0924\u094d\u0924\u0940 \u0915\u0940 \u0924\u0938\u094d\u0935\u0940\u0930 \u0905\u092a\u0932\u094b\u0921 \u0915\u0930\u0947\u0902","farm":"\u0938\u094d\u092e\u093e\u0930\u094d\u091f \u0938\u0941\u091d\u093e\u0935\u094b\u0902 \u0938\u0947 \u0938\u094d\u0935\u0938\u094d\u0925 \u092b\u0938\u0932\u0947\u0902 \u0909\u0917\u093e\u090f\u0901।","hero_sub":"\u092b\u0938\u0932 \u0915\u093e \u0938\u094d\u0935\u093e\u0938\u094d\u0925\u094d\u092f \u091c\u093e\u0901\u091a\u0947\u0902, \u092e\u094c\u0938\u092e \u0926\u0947\u0916\u0947\u0902 \u0914\u0930 \u0916\u0947\u0924 \u0915\u0947 \u0930\u093f\u0915\u0949\u0930\u094d\u0921 \u0938\u0939\u0947\u091c\u0947\u0902।","total":"\u0915\u0941\u0932 \u091c\u093e\u0901\u091a","healthy":"\u0938\u094d\u0935\u0938\u094d\u0925 \u0928\u0924\u0940\u091c\u0947","review":"\u091c\u093e\u0901\u091a \u0915\u0930\u0947\u0902","get_started":"\u0936\u0941\u0930\u0942 \u0915\u0930\u0947\u0902","choose":"\u0906\u091c \u0915\u094d\u092f\u093e \u0915\u0930\u0928\u093e \u091a\u093e\u0939\u0947\u0902\u0917\u0947?","leaf":"\u092a\u0924\u094d\u0924\u0940 \u0915\u0940 \u091c\u093e\u0901\u091a","weather":"\u0938\u094d\u0925\u093e\u0928\u0940\u092f \u092e\u094c\u0938\u092e","add_crop":"\u092b\u0938\u0932 \u091c\u094b\u0921\u093c\u0947\u0902","recent":"\u0939\u093e\u0932 \u0915\u0940 \u091c\u093e\u0901\u091a","none":"\u0906\u092a\u0915\u0940 \u091c\u093e\u0901\u091a \u092f\u0939\u093e\u0901 \u0926\u093f\u0916\u0947\u0917\u0940।","crops":"\u0906\u092a\u0915\u0940 \u092b\u0938\u0932\u0947\u0902","no_crops":"Crop Monitoring \u092e\u0947\u0902 \u092b\u0938\u0932 \u091c\u094b\u0921\u093c\u0947\u0902।","cols":["ID","\u0924\u093e\u0930\u0940\u0916","\u092b\u0938\u0932","\u0928\u0924\u0940\u091c\u093e","\u0935\u093f\u0936\u094d\u0935\u093e\u0938"]},
    "Kannada":{"nav":"\u0ca8\u0ccd\u0caf\u0cbe\u0cb5\u0cbf\u0c97\u0cc7\u0cb6\u0ca8\u0ccd","Home Dashboard":"\u0cae\u0cc1\u0c96\u0ccd\u0caf \u0ca1\u0ccd\u0caf\u0cbe\u0cb6\u0ccd\u200c\u0cac\u0ccb\u0cb0\u0ccd\u0ca1\u0ccd","Disease Detection":"\u0cb0\u0ccb\u0c97 \u0c97\u0ccd\u0cb0\u0cb9\u0cbf\u0c95\u0cc6","AI Recommendations":"AI \u0cb8\u0cb2\u0cb9\u0cc6\u0c97\u0cb3\u0cc1","Live Weather":"\u0cb9\u0cb5\u0cbe\u0cae\u0cbe\u0ca8","Detection History":"\u0caa\u0cb0\u0cbf\u0cb6\u0cc0\u0cb2\u0ca8\u0cc6 \u0c87\u0ca4\u0cbf\u0cb9\u0cbe\u0cb8","Crop Monitoring":"\u0cac\u0cc6\u0cb3\u0cc6 \u0cae\u0cc7\u0cb2\u0ccd\u0cb5\u0cbf\u0c9a\u0cbe\u0cb0\u0ca3\u0cc6","Reports":"\u0cb5\u0cb0\u0ca6\u0cbf\u0c97\u0cb3\u0cc1","About":"\u0caf\u0ccb\u0c9c\u0ca8\u0cc6\u0caf \u0c95\u0cc1\u0cb0\u0cbf\u0ca4\u0cc1","analyze":"\u0c8e\u0cb2\u0cc6 \u0caa\u0cb0\u0cbf\u0cb6\u0cc0\u0cb2\u0cbf\u0cb8\u0cbf","upload":"\u0cb8\u0ccd\u0caa\u0cb7\u0ccd\u0c9f \u0c8e\u0cb2\u0cc6\u0caf \u0c9a\u0cbf\u0ca4\u0ccd\u0cb0 \u0c85\u0caa\u0ccd\u200c\u0cb2\u0ccb\u0ca1\u0ccd \u0cae\u0cbe\u0ca1\u0cbf","farm":"\u0c89\u0ca4\u0ccd\u0ca4\u0cae \u0cb8\u0cc2\u0c9a\u0ca8\u0cc6\u0c97\u0cb3\u0cbf\u0c82\u0ca6 \u0c86\u0cb0\u0ccb\u0c97\u0ccd\u0caf\u0c95\u0cb0 \u0cac\u0cc6\u0cb3\u0cc6 \u0cac\u0cc6\u0cb3\u0cc6\u0caf\u0cbf\u0cb0\u0cbf.","hero_sub":"\u0cac\u0cc6\u0cb3\u0cc6 \u0c86\u0cb0\u0ccb\u0c97\u0ccd\u0caf \u0caa\u0cb0\u0cbf\u0cb6\u0cc0\u0cb2\u0cbf\u0cb8\u0cbf, \u0cb8\u0ccd\u0ca5\u0cb3\u0cc0\u0caf \u0cb9\u0cb5\u0cbe\u0cae\u0cbe\u0ca8 \u0ca4\u0cbf\u0cb3\u0cbf\u0caf\u0cbf\u0cb0\u0cbf \u0cae\u0ca4\u0ccd\u0ca4\u0cc1 \u0c96\u0cc7\u0ca4\u0ccd\u0cb0\u0ca6 \u0cae\u0cbe\u0cb9\u0cbf\u0ca4\u0cbf \u0cb8\u0c82\u0c97\u0ccd\u0cb0\u0cb9\u0cbf\u0cb8\u0cbf.","total":"\u0cae\u0cca\u0ca4\u0ccd\u0ca4 \u0caa\u0cb0\u0cbf\u0cb6\u0cc0\u0cb2\u0ca8\u0cc6\u0c97\u0cb3\u0cc1","healthy":"\u0c86\u0cb0\u0ccb\u0c97\u0ccd\u0caf\u0c95\u0cb0 \u0cac\u0cc6\u0cb3\u0cc6","review":"\u0cae\u0ca4\u0ccd\u0ca4\u0cc6 \u0caa\u0cb0\u0cbf\u0cb6\u0cc0\u0cb2\u0cbf\u0cb8\u0cbf","get_started":"\u0caa\u0ccd\u0cb0\u0cbe\u0cb0\u0c82\u0cad\u0cbf\u0cb8\u0cbf","choose":"\u0c87\u0c82\u0ca6\u0cc1 \u0ca8\u0cc0\u0cb5\u0cc1 \u0c8f\u0ca8\u0cc1 \u0cae\u0cbe\u0ca1\u0cac\u0cc7\u0c95\u0cc6\u0c82\u0ca6\u0cbf\u0ca6\u0ccd\u0ca6\u0cc0\u0cb0\u0cbf?","leaf":"\u0c8e\u0cb2\u0cc6 \u0caa\u0cb0\u0cbf\u0cb6\u0cc0\u0cb2\u0cbf\u0cb8\u0cbf","weather":"\u0cb8\u0ccd\u0ca5\u0cb3\u0cc0\u0caf \u0cb9\u0cb5\u0cbe\u0cae\u0cbe\u0ca8","add_crop":"\u0cac\u0cc6\u0cb3\u0cc6 \u0cb8\u0cc7\u0cb0\u0cbf\u0cb8\u0cbf","recent":"\u0c87\u0ca4\u0ccd\u0ca4\u0cc0\u0c9a\u0cbf\u0ca8 \u0caa\u0cb0\u0cbf\u0cb6\u0cc0\u0cb2\u0ca8\u0cc6\u0c97\u0cb3\u0cc1","none":"\u0ca8\u0cbf\u0cae\u0ccd\u0cae \u0caa\u0cb0\u0cbf\u0cb6\u0cc0\u0cb2\u0ca8\u0cc6\u0c97\u0cb3\u0cc1 \u0c87\u0cb2\u0ccd\u0cb2\u0cbf \u0ca4\u0ccb\u0cb0\u0cbf\u0cb8\u0cb2\u0cbe\u0c97\u0cc1\u0ca4\u0ccd\u0ca4\u0cb5\u0cc6.","crops":"\u0ca8\u0cbf\u0cae\u0ccd\u0cae \u0cac\u0cc6\u0cb3\u0cc6\u0c97\u0cb3\u0cc1","no_crops":"Crop Monitoring \u0ca8\u0cb2\u0ccd\u0cb2\u0cbf \u0cac\u0cc6\u0cb3\u0cc6 \u0cb8\u0cc7\u0cb0\u0cbf\u0cb8\u0cbf.","cols":["ID","\u0ca6\u0cbf\u0ca8\u0cbe\u0c82\u0c95","\u0cac\u0cc6\u0cb3\u0cc6","\u0c85\u0ca8\u0cc1\u0cae\u0cbe\u0ca8","\u0ca8\u0c82\u0cac\u0cbf\u0c95\u0cc6"]},
    "Telugu":{"nav":"\u0c28\u0c3e\u0c35\u0c3f\u0c17\u0c47\u0c37\u0c28\u0c4d","Home Dashboard":"\u0c39\u0c4b\u0c2e\u0c4d \u0c21\u0c4d\u0c2f\u0c3e\u0c37\u0c4d\u200c\u0c2c\u0c4b\u0c30\u0c4d\u0c21\u0c4d","Disease Detection":"\u0c35\u0c4d\u0c2f\u0c3e\u0c27\u0c3f \u0c17\u0c41\u0c30\u0c4d\u0c24\u0c3f\u0c02\u0c2a\u0c41","AI Recommendations":"AI \u0c38\u0c3f\u0c2b\u0c3e\u0c30\u0c4d\u0c38\u0c41\u0c32\u0c41","Live Weather":"\u0c35\u0c3e\u0c24\u0c3e\u0c35\u0c30\u0c23\u0c02","Detection History":"\u0c17\u0c24 \u0c2a\u0c30\u0c3f\u0c36\u0c40\u0c32\u0c28\u0c32\u0c41","Crop Monitoring":"\u0c2a\u0c02\u0c1f \u0c2a\u0c30\u0c4d\u0c2f\u0c35\u0c47\u0c15\u0c4d\u0c37\u0c23","Reports":"\u0c28\u0c3f\u0c35\u0c47\u0c26\u0c3f\u0c15\u0c32\u0c41","About":"\u0c2a\u0c4d\u0c30\u0c3e\u0c1c\u0c46\u0c15\u0c4d\u0c1f\u0c4d \u0c17\u0c41\u0c30\u0c3f\u0c02\u0c1a\u0c3f","analyze":"\u0c06\u0c15\u0c41\u0c28\u0c41 \u0c2a\u0c30\u0c4d\u0c36\u0c40\u0c32\u0c3f\u0c02\u0c1a\u0c02\u0c21\u0c3f","upload":"\u0c38\u0c4d\u0c2a\u0c37\u0c4d\u0c1f\u0c2e\u0c48\u0c28 \u0c06\u0c15\u0c41 \u0c1a\u0c3f\u0c24\u0c4d\u0c30\u0c3e\u0c28\u0c4d\u0c28\u0c3f \u0c05\u0c2a\u0c4d\u200c\u0c32\u0c4b\u0c21\u0c4d \u0c1a\u0c47\u0c2f\u0c02\u0c21\u0c3f","farm":"\u0c2e\u0c46\u0c30\u0c41\u0c17\u0c48\u0c28 \u0c38\u0c2e\u0c3e\u0c1a\u0c3e\u0c30\u0c02\u0c24\u0c4b \u0c06\u0c30\u0c4b\u0c17\u0c4d\u0c2f\u0c15\u0c30\u0c2e\u0c48\u0c28 \u0c2a\u0c02\u0c1f\u0c32\u0c28\u0c41 \u0c2a\u0c02\u0c21\u0c3f\u0c02\u0c1a\u0c02\u0c21\u0c3f.","hero_sub":"\u0c2a\u0c02\u0c1f \u0c06\u0c30\u0c4b\u0c17\u0c4d\u0c2f\u0c3e\u0c28\u0c4d\u0c28\u0c3f \u0c1a\u0c42\u0c21\u0c02\u0c21\u0c3f, \u0c2e\u0c40 \u0c2a\u0c4d\u0c30\u0c3e\u0c02\u0c24 \u0c35\u0c3e\u0c24\u0c3e\u0c35\u0c30\u0c23\u0c3e\u0c28\u0c4d\u0c28\u0c3f \u0c24\u0c46\u0c32\u0c41\u0c38\u0c41\u0c15\u0c4b\u0c02\u0c21\u0c3f, \u0c38\u0c3e\u0c17\u0c41 \u0c35\u0c3f\u0c35\u0c30\u0c3e\u0c32\u0c28\u0c41 \u0c12\u0c15\u0c1a\u0c4b\u0c1f \u0c09\u0c02\u0c1a\u0c02\u0c21\u0c3f.","total":"\u0c2e\u0c4a\u0c24\u0c4d\u0c24\u0c02 \u0c1a\u0c46\u0c15\u0c4d\u0c32\u0c41","healthy":"\u0c06\u0c30\u0c4b\u0c17\u0c4d\u0c2f\u0c15\u0c30\u0c2e\u0c48\u0c28 \u0c2a\u0c02\u0c1f\u0c32\u0c41","review":"\u0c2e\u0c30\u0c4b\u0c38\u0c3e\u0c30\u0c3f \u0c1a\u0c42\u0c21\u0c02\u0c21\u0c3f","get_started":"\u0c2a\u0c4d\u0c30\u0c3e\u0c30\u0c02\u0c2d\u0c3f\u0c02\u0c1a\u0c02\u0c21\u0c3f","choose":"\u0c08 \u0c30\u0c4b\u0c1c\u0c41 \u0c2e\u0c40\u0c30\u0c41 \u0c0f\u0c2e\u0c3f \u0c1a\u0c47\u0c2f\u0c3e\u0c32\u0c28\u0c41\u0c15\u0c41\u0c02\u0c1f\u0c41\u0c28\u0c4d\u0c28\u0c3e\u0c30\u0c41?","leaf":"\u0c06\u0c15\u0c41 \u0c1a\u0c46\u0c15\u0c4d \u0c1a\u0c47\u0c2f\u0c02\u0c21\u0c3f","weather":"\u0c38\u0c4d\u0c25\u0c3e\u0c28\u0c3f\u0c15 \u0c35\u0c3e\u0c24\u0c3e\u0c35\u0c30\u0c23\u0c02","add_crop":"\u0c2a\u0c02\u0c1f\u0c28\u0c41 \u0c1c\u0c4b\u0c21\u0c3f\u0c02\u0c1a\u0c02\u0c21\u0c3f","recent":"\u0c07\u0c1f\u0c40\u0c35\u0c32\u0c3f \u0c2a\u0c30\u0c3f\u0c36\u0c40\u0c32\u0c28\u0c32\u0c41","none":"\u0c2e\u0c40 \u0c2a\u0c30\u0c3f\u0c36\u0c40\u0c32\u0c28\u0c32\u0c41 \u0c07\u0c15\u0c4d\u0c15\u0c21 \u0c15\u0c28\u0c3f\u0c2a\u0c3f\u0c38\u0c4d\u0c24\u0c3e\u0c2f\u0c3f.","crops":"\u0c2e\u0c40 \u0c2a\u0c02\u0c1f\u0c32\u0c41","no_crops":"Crop Monitoring \u0c32\u0c4b \u0c2a\u0c02\u0c1f\u0c28\u0c41 \u0c1c\u0c4b\u0c21\u0c3f\u0c02\u0c1a\u0c02\u0c21\u0c3f.","cols":["ID","\u0c24\u0c47\u0c26\u0c40","\u0c2a\u0c02\u0c1f","\u0c2b\u0c32\u0c3f\u0c24\u0c02","\u0c28\u0c2e\u0c4d\u0c2e\u0c15\u0c02"]}
}
language=st.sidebar.selectbox("Language",list(LANGUAGE_TEXT))
tr=LANGUAGE_TEXT[language]
crop_table_labels={
    "English":["Crop","Planting date","Notes"],
    "Hindi":["\u092b\u0938\u0932","\u092c\u0941\u0935\u093e\u0908 \u0915\u0940 \u0924\u093e\u0930\u0940\u0916","\u0928\u094b\u091f\u094d\u0938"],
    "Kannada":["\u0cac\u0cc6\u0cb3\u0cc6","\u0ca8\u0c9f\u0ccd\u0c9f \u0ca6\u0cbf\u0ca8\u0cbe\u0c82\u0c95","\u0cae\u0cbe\u0cb9\u0cbf\u0ca4\u0cbf"],
    "Telugu":["\u0c2a\u0c02\u0c1f","\u0c28\u0c3e\u0c1f\u0c3f\u0c28 \u0c24\u0c47\u0c26\u0c40","\u0c17\u0c2e\u0c28\u0c3f\u0c15\u0c32\u0c41"]
}
pages=["Home Dashboard", "Disease Detection", "AI Recommendations", "Live Weather", "Detection History", "Crop Monitoring", "Reports", "About"]
if "nav_page" not in st.session_state:
    st.session_state["nav_page"]="Home Dashboard"
page=st.sidebar.radio(tr["nav"],pages,format_func=lambda value:tr[value],key="nav_page")

def go_to_page(target):
    st.session_state["nav_page"]=target

def show_recommendations(crop_name, label, confidence=None):
    disease=label.lower()
    st.subheader("Recommended next steps")
    if confidence is not None and confidence < 60:
        st.warning("Low-confidence result. Ask an agricultural expert to verify the plant before treatment.")
    if "healthy" in disease:
        st.success("The model classified this sample as healthy. Continue monitoring; one image cannot rule out every problem.")
        st.write("Inspect new growth regularly, keep tools clean, and avoid overwatering.")
    elif "early blight" in disease and crop_name.lower()=="tomato":
        st.write("**Possible tomato early blight.** Check for brown leaf spots with concentric rings and a yellow margin.")
        st.write("**Cultural care:** remove and destroy affected crop debris and rotate crops. TNAU lists *Trichoderma asperellum* seed treatment as an integrated management option.")
        st.write("**Pesticide options listed in TNAU guidance:** Iprodione 50% WP, Azoxystrobin 23% SC, Mancozeb 35% SC, Metiram 70% WG, Pyraclostrobin 20% WG, Zineb 75% WP, Azoxystrobin + Difenoconazole, Metiram + Pyraclostrobin, or Tebuconazole + Trifloxystrobin.")
        st.link_button("View TNAU tomato early-blight guide", "https://agritech.tnau.ac.in/crop_protection/tomato_diseases_2.html")
        st.caption("Reference: TNAU Tomato Early Blight (updated June 2023). This is regional guidance, not a product label; verify current registration and directions for your crop and location.")
    elif "late blight" in disease:
        st.write("Late blight can spread quickly in cool, wet conditions. Confirm promptly with a local agriculture expert. Avoid handling wet plants and remove severely affected material safely.")
        if crop_name.lower()=="tomato":
            st.markdown("**Fungicide options listed for tomato late blight by TNAU:**")
            st.markdown("- Cyazofamid 34.5% SC  \n- Azoxystrobin 23% SC  \n- Mancozeb 35% SC  \n- Zineb 75% WP  \n- Azoxystrobin 18.2% + Difenoconazole 11.4% SC")
            st.markdown("**Example trade names in India:** **Tashan** (cyazofamid 34.5% SC) and **Indofil M-45** (mancozeb 75% WP). These are example fungicide products whose manufacturer pages list late blight use on tomato; check that the pack label in your state still lists tomato and late blight before buying or spraying.")
            left,right=st.columns(2)
            left.link_button("Tashan manufacturer information", "https://www.swal.in/fungicides/tashan",use_container_width=True)
            right.link_button("Indofil M-45 manufacturer label", "https://www.indofil.com/agro/fungicides/indofil-m-45",use_container_width=True)
            st.link_button("View TNAU tomato late-blight guidance", "https://agritech.tnau.ac.in/crop_protection/tomato_diseases_8.html")
            st.caption("Sources: TNAU tomato late-blight guide and product manufacturer pages. Brand names are country-specific; these examples are for India and are not universal recommendations.")
        else:
            st.info("No crop-specific product list is configured for this crop yet. Ask your local agricultural extension service to confirm a currently approved product.")
    elif any(word in disease for word in ["virus", "mosaic", "leaf curl", "yellow leaf"]):
        st.write("A virus-like result has no curative pesticide. Get confirmation, remove confirmed infected plants as locally advised, and manage insect vectors only after identifying them.")
    elif "bacterial" in disease:
        st.write("Avoid handling wet plants, sanitize tools, remove affected debris, and seek local confirmation before using any treatment.")
    else:
        st.write("Photograph both leaf surfaces, remove fallen diseased debris, avoid wetting foliage, and ask a local expert to confirm the cause before treatment.")
    st.warning("AI guidance is not a confirmed diagnosis. Product registration and labels vary by crop and region. Use a pesticide only when the local label lists this crop and disease; follow all label safety, pre-harvest, re-entry, and weather directions. Never mix products unless the label allows it.")

if page == "Home Dashboard":
    st.markdown(f'<div class="hero"><div class="kicker">{tr["Home Dashboard"]}</div><h1>{tr["farm"]}</h1><p>{tr["hero_sub"]}</p></div>',unsafe_allow_html=True)
    rows = detections()
    c1,c2,c3 = st.columns(3)
    c1.metric(tr["total"],len(rows),help=tr["total"])
    c2.metric(tr["healthy"],sum("healthy" in r[3].lower() for r in rows))
    c3.metric(tr["review"],sum("healthy" not in r[3].lower() for r in rows))
    st.subheader(tr["get_started"])
    st.caption(tr["choose"])
    a,b,c=st.columns(3)
    a.button(tr["leaf"],width="stretch",on_click=go_to_page,args=("Disease Detection",))
    b.button(tr["weather"],width="stretch",on_click=go_to_page,args=("Live Weather",))
    c.button(tr["add_crop"],width="stretch",on_click=go_to_page,args=("Crop Monitoring",))
    st.subheader(tr["recent"])
    if rows: st.dataframe(pd.DataFrame(rows,columns=tr["cols"]),width="stretch",hide_index=True)
    else: st.info(tr["none"])
    crops=list_crops()
    st.subheader(tr["crops"])
    if crops: st.dataframe(pd.DataFrame(crops,columns=[tr["cols"][0]]+crop_table_labels[language]),width="stretch",hide_index=True)
    else: st.caption(tr["no_crops"])
elif page == "Disease Detection":
    st.title("Plant disease detection")
    st.info("Uses the trained PlantVillage model when model files are installed. Insect pests require a separate trained model.")
    crop=st.text_input("Crop name",placeholder="e.g. Tomato")
    image=st.file_uploader(tr["upload"],type=["jpg","jpeg","png"])
    camera=st.camera_input("Or take a leaf photo")
    image=image or camera
    if image:
        st.image(image,caption="Selected image",use_container_width=True)
        if st.button(tr["analyze"],type="primary"):
            if not crop.strip(): st.warning("Enter the crop name first.")
            else:
                try:
                    label,confidence=predict_disease(image)
                    save_detection(crop.strip(),label,confidence)
                    st.success(f"Prediction: {label} - {confidence:.1f}% confidence")
                    st.warning("AI prediction only. Confirm uncertain results with an agricultural expert.")
                    show_recommendations(crop.strip(),label,confidence)
                except ValueError as e: st.error(str(e))
                except Exception as e: st.error(f"Could not analyze image: {e}")
elif page == "AI Recommendations":
    st.title("Crop care recommendations")
    st.caption("Disease-specific guidance with a sourced tomato early-blight example for project demonstration.")
    rows=detections()
    mode=st.radio("Recommendation source",["Use latest AI detection","Demo: choose crop and disease"],horizontal=True)
    if mode=="Use latest AI detection" and rows:
        item=rows[0]; crop_name,label=item[2],item[3]; confidence=float(item[4])
        st.markdown(f"**Latest result:** {crop_name} - {label} - **Confidence:** {confidence:.1f}%")
    else:
        if mode=="Use latest AI detection": st.info("No saved detections yet. Use demo selection below, or run disease detection first.")
        crop_name=st.selectbox("Select crop",["Tomato","Potato","Apple","Grape","Corn","Other"])
        label=st.selectbox("Select disease for demo guidance",["Tomato - Early blight","Late blight","Bacterial leaf spot","Viral leaf curl","Healthy"])
        confidence=None
        st.caption("Demo selection illustrates the recommendation workflow; it is not an AI diagnosis.")
    disease=label.lower()
    if confidence is not None and confidence < 60:
        st.warning("This result has low model confidence. Ask a local agriculture extension officer to check the plant before treatment.")
    if "healthy" in disease:
        st.success("The selected result is healthy. Continue regular monitoring; one photo cannot rule out every plant problem.")
        st.markdown("**Good practices:** inspect new growth regularly, keep tools clean, and avoid overwatering.")
    elif "early blight" in disease and crop_name.lower()=="tomato":
        st.markdown("### Suggested care plan - Tomato early blight")
        st.markdown("**Symptoms to verify:** brown leaf spots with concentric rings and a yellow margin. This is guidance for field confirmation, not a diagnosis.")
        st.markdown("**Cultural control:** remove and destroy affected crop debris; rotate crops. TNAU also lists *Trichoderma asperellum* seed treatment as an integrated management option.")
        st.markdown("**Chemical options listed by TNAU:** Iprodione 50% WP, Azoxystrobin 23% SC, Mancozeb 35% SC, Metiram 70% WG, Pyraclostrobin 20% WG, Zineb 75% WP, Azoxystrobin + Difenoconazole, Metiram + Pyraclostrobin, or Tebuconazole + Trifloxystrobin. The source includes application rates; confirm current Indian registration and the exact formulation/crop directions on the product label before use.")
        st.link_button("Open TNAU tomato early-blight guidance", "https://agritech.tnau.ac.in/crop_protection/tomato_diseases_2.html")
        st.caption("Reference: Tamil Nadu Agricultural University (TNAU), Tomato Early Blight, updated June 2023. These recommendations are region-specific and may not apply outside India/Tamil Nadu.")
    elif "late blight" in disease:
            st.markdown("**Possible issue:** late blight can spread quickly in cool, wet conditions. Confirm promptly with a local agriculture expert.")
            st.markdown("**First steps:** avoid handling wet plants, remove severely affected material safely, and monitor nearby plants.")
            st.markdown("Chemical control depends on crop, location, and current registration. Ask your local extension service for an approved product and follow its label exactly.")
    elif any(word in disease for word in ["virus", "mosaic", "leaf curl", "yellow leaf"]):
            st.markdown("**Possible issue:** a virus-like result. There is no curative pesticide for plant viruses. Remove confirmed infected plants as advised locally and manage insect vectors only after identifying them.")
    elif "bacterial" in disease:
            st.markdown("**Possible issue:** bacterial disease. Avoid handling wet plants, sanitize tools, remove affected debris, and seek local confirmation before treatment.")
    else:
            st.markdown("**Care steps:** photograph both leaf surfaces, remove fallen diseased debris, and avoid wetting foliage. Get local expert confirmation before treatment.")
    st.warning("Guidance is not a confirmed diagnosis. Pesticide product registration and labels vary by crop and region. Use only if your local label lists this crop and disease; follow label PPE, pre-harvest interval, re-entry, and weather restrictions. Never mix products unless the label allows it.")
elif page == "Live Weather":
    st.title("Live weather")
    st.caption("Enter the village plus district/state and country for the best match. Weather lookup requires internet.")
    city=st.text_input("Village, town or city")
    country=st.text_input("District, state, or country (optional but helps locate villages)")
    if st.button("Get weather"):
        if not city.strip(): st.warning("Enter a location.")
        else:
            try:
                w=weather_for_city(city,country)
                a,b,c=st.columns(3); a.metric("Temperature",f"{w['temperature']} C"); b.metric("Humidity",f"{w['humidity']}%"); c.metric("Wind",f"{w['wind']} km/h")
                st.write(f"Conditions: {w['condition']} - {w['place']}")
                st.markdown(f"[Open location in Google Maps](https://www.google.com/maps/search/?api=1&query={w['lat']},{w['lon']})")
                st.caption("Weather guidance is a risk indicator, not a confirmed plant diagnosis. Check local product labels before any treatment.")
            except Exception as e: st.error(f"Weather unavailable: {e}")
elif page == "Detection History":
    st.title("Detection history")
    rows=detections()
    if rows:
        st.dataframe(pd.DataFrame(rows,columns=["ID","Date","Crop","Prediction","Confidence"]),use_container_width=True,hide_index=True)
        choices={f"#{r[0]} - {r[2]} - {r[3]}":r[0] for r in rows}
        selected=st.selectbox("Select a detection to delete",list(choices))
        if st.button("Delete selected detection"):
            delete_detection(choices[selected]); st.success("Detection deleted."); st.rerun()
    else: st.info("No saved detections yet. Detection saving is ready in the local database; see project setup notes.")
elif page == "Crop Monitoring":
    st.title("Crop monitoring")
    with st.form("crop"):
        name=st.text_input("Crop name"); date=st.date_input("Planting date"); notes=st.text_area("Notes"); submit=st.form_submit_button("Add crop")
    if submit:
        if name.strip(): add_crop(name.strip(),str(date),notes); st.success("Crop added.")
        else: st.warning("Enter a crop name.")
    rows=list_crops()
    if rows:
        st.dataframe(pd.DataFrame(rows,columns=["ID","Crop","Planting date","Notes"]),use_container_width=True,hide_index=True)
        choices={f"#{r[0]} - {r[1]} - {r[2]}":r[0] for r in rows}
        selected=st.selectbox("Select a crop record to delete",list(choices))
        if st.button("Delete selected crop"):
            delete_crop(choices[selected]); st.success("Crop record deleted."); st.rerun()
elif page == "Reports":
    st.title("Reports")
    rows=detections()
    if rows:
        content=pdf_report(rows)
        st.download_button("Download detection summary (PDF)",content,file_name="farm-detection-report.pdf",mime="application/pdf")
    else: st.info("Complete detections before generating a report.")
else:
    st.title("About")
    st.write("A Streamlit starter for crop monitoring and plant disease detection. The app does not claim to detect insect pests without a separate pest model.")
    st.warning("No login or per-farmer privacy is configured yet. Do not deploy with private farmer data until authentication and access controls are added.")


