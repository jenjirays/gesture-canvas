# Gesture Canvas

Gesture Canvas is a Python application that allows users to draw on a virtual canvas using hand gestures. 
It utilizes the `MediaPipe` and `OpenCV` library for gesture recognition.

Currently, it supports only the right hand usage. The update for left hand support is in progress.

## Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/jenjirays/gesture-canvas.git

cd gesture-canvas
```
### 2. Set Up a Virtual Environment
```bash
python -m venv .venv

source .venv/bin/activate  # On Windows use `.venv\Scripts\activate`
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python main.py
```

## Gesture Controls
- ✌️: Activate pen
- 🖐️: Activate eraser
- ☝️: Draw/Erase
- 🤙: Undo 
- 👍: Finished, save the drawing

## License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments
This project was inspired by the work of various developers in the field of gesture recognition and computer vision. 
Special thanks to the MediaPipe and OpenCV communities for their contributions.

## Have Fun! :)