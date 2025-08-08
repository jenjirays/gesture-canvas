import time
import cv2
import numpy as np
import mediapipe as mp

# Constants
tool = "select tool"
gesture_start_time = None
gesture_name = None
gesture_delay = 1
drawing = False
prev_x, prev_y = 0, 0
thickness = 2

# History stack for undo
canvas = 255 * np.ones((480, 640, 3), dtype=np.uint8)
canvas_history = [canvas.copy()]

# Initialize MediaPipe
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.6,
                       min_tracking_confidence=0.6,
                       max_num_hands=1)

# Setup webcam
cap = cv2.VideoCapture(0) # Change to your webcam index if needed
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# Finger tip indices as per MediaPipe documentation
FINGER_TIPS = [4, 8, 12, 16, 20]


def fingers_up(hand_landmarks):
    finger_states = []
    finger_states.append(hand_landmarks.landmark[FINGER_TIPS[0]].x < hand_landmarks.landmark[FINGER_TIPS[0] - 1].x)
    for tip in FINGER_TIPS[1:]:
        finger_states.append(hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y)
    return finger_states


def detect_gesture(fingers):
    if fingers[1] and fingers[2] and not fingers[3] and not fingers[4]:
        return "pen_gesture"
    elif all(fingers):
        return "eraser_gesture"
    elif fingers[0] and not fingers[1] and not fingers[2] and not fingers[3] and fingers[4]:
        return "undo_gesture"
    elif fingers[0] and not any(fingers[1:]):
        return "thumbs_up"
    return None


def apply_undo():
    global canvas_history, canvas
    if len(canvas_history) > 1:
        canvas_history.pop()
        canvas = canvas_history[-1].copy()


while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    frame_copy = frame.copy()
    canvas_copy = canvas.copy()

    if result.multi_hand_landmarks:
        hand_landmarks = result.multi_hand_landmarks[0]
        mp_draw.draw_landmarks(frame_copy, hand_landmarks, mp_hands.HAND_CONNECTIONS)

        fingers = fingers_up(hand_landmarks)
        gesture = detect_gesture(fingers)

        if gesture:
            if gesture_name != gesture:
                gesture_name = gesture
                gesture_start_time = time.time()
            else:
                if time.time() - gesture_start_time > gesture_delay:
                    if gesture == "pen_gesture":
                        tool = "draw"
                        print("Pen activated")
                    elif gesture == "eraser_gesture":
                        tool = "erase"
                        print("Eraser activated")
                    elif gesture == "undo_gesture":
                        apply_undo()
                        print("Undo")
                    elif gesture == "thumbs_up":
                        print("Thumbs up detected: saving canvas and exiting.")
                        cv2.imwrite("drawing.png", canvas)
                        break  # Exit the loop to end the program
                    gesture_start_time = None
                    gesture_name = None
        else:
            gesture_start_time = None
            gesture_name = None

        # Drawing / Erasing
        index_finger = hand_landmarks.landmark[8]
        x, y = int(index_finger.x * 640), int(index_finger.y * 480)

        if fingers[1] and not any(fingers[2:]):
            if tool == "draw":
                if drawing:
                    cv2.line(canvas, (prev_x, prev_y), (x, y), (0, 0, 0), thickness)
                else:
                    canvas_history.append(canvas.copy())  # Save state at start of stroke
                prev_x, prev_y = x, y
                drawing = True
            elif tool == "erase":
                canvas_history.append(canvas.copy())  # Save before erasing
                cv2.circle(canvas, (x, y), 10, (255, 255, 255), -1)
        else:
            drawing = False

    # Show current tool
    cv2.putText(frame_copy, f"Tool: {tool}", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 1)

    # Show video and canvas in separate windows
    stroke_mask = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
    _, stroke_mask = cv2.threshold(stroke_mask, 254, 255, cv2.THRESH_BINARY_INV)
    stroke_mask_3ch = cv2.cvtColor(stroke_mask, cv2.COLOR_GRAY2BGR)
    strokes_only = cv2.bitwise_and(canvas, stroke_mask_3ch)
    # Blend strokes with the video frame at 50% opacity
    frame_copy = np.where(stroke_mask_3ch == 255,
                          cv2.addWeighted(frame_copy, 0.5, strokes_only, 0.5, 0),
                          frame_copy)

    cv2.namedWindow("Video Feed", cv2.WINDOW_AUTOSIZE)
    cv2.namedWindow("Canvas", cv2.WINDOW_AUTOSIZE)

    cv2.moveWindow("Video Feed", 100, 100)
    cv2.moveWindow("Canvas", 750, 100)

    cv2.imshow("Video Feed", frame_copy)
    cv2.imshow("Canvas", canvas_copy)

    # ESC to exit
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
