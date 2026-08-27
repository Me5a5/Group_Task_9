# 🏎️ Lane-Dodging Game with Hand Gesture Control

## 📖 Overview
A real-time lane-dodging game controlled entirely by hand gestures detected through a live video stream, using OpenCV and a custom-trained YOLO model. Unlike a click-to-select game, McQueen's position is continuously tracked — he follows your hand left and right across the lanes in real time, while obstacles and power-ups scroll down the track toward him.

---

## 🎮 Features

| Feature | Description |
|---------|-------------|
| 🖐 **Steer** | Open palm gesture maps continuously to McQueen's lane position |
| ✌️ **Kachow Boost** | Peace sign gesture triggers temporary invulnerability |
| 🛞 **Obstacles** | Tire debris / oil slick costs a life on collision |
| ⚡ **Power-ups** | Nitro power-ups add boost points when collected |
| 🎯 **Real-time** | Live video stream detection with OpenCV |
| 🧠 **Custom Model** | YOLOv8 trained on custom hand gesture dataset |

---

## 📊 Dataset Collection

### Objective
Collect and annotate a custom dataset of hand gestures from scratch to train the YOLO model. The dataset must include diverse conditions to ensure the model performs well in real-world scenarios.

### Collection Method
We collected our own dataset using a webcam with OpenCV. The collection script captures images from the live webcam feed and saves them to organized folders.

### Collection Code
```python
# collect_open_palm()
# collect_peace_sign()