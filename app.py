from kivy.app import App
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.graphics import Color, Rectangle
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
import speech_recognition as sr
import threading
import cv2
import pygame
from faster_whisper import WhisperModel
from kivy.graphics.texture import Texture
from ultralytics import YOLO
import easyocr

import asyncio
import edge_tts
import os
# for Voice output - Text-to-Speech conversion(edge-tts)
# asyncio – runs asynchronous tasks.
# edge_tts – converts text into natural speech.
# os – helps manage the generated audio file.

# cv2 – Captures webcam frames.
# Texture – Converts image data into a format Kivy can display.
from kivy.clock import Clock
# Kivy provides a useful tool called Clock.
# It allows us to execute a function repeatedly at a specified interval.


'''
BoxLayout?

It arranges widgets inside a box, either vertically or horizontally.
- orientation="vertical" → One below another.
- orientation="horizontal" → One beside another.
'''

# App – Creates and manages our application.
# Label – Displays text on the application window.

print("Echovision")

class EchovisionApp(App):

    # pass

    def build(self):

        # Main layout
        layout=BoxLayout(orientation="vertical")

         # White background
        with layout.canvas.before:
            Color(1, 1, 1, 1)
            self.bg = Rectangle(pos=layout.pos,size=layout.size)

        layout.bind(pos=self.update_bg, size=self.update_bg)


        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        print("ECHO VISION Microphone Connected!")
        
            # sr.Recognizer() – creates the speech recognition object.
            # sr.Microphone() – connects Python to your microphone.
        
        # Microphone sensitivity settings
        self.recognizer.energy_threshold = 300

# Automatically adjust microphone sensitivity
        self.recognizer.dynamic_energy_threshold = True

# Allow natural pauses while speaking
        self.recognizer.pause_threshold = 1.5

# Keep a small silence before and after speech
        self.recognizer.non_speaking_duration = 0.5

        print("ECHO VISION Microphone Calibrated!")



        # listen button
        voice_button_area = AnchorLayout(size_hint=(1, None),height=75)

        listen_button = Button(text="Listen",font_size=18,bold=True,
    size_hint=(None, None),size=(280, 55),background_normal="",
    background_color=(0, 0.56, 0.51, 1),color=(1, 1, 1, 1),
    on_release=self.start_listening)

        # add listen button to its area
        voice_button_area.add_widget(listen_button)

        # Add the voice area to our main content

        
        # Center alignment container
        container = AnchorLayout(anchor_x="center",anchor_y="center" )

        # Heading and tagline layout
        content = BoxLayout(orientation="vertical",spacing=10, size_hint=(None, None),size=(900, 650))


        # App heading
        heading=Label(text="ECHO VISION",color=(0.42, 0.29, 0.72, 1),font_size=36,bold=True,size_hint=(1, 0.2))

        #App Tagline
        tagline=Label(text="See Through AI. Understand Through Voice.",font_size=18,
            color=(0.3, 0.3, 0.3, 1),size_hint=(1, 0.1))

           # Button alignment container
        button_area = BoxLayout(orientation="horizontal",spacing=20,
    size_hint=(1, None),height=75)

        # Start Camera button
        camera_button = Button(text="Start Camera",font_size=18,bold=True,
            size_hint=(None, None),
            size=(280, 55),
            background_normal="",
            background_color=(0.42, 0.29, 0.72, 1),
            color=(1, 1, 1, 1),
            on_release=self.start_camera)

        self.camera_preview = Image(size_hint=(1,0.8),allow_stretch=True, keep_ratio=True)

        # Prepare the camera variable
        self.capture = None  #Stores the webcam connection
        self.camera_event = None #Stores the scheduled camera update
        self.texture = None  #Stores the image texture

        content.add_widget(self.camera_preview)

        # Check (opencv camera) button connection
        # on_release=self.start_camera

        # Display voice input on the screen
        self.voice_result_label = Label(text="Your voice input will appear here...",
    font_size=18,color=(0.25, 0.25, 0.25, 1),size_hint=(1, None),
    height=60)
        # Display extracted OCR text
        self.ocr_result_label = Label(
    text="Recognized text will appear here...",
    font_size=17,color=(0.1, 0.1, 0.1, 1),size_hint=(1, None),halign="left",
    valign="top",padding=(15, 15))

        self.ocr_result_label.bind(
    width=lambda instance, width: setattr(
        instance, "text_size", (width - 30, None)))

        self.ocr_result_label.bind(
    texture_size=lambda instance, size: setattr(
        instance, "height", size[1] + 30))
        
        content.add_widget(self.ocr_result_label)

        # make our voice output reliable with whishper
        # self.whisper_model = WhisperModel( "small",device="cpu",compute_type="int8")
        self.whisper_model = None

        self.is_listening = False
        
        # Add button to its container
        button_area.add_widget(camera_button)

        # Read Text button
        ocr_button = Button(text="Read Text",font_size=18,bold=True,
    size_hint=(None, None),size=(280, 55),background_normal="",
    background_color=(0.1, 0.55, 0.35, 1),color=(1, 1, 1, 1),on_release=self.start_ocr)

        button_area.add_widget(ocr_button)

        stop_button = Button(text="Stop Camera",font_size=18,bold=True,
                    size_hint=(None, None),size=(280, 55),background_normal="",
                    background_color=(0.8, 0.2, 0.2, 1),color=(1, 1, 1, 1),
                    on_release=self.stop_camera)
        
        # for stop button
        button_area.add_widget(stop_button)


        # Add widgets to layout
        content.add_widget(heading)
        content.add_widget(tagline)
        content.add_widget(button_area)

        # listen button (voice area)
        content.add_widget(voice_button_area)
        # voice chat display
        content.add_widget(self.voice_result_label)

        container.add_widget(content)
        layout.add_widget(container)


        pygame.mixer.init()#initializes the audio playback system.

        # Load YOLO object detection model
        self.yolo_model = YOLO("yolov8n.pt")

        print("ECHO VISION YOLO initialized successfully!")

        # Initialize EasyOCR
        self.ocr_reader = easyocr.Reader(['en'], gpu=False)
#t uses your CPU, avoiding the need for a compatible NVIDIA GPU.
        print("ECHO VISION OCR initialized successfully!")


        return layout

#     Create the microphone connection
# Concept: We need Python to access your microphone and listen to your voice.

    
    def start_camera(self, instance):
        self.capture = cv2.VideoCapture(0)

        if not self.capture.isOpened():
            print("Camera could not be opened!")
            return

        print("ECHO VISION Camera Started!")

        self.camera_event = Clock.schedule_interval(self.update_camera, 1/30)

# Clock.schedule_interval() repeatedly calls update_camera(),
#  OpenCV captures each frame, and Kivy Texture updates the preview.

   

    def update_camera(self, dt):
        ret, frame = self.capture.read()
        print("Frame captured:", ret)

        if not ret:
            print("Unable to capture frame!")
            return

        # YOLO object detection
        results = self.yolo_model.predict(source=frame,imgsz=640,conf=0.45,
    verbose=False)
        #existing BGR-to-RGB conversion and Kivy texture update should remain unchanged


        # Store original frame for OCR
        self.current_frame = frame.copy()

     # Draw bounding boxes and labels
        frame = results[0].plot()

        

        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        frame = cv2.flip(frame, 0)

        height, width = frame.shape[:2]

        if self.texture is None:
            self.texture = Texture.create(
                size=(width, height),
                colorfmt='rgb'
            )

        self.texture.blit_buffer(frame.tobytes(),
            colorfmt='rgb',
            bufferfmt='ubyte')

        self.camera_preview.texture = self.texture
        self.camera_preview.canvas.ask_update()


    # Update background when window changes
    def update_bg(self, instance, value):
        self.bg.pos = instance.pos
        self.bg.size = instance.size

    def stop_camera(self, instance):
        if self.camera_event is not None:
            Clock.unschedule(self.update_camera)
            self.camera_event = None

# if self.camera_event is not None: => Check whether camera updates have been scheduled.
# Clock.unschedule(self.update_camera) => Stop repeated camera updates.
# self.camera_event = None => Reset the event variable.
        if self.capture is not None:
            self.capture.release()
            self.capture = None

# self.capture is not None => Check whether a webcam connection exists.
# self.capture.release() => Release the webcam.
# self.capture = None => Reset the camera variable.

#Kivy gives us the basic application structure. We are creating our own application using that structure.
    
# for microphone(outside of build())
    def start_listening(self, instance):
        print("LISTEN BUTTON CLICKED!")

        if self.is_listening:
            print("Already listening. Please wait!")
            return

        self.is_listening = True

        threading.Thread(target=self.listen_to_voice,daemon=True).start()

# OCR processing methods
    def start_ocr(self, instance):
        if self.capture is None or not self.capture.isOpened():
            self.ocr_result_label.text = "Please start the camera first!"
            return

        if not hasattr(self, "current_frame"):
            self.ocr_result_label.text = "Camera frame not available!"
            return

        frame = self.current_frame.copy()

        self.ocr_result_label.text = "Reading text..."

        threading.Thread(target=self.process_ocr,args=(frame,),daemon=True).start()


    def process_ocr(self, frame):
        try:
            print("ECHO VISION OCR Processing Started!")

        # Extract text from image
            results = self.ocr_reader.readtext(frame)

            extracted_text = " ".join(
            result[1] for result in results).strip()

            if extracted_text:
                print("OCR TEXT:", extracted_text)

            # Display extracted text
                Clock.schedule_once(lambda dt: setattr(self.ocr_result_label,
                    "text",extracted_text))

            # Generate speech
                asyncio.run(self.generate_voice(extracted_text))

                print("OCR Voice Generated Successfully!")

            # Play generated voice
                Clock.schedule_once(lambda dt: self.play_voice())

            else:
                Clock.schedule_once(
                lambda dt: setattr(
                    self.ocr_result_label,
                    "text",
                    "No text detected. Please adjust the document."))

        except Exception as e:
            print("OCR Error:", repr(e))

            Clock.schedule_once(
            lambda dt: setattr(
                self.ocr_result_label,
                "text",
                "Unable to read text. Please try again."))

    def listen_to_voice(self):

        try:
            with self.microphone as source:

                print("ECHO VISION is listening...")

                self.recognizer.adjust_for_ambient_noise(
                    source,
                    duration=0.5
                )

                audio = self.recognizer.listen(
                    source,
                    timeout=30,
                    phrase_time_limit=20
                )

            print("Voice captured successfully!")

            # Save audio using a unique filename
            audio_file = f"voice_test_{threading.get_ident()}.wav"

            with open(audio_file, "wb") as file:
                file.write(audio.get_wav_data())

            # Load Whisper only once
            if self.whisper_model is None:

                print("Loading Whisper Base model...")

                self.whisper_model = WhisperModel(
                    "base",
                    device="cpu",
                    compute_type="int8"
                )

                print("Whisper model loaded successfully!")

            # Transcribe audio
            segments, info = self.whisper_model.transcribe(
                audio_file,
                language="en",
                beam_size=5,
                condition_on_previous_text=False
            )

            text = " ".join(
                segment.text.strip() for segment in segments
            ).strip()

            print("Detected language:", info.language)
            print("You said:", text)

            if text:
                Clock.schedule_once(
                    lambda dt: self.update_voice_text(text)
                )

                asyncio.run(self.generate_voice(text))

                Clock.schedule_once(
                    lambda dt: self.play_voice()
                )

            else:
                print("No speech recognized!")

        except sr.WaitTimeoutError:
            print("No speech detected. Please try again.")

        except Exception as e:
            print("Voice processing error:", repr(e))

        finally:
            self.is_listening = False


    def update_voice_text(self, text):
        self.voice_result_label.text = text


    async def generate_voice(self, text):
        # stop() – Stops the previous audio.
        #unload() – Releases the previous MP3 file so Python can write to it again.
        pygame.mixer.music.stop()
                
        pygame.mixer.music.unload()
        # If user speaks tamil,PallaviNeural carry on otherwise ArialNeural takeover 
        if any('\u0B80' <= char <= '\u0BFF' for char in text):
           voice = "ta-IN-PallaviNeural"
        else:
            voice = "en-US-AriaNeural"
            # \u0B80 to \u0BFF represents Tamil Unicode characters.
            # any() checks whether at least one Tamil character exists.

        # voice = "ta-IN-ValluvarNeural"

        print("Selected Voice:", voice)
        print("Text:", text)

        communicate = edge_tts.Communicate(text,voice,rate="-10%",pitch="+0Hz")
# to add natural pause while speaking at output:rate="-10%" – Speaks 10% slower than normal.

# pitch="+0Hz" – Keeps the original female voice pitch.

        await communicate.save("tamil_output.mp3")

        print("MP3 file exists:", os.path.exists("tamil_output.mp3"))
        print("MP3 location:", os.path.abspath("tamil_output.mp3"))

        print("Voice generated successfully!")

    def play_voice(self):
   
        pygame.mixer.music.load("tamil_output.mp3")
        pygame.mixer.music.play()

        print("ECHO VISION is speaking!")

# hint:
# generate_voice() → Converts text into Tamil audio.
# play_voice() → Plays the generated audio.

'''
build() is a method that tells Kivy what should appear inside our application window.

For example:
-> Application window = Created by App.
-> Text, buttons, images = Created using widgets.
-> build() = Returns the main widget that Kivy should display.
'''


# To run the appli/- 
# EchoVisionApp() – Creates an object of our application class.
# .run() – Starts the Kivy application.
EchovisionApp().run()
