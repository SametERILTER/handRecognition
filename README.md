# 🖐️ Hand Gesture Mouse Control

A Python project that lets you **control your computer mouse using hand gestures**.  
It uses **MediaPipe**, **OpenCV**, and **PyAutoGUI** to detect your hand through a webcam and convert movements into real-time mouse actions such as move, click, and drag.

---

## 🚀 Features

- 🖱️ Move the mouse with your **index finger**  
- 👆 Perform a **click** by bringing your index and middle fingers together  
- ✊ Hold your fingers together to **drag**  
- 📹 Works in real time with a standard webcam  
- ⚡ Smooth movement with position averaging and distance filtering  

---

## 🧠 How It Works

1. **Camera Input:** Captures video frames using OpenCV.  
2. **Hand Detection:** Uses MediaPipe to detect and track hand landmarks.  
3. **Position Mapping:** Converts fingertip coordinates (0–1 range) to your actual screen size.  
4. **Gesture Recognition:**  
   - Index + middle finger → click  
   - Hold together → drag  
   - Index finger movement → move cursor  
5. **Mouse Control:** Uses PyAutoGUI to simulate real mouse actions.  

---

## 🧩 Technologies Used

- **Python**
- **OpenCV**
- **MediaPipe**
- **PyAutoGUI**
- **NumPy**
- **Math / Time / Deque (for smoothing & timing)**

Install the required libraries:
```bash
pip install opencv-python mediapipe pyautogui numpy
