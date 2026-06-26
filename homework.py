import threading
import time
import wave

import numpy as np
import matplotlib.pyplot as plt
import pyaudio
import speech_recognition as sr

chunk = 1024
sample_format = pyaudio.paInt16
channels = 1
sample_rate = 44100

audio_file = "recording.wav"
text_file = "transcription.txt"

frames = []
stop = threading.Event()


def stop_recording():
    input("\nPress Enter to stop recording...\n")
    stop.set()


def loading():
    symbols = "|/-\\"
    i = 0
    while not stop.is_set():
        print(f"\rRecording {symbols[i % len(symbols)]}", end="")
        i += 1
        time.sleep(0.1)


audio = pyaudio.PyAudio()

stream = audio.open(
    format=sample_format,
    channels=channels,
    rate=sample_rate,
    input=True,
    frames_per_buffer=chunk
)

print("Recording started.")

threading.Thread(target=stop_recording).start()
threading.Thread(target=loading).start()

while not stop.is_set():
    data = stream.read(chunk)
    frames.append(data)

stream.stop_stream()
stream.close()
audio.terminate()

print("\nRecording finished.")

with wave.open(audio_file, "wb") as file:
    file.setnchannels(channels)
    file.setsampwidth(pyaudio.PyAudio().get_sample_size(sample_format))
    file.setframerate(sample_rate)
    file.writeframes(b"".join(frames))

print("Audio saved.")

samples = np.frombuffer(b"".join(frames), dtype=np.int16)
time_axis = np.arange(len(samples)) / sample_rate

plt.figure(figsize=(12, 4))
plt.plot(time_axis, samples)
plt.title("Audio Waveform")
plt.xlabel("Time (seconds)")
plt.ylabel("Amplitude")
plt.grid(True)
plt.show()

recognizer = sr.Recognizer()

with sr.AudioFile(audio_file) as source:
    recording = recognizer.record(source)

print("Converting speech to text...")

try:
    text = recognizer.recognize_google(recording)
    print("\nTranscription:")
    print(text)

except sr.UnknownValueError:
    text = "Speech could not be understood."
    print(text)

except sr.RequestError:
    text = "Could not connect to Google Speech Recognition."
    print(text)

with open(text_file, "w", encoding="utf-8") as file:
    file.write(text)

print("\nText saved to", text_file)
print("Program completed.")