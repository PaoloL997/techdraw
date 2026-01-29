import streamlit as st
import fitz
import os
import numpy as np
from PIL import Image
import io

from techdraw.agent import TechDraw
from techdraw.prompts import ZOOMING_PROMPT
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="AI Analysis",
    page_icon="📏",
    layout="centered"
)

@st.cache_resource
def get_agent() -> TechDraw:
    return TechDraw(thinking_level="medium")

def get_image(path: str) -> bytes:
    doc = fitz.open(path)
    page = doc[0]
    pix = page.get_pixmap(dpi=300)
    img_data = pix.tobytes("png")
    doc.close()
    return img_data

def get_size(page: fitz.Page):
    rect = page.rect
    width = int(rect.width)
    height = int(rect.height)
    return width, height

def need2zoom(width, height, min_threshold: float = 28.0) -> bool:
    w, h = int(width / 72), int(height / 72)
    max_d = max(w, h)
    return max_d > min_threshold

def crop(image: np.ndarray, bbox: tuple, pix: fitz.Pixmap):
    xmin, ymin, xmax, ymax = bbox
    cropped_width = pix.width * (xmax - xmin) // 1000
    cropped_height = pix.height * (ymax - ymin) // 1000
    cropped_x = pix.width * xmin // 1000
    cropped_y = pix.height * ymin // 1000
    return image[
            cropped_y : cropped_y + cropped_height,
            cropped_x : cropped_x + cropped_width,
        ]

def numpy_to_bytes(arr: np.ndarray) -> bytes:
    img = Image.fromarray(arr)
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    return buf.getvalue()

if "messages" not in st.session_state:
    st.session_state.messages = []

def send_message(query: str, uploaded_file=None) -> bool:
    file_path = None
    file_name = None
    img_bytes = None
    
    if uploaded_file:
        file_name = uploaded_file.name
        with open(file_name, "wb") as f:
            f.write(uploaded_file.getbuffer())
        file_path = file_name
        
        try:
            img_bytes = get_image(file_path)
        except Exception as e:
            st.error(f"Errore nel caricamento dell'immagine: {e}")
            return False
    
    user_message = {
        "role": "user",
        "content": query,
        "file_name": file_name,
        "file_path": file_path,
        "img_bytes": img_bytes
    }
    st.session_state.messages.append(user_message)
    
    with st.chat_message("user"):
        st.write(query)
        if img_bytes:
            st.image(img_bytes, caption=f"📄 {file_name}", use_container_width=True)
    
    agent = get_agent()
    
    doc = fitz.open(file_path)
    page = doc[0]
    width, height = get_size(page)
    requires_zoom = need2zoom(width, height)
    
    if requires_zoom:
        with st.chat_message("assistant"):
            with st.spinner("Identifico la regione di interesse..."):
                zoom_query = ZOOMING_PROMPT.format(query=query)
                zoom_response = agent.invoke(query=zoom_query, attached=file_path)
                
                if not zoom_response:
                    st.error("❌ Impossibile identificare la regione di interesse")
                    doc.close()
                    return False
                
                bbox = eval(zoom_response.text)
                
                pix = page.get_pixmap(dpi=300)
                img_array = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
                
                cropped_img = crop(img_array, bbox, pix)
                cropped_bytes = numpy_to_bytes(cropped_img)
                
                st.write("Regione di interesse identificata. Adesso analizzo quest'area per rispondere alla domanda dell'utente")
                st.image(cropped_bytes, caption="Area da analizzare", use_container_width=True)
        
        st.session_state.messages.append({
            "role": "assistant",
            "content": "Regione di interesse identificata. Adesso analizzo quest'area per rispondere alla domanda dell'utente",
            "img_bytes": cropped_bytes
        })
        
        with st.chat_message("assistant"):
            with st.spinner("Analisi ..."):
                final_response = agent.invoke(query=query, attached=cropped_img)
                
                if not final_response:
                    content = "❌ Unable to get a response from the agent."
                else:
                    content = final_response.text
                
                st.write(content)
        
        st.session_state.messages.append({
            "role": "assistant",
            "content": content,
        })
    else:
        with st.chat_message("assistant"):
            with st.spinner("📊 Sto analizzando..."):
                response = agent.invoke(query=query, attached=file_path)
                
                if not response:
                    content = "❌ Unable to get a response from the agent."
                else:
                    content = response.text
                
                st.write(content)
        
        st.session_state.messages.append({
            "role": "assistant",
            "content": content,
        })
    
    doc.close()
    
    if file_path and os.path.exists(file_path):
        try:
            os.remove(file_path)
        except:
            pass
    
    return True

st.title("📏 AI Powered Draw Analysis")

with st.sidebar:
    if st.button("🗑️ Nuova Chat"):
        st.session_state.messages = []
        st.rerun()

for i, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        if msg["role"] == "user":
            st.write(msg["content"])
            if msg.get("img_bytes"):
                st.image(msg["img_bytes"], caption=f"📄 {msg['file_name']}", use_container_width=True)
        else:
            st.write(msg["content"])
            if msg.get("img_bytes"):
                st.image(msg["img_bytes"], caption="Area analizzata", use_container_width=True)

user_input = st.chat_input("Ask a question about the technical drawing...")

uploaded_file = st.file_uploader("Upload a technical drawing", type=["pdf"])

if user_input:
    send_message(user_input, uploaded_file)
    st.rerun()