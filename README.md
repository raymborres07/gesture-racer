# 🏎️ Gesture Racer: Computer Vision HMI Demo

A **hands-free driving game** controlled entirely by computer vision. This project demonstrates real-time **Human-Machine Interface (HMI)** concepts by using a standard webcam to detect hand gestures and translate them into steering controls.

Built with **Python**, **OpenCV**, **MediaPipe**, and **Pygame**.

![Tech Stack](https://img.shields.io/badge/Tech-OpenCV%20%7C%20MediaPipe%20%7C%20Pygame-blue)

## 🎮 How It Works
Instead of a keyboard or joystick, the game uses your **webcam** as the sensor.
1.  **Hand Detection:** Uses Google's MediaPipe to find hand landmarks in real-time.
2.  **Angle Calculation:** Calculates the angle between your two wrists to determine "Steering Tilt."
3.  **Game Physics:** Maps that tilt angle to the car's velocity in the Pygame engine.

## 🚀 Installation

1.  **Clone the repo:**
    ```bash
    git clone [https://github.com/YOUR_USERNAME/gesture-racer.git](https://github.com/YOUR_USERNAME/gesture-racer.git)
    cd gesture-racer
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## 🕹️ Controls
1.  Run the game:
    ```bash
    python main.py
    ```
2.  **Hold your hands up** in front of the camera like you are holding an invisible steering wheel.
3.  **Tilt Left** to go Left.
4.  **Tilt Right** to go Right.
5.  **Dodge the blue blocks!**

## 🛠️ The Logic
* **Sensor Fusion:** Converting raw pixel data (video feed) into a clean control signal (float angle).
* **Latency Management:** The CV pipeline is optimized to run at 60 FPS alongside the game loop.

## 📄 License
MIT License. Drive safely!

Built with ⚡ and passion by Raymond Borres™