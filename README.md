# Speech Recognition System with Arduino Integration

A real-time speech recognition system that interfaces with Arduino to capture audio, transcribe it using OpenAI's API, and display responses on a 16x2 LCD screen.

## 🎯 Overview

This project creates a voice-controlled system where:
1. **Arduino** captures audio from a microphone and sends it to Python
2. **Python** transcribes the audio using OpenAI's speech recognition
3. **AI** formats the response for a 16x2 LCD display
4. **Arduino** displays the formatted response on the LCD

## 🔧 Hardware Requirements

### Arduino Components
- Arduino Uno/Nano/ESP32
- KY-037 Sound Detection Sensor Module
- 16x2 I2C LCD Display
- Push button (for recording control)
- Jumper wires
- Breadboard

### Wiring Diagram

![Circuit Diagram](docs/circuit_image.png)

**Pin Connections:**
- **Pin 4**: Digital output from KY-037
- **Pin A0**: Analog output from KY-037  
- **Pin 2**: Button input
- **SDA**: LCD I2C Data
- **SCL**: LCD I2C Clock
- **5V**: Power supply
- **GND**: Ground

## 📋 Software Requirements

### Python Dependencies
```bash
pip install pyserial openai
```

### Arduino Libraries
- `LiquidCrystal_I2C` (for LCD display)
- `Wire` (for I2C communication)

## ⚙️ Configuration

### Python Configuration
Edit the configuration section in `main.py`:

```python
# --- CONFIGURATION ---
PORT = '/dev/ttyUSB0'        # Change to 'COM3' on Windows
BAUD = 250000
TRANSCRIBE_MODEL = "gpt-4o-mini-transcribe"
CHAT_MODEL = "gpt-5-mini"

# YOUR OPENAI API KEY HERE, DO NOT SHARE THIS WITH ANYONE
OPENAI_API_KEY = "your-api-key-here"
```

### Arduino Configuration
The Arduino sketch (`speech_recognition.ino`) is pre-configured for:
- **Baud Rate**: 250000
- **Audio Pin**: A0 (analog)
- **Button Pin**: 2 (digital)

## 🚀 Usage

### 1. Setup Arduino
1. Upload `speech_recognition.ino` to your Arduino
2. Connect the hardware according to the wiring diagram
3. Open Serial Monitor to verify communication
4. Close Serial Monitor to release port

### 2. Setup Python
1. Install required Python packages:
   ```bash
   pip install pyserial openai
   ```

2. Add your OpenAI API key to `main.py`:
   ```python
   OPENAI_API_KEY = "your-actual-api-key-here"
   ```

3. Run the Python script:
   ```bash
   python main.py
   ```

### 3. Operation
1. **Start Recording**: Press and hold the button connected to pin 2
2. **Speak**: Say something into the microphone
3. **Stop Recording**: Release the button
4. **View Response**: The LCD will display the AI-formatted response

```
Note: If you use gpt-5, response may take a while, be patient
```

## 🔄 How It Works

### Communication Protocol
```
Arduino → Python:
- 0x01: Start recording signal
- Audio data: Raw 8-bit audio samples
- 0x00: Stop recording signal

Python → Arduino:
- ASCII text: Formatted response for LCD display
```

### Audio Processing
1. **Capture**: Arduino reads analog audio from KY-037 sensor
2. **Transmission**: Audio data sent via serial at 250000 baud
3. **Storage**: Python saves audio as WAV file with timestamp
4. **Transcription**: OpenAI API converts speech to text
5. **Formatting**: AI formats response for 16x2 LCD (≤32 characters)
6. **Display**: Arduino receives and displays the formatted text

## 📁 File Structure

```
sketch_oct22a/
├── main.py                    # Python speech recognition script
├── speech_recognition.ino     # Arduino sketch
├── README.md                  # This documentation
└── recording_*.wav           # Generated audio files
```

## 🛠️ Troubleshooting

### Common Issues

**1. Serial Connection Error**
```
Serial open error: [Errno 2] No such file or directory: '/dev/ttyUSB0'
```
- **Solution**: Check if Arduino is connected and find the correct port:
  - Linux: `ls /dev/ttyUSB*` or `ls /dev/ttyACM*`
  - Windows: Check Device Manager for COM ports
  - Update `PORT` variable in `main.py`

**2. No Audio Recording**
- Check KY-037 sensor connections
- Verify analog pin A0 is connected
- Test with Arduino Serial Monitor to see if data is being sent

**3. OpenAI API Errors**
- Verify API key is correct and has credits
- Check internet connection
- Ensure model names are valid

**4. LCD Not Displaying**
- Verify SDA/SCL connections
- Test with I2C scanner sketch

## 🔧 Customization

### Change Audio Quality
Modify the audio processing in `record_once()`:
```python
# Adjust sample rate calculation
measured_rate = (len(samples) / duration) * 1.5  # Current multiplier
```

### Customize LCD Response
Modify the system prompt in `format_lcd_reply()`:
```python
system_prompt = (
    "You are an assistant that formats responses for a 16x2 LCD screen. "
    "Response must fit in 2 lines of 16 characters max (≤32 chars total)."
)
```

### Change Models
Update the model variables:
```python
TRANSCRIBE_MODEL = "whisper-1"  # Alternative transcription model
CHAT_MODEL = "gpt-4"            # Alternative chat model
```

## 📊 Performance Notes

- **Audio Quality**: KY-037 provides basic sound detection, not high-fidelity audio
- **Response Time**: ~2-5 seconds depending on audio length and API response
- **Baud Rate**: 250000 provides good balance of speed and reliability

## 🔒 Security

- **API Key**: Never commit your OpenAI API key to version control
- **Environment**: Consider using environment variables for production:
  ```bash
  export OPENAI_API_KEY="your-key-here"
  ```

## 📝 License

**DISCLAIMER**: This project is provided "as is" without any warranty. The author is not responsible for any damage, loss, or trouble that may occur from using this software or hardware setup. Use at your own risk.

This includes but is not limited to:
- Hardware damage from incorrect wiring
- Software issues or system crashes
- Data loss or corruption
- Any other problems that may arise from using this project

By using this project, you agree to assume all risks and hold the author harmless from any claims or damages.

