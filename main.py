### Very basic chat for prototyping

import streamlit as st
from agents import MasterModel
from dotenv import load_dotenv
from vosk import Model, KaldiRecognizer
try:
    import sounddevice as sd  # If the system dependency portaudio is not installed,
    sd.query_devices()        # this will fail and speech input will not be available.
    SOUNDDEVICE_AVAILABLE = True
except Exception as e:
    SOUNDDEVICE_AVAILABLE = False
import queue
import os

load_dotenv()


col1, col2 = st.columns([8, 1])  # Narrow right column for emoji

with col2:
    st.markdown("<h1 style='font-size: 90px; text-align: right;'>🍽️</h1>", unsafe_allow_html=True)

with col1:
    st.title("💬 CoCoMiX Assistant")
    st.markdown("##### Convenient Cooking Helper and Thermomix-Optimizer")
model = MasterModel("mistral/mistral-small-2506")

if SOUNDDEVICE_AVAILABLE:
    # Load Vosk model
    vosk_model_path = 'stt_model'  # Path to Vosk model directory
    if not os.path.exists(vosk_model_path):
        st.error("Vosk model not found. Please download and place it in the 'stt_model' folder.")
    else:
        vosk_model = Model(vosk_model_path)

    # Audio recording
    q = queue.Queue()
    SAMPLE_RATE= 16000
    DURATION=10  # we record for 10 seconds, then transcribe

def record_audio():
    def callback(indata, frames, time, status):
        q.put(bytes(indata))

    with sd.RawInputStream(samplerate=SAMPLE_RATE, blocksize=8000, dtype='int16',
                           channels=1, callback=callback):
        st.info("🎙️ Recording for 10 seconds...")
        sd.sleep(DURATION * 1000)


def transcribe_audio():
    def extract_text():
        import json
        return json.loads(rec.Result())
    rec = KaldiRecognizer(vosk_model, SAMPLE_RATE)
    text = ""
    while not q.empty():
        data = q.get()
        if rec.AcceptWaveform(data):
            result = extract_text()
            text += " " + result.get("text", "")
    return text.strip()

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []


# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if SOUNDDEVICE_AVAILABLE:
    # Voice input button
    if st.button("🎤 Speak Now"):
        record_audio()
        prompt = transcribe_audio()
        if prompt:
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.status("🤖 Thinking... please wait", expanded=False) as status:
                response = model.respond(prompt)
                status.update(label="✅ Done!", state="complete")

            st.session_state.messages.append({"role": "assistant", "content": response})
            with st.chat_message("assistant"):
                st.markdown(response)
        else:
            st.warning("I couldn't understand you. Please try again.")
#else:  # Commented out for cleaner UI
    #st.info("Microphone input is disabled. Install PortAudio to enable speech input capability.")

# Chat input
if prompt := st.chat_input("Type your message..."):
    # User message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Bot response (simple echo or dummy logic)

    with st.status("🤖 Thinking... please wait", expanded=False) as status:
        response = model.respond(prompt)
        status.update(label="✅ Done!", state="complete")
    st.session_state.messages.append({"role": "assistant", "content": response})
    with st.chat_message("assistant"):
        st.markdown(response)
