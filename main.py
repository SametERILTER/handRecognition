import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import time
from collections import deque
import math

# MediaPipe ve PyAutoGUI ayarları
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_drawing = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

screen_w, screen_h = pyautogui.size()

history_len = 7
x_history = deque(maxlen=history_len)
y_history = deque(maxlen=history_len)

move_threshold = 10
prev_time = 0
fps_limit = 30

click_threshold = 0.04
clicked = False

drag_threshold = 0.03
dragging = False

def distance(point1, point2):
    return math.hypot(point1.x - point2.x, point1.y - point2.y)


x_min, x_max = 0.2, 0.8
y_min, y_max = 0.2, 0.8

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        hand_landmarks = results.multi_hand_landmarks[0]

        # İşaret parmağı ucu koordinatları (kamera alanında 0-1 arası)
        x = hand_landmarks.landmark[8].x
        y = hand_landmarks.landmark[8].y

        # Kameradaki koordinatı iç dikdörtgenle sınırla
        x = max(min(x, x_max), x_min)
        y = max(min(y, y_max), y_min)

        # Normalize et (0-1 aralığına getir)
        x_norm = (x - x_min) / (x_max - x_min)
        y_norm = (y - y_min) / (y_max - y_min)

        # Ekran koordinatına ölçekle
        screen_x = np.interp(x_norm, [0, 1], [0, screen_w])
        screen_y = np.interp(y_norm, [0, 1], [0, screen_h])

        # Hareket geçmişine ekle
        x_history.append(screen_x)
        y_history.append(screen_y)

        avg_x = sum(x_history) / len(x_history)
        avg_y = sum(y_history) / len(y_history)

        if len(x_history) == 1:
            prev_x, prev_y = avg_x, avg_y
        else:
            prev_x, prev_y = x_history[-2], y_history[-2]

        dist = math.hypot(avg_x - prev_x, avg_y - prev_y)
        curr_time = time.time()

        # Mouse hareketini belli FPS ve mesafe eşiklerine göre yap
        if dist > move_threshold and (curr_time - prev_time) > 1/fps_limit:
            if dragging:
                pyautogui.dragTo(avg_x, avg_y, duration=0.05, button='left')
            else:
                pyautogui.moveTo(avg_x, avg_y, duration=0.05)
            prev_time = curr_time

        # Parmaklar arası mesafeyi hesapla
        index_finger_tip = hand_landmarks.landmark[8]
        middle_finger_tip = hand_landmarks.landmark[12]
        parmak_mesafe = distance(index_finger_tip, middle_finger_tip)

        # Tek tıklama kontrolü
        if parmak_mesafe < click_threshold and not dragging:
            if not clicked:
                pyautogui.click()
                clicked = True
        else:
            clicked = False

        # Basılı tutma (drag) kontrolü
        if parmak_mesafe < drag_threshold:
            if not dragging:
                pyautogui.mouseDown()
                dragging = True
        else:
            if dragging:
                pyautogui.mouseUp()
                dragging = False

        # El ve parmak landmarklarını çiz
        mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    # FPS hesaplama ve gösterme
    new_frame_time = time.time()
    fps = 1 / (new_frame_time - prev_time) if (new_frame_time - prev_time) > 0 else 0
    prev_time = new_frame_time
    cv2.putText(frame, f'FPS: {int(fps)}', (10, 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    
    # Sağ tarafta bilgi kutusu
    h, w = frame.shape[:2]
    box_w = 300
    pad = 16
    x1 = w - box_w - pad
    y1 = pad
    x2 = w - pad
    y2 = y1 + 90

    overlay = frame.copy()
    cv2.rectangle(overlay, (x1, y1), (x2, y2), (30, 30, 30), -1)           # koyu dolgu
    alpha = 0.65
    cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)            # saydamlık uygula

    text_color = (230, 230, 230)
    line1 = "Parmaklari birlestirme - Tek tik"
    line2 = "Parmaklari basili tutma - Basili tutma"
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 0.55
    thickness = 1
    y_text = y1 + 30
    cv2.putText(frame, line1, (x1 + 12, y_text), font, scale, text_color, thickness, cv2.LINE_AA)
    cv2.putText(frame, line2, (x1 + 12, y_text + 30), font, scale, text_color, thickness, cv2.LINE_AA)

    cv2.imshow("El Hareketleri ile Mouse", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
