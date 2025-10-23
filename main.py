#!/usr/bin/env python3
import serial
import time
import wave
import sys
from datetime import datetime
from openai import OpenAI

# --- CONFIGURATION ---
PORT = '/dev/ttyUSB0'        # Change to 'COM3' on Windows
BAUD = 250000
TRANSCRIBE_MODEL = "gpt-4o-mini-transcribe"
CHAT_MODEL = "gpt-5-mini"

# YOUR OPENAI API KEY HERE, DO NOT SHARE THIS WITH ANYONE
OPENAI_API_KEY = ""


client = OpenAI(api_key=OPENAI_API_KEY)

# --- SERIAL SETUP ---
theoretical_rate = BAUD / 10  # bytes/sec (1 start + 8 data + 1 stop bits)
try:
    ser = serial.Serial(PORT, BAUD, timeout=1)
except serial.SerialException as e:
    sys.exit(f"Serial open error: {e}")

ser.reset_input_buffer()
time.sleep(0.05)
print(f"Listening on {PORT} @ {BAUD} baud...")


# --- RECORD FUNCTION ---
def record_once():
    """Wait for 0x01, record bytes until 0x00."""
    print("Waiting for start signal (0x01)...")
    while True:
        byte = ser.read(1)
        if byte == b'\x01':
            print("Start signal received. Recording...")
            break
    timestart = time.time()
    samples = bytearray()
    while True:
        data = ser.read(512)
        if not data:
            continue
        if b'\x00' in data:
            stop_index = data.index(b'\x00')
            samples.extend(data[:stop_index])
            print("Stop signal received.")
            break
        samples.extend(data)

    if not samples:
        print("⚠️ No samples recorded.")
        return None

    duration = time.time() - timestart
    measured_rate = (len(samples) / duration)*1.5
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"recording_{timestamp}.wav"

    with wave.open(filename, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(1)
        wf.setframerate(measured_rate)
        wf.writeframes(samples)

    print(f"Saved file: {filename}")
    return filename


# --- TRANSCRIPTION ---
def transcribe_audio(file_path):
    """Convert WAV to text using OpenAI transcription model."""
    print("Transcribing audio...")
    with open(file_path, "rb") as f:
        response = client.audio.transcriptions.create(
            model=TRANSCRIBE_MODEL,
            file=f
        )
    text = response.text.strip()
    print("\n🗣️ Transcription:")
    print("----------------------------------")
    print(text)
    print("----------------------------------")
    return text


# --- LCD TEXT FORMATTER ---
def format_lcd_reply(text):
    """Shrink output to 16x2 LCD (max 32 chars total)."""
    print("Formatting LCD reply...")
    system_prompt = (
        "You are an assistant that formats responses for a 16x2 LCD screen. "
        "Response must fit in 2 lines of 16 characters max (≤32 chars total)."
    )
    
    completion = client.responses.create(
        model= CHAT_MODEL,
        tools = [
            {"type": "web_search"},
        ],
        instructions = system_prompt,
        input = text
    )
    reply = completion.output_text
    
    print("\n💬 LCD Reply:")
    print("----------------------------------")
    print(reply)
    print("----------------------------------")
    return reply


# --- MAIN LOOP ---
try:
    while True:
        file_path = record_once()
        if not file_path:
            continue

        transcription = transcribe_audio(file_path)
        lcd_text = format_lcd_reply(transcription)

        # Send short reply back to Arduino (for LCD display)
        try:
            ser.write((lcd_text+'\n').encode("ascii", "ignore"))
            print(f"✅ Sent to Arduino: {lcd_text}")
        except Exception as e:
            print(f"⚠️ Failed to send to Arduino: {e}")

        print("Waiting for next recording...\n")

except KeyboardInterrupt:
    print("\nExiting gracefully.")
finally:
    ser.close()
