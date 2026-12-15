import speech_recognition as sr
from faster_whisper import WhisperModel

# Initialize microphone
recognizer = sr.Recognizer()

# Load Whisper multilingual model
model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8"
)

# Capture voice
with sr.Microphone() as source:

    print("ECHO VISION is listening...")

    audio = recognizer.listen(
        source,
        timeout=30,
        phrase_time_limit=40
    )

# Save captured audio as WAV
with open("voice_test.wav", "wb") as file:
    file.write(audio.get_wav_data())

print("Voice captured successfully!")

# Convert voice into text using Whisper
segments, info = model.transcribe(
    "voice_test.wav",
    language=None,
    beam_size=5
)

# Collect recognized words
recognized_text = " ".join(
    segment.text.strip() for segment in segments
)

print("Detected language:", info.language)
print("You said:", recognized_text)
