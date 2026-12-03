🐾 Automatic Pet Feeder

Computer and Media Lab (CML) – Group Examination Project

⸻

📑 Table of Contents

* 1. Project Overview
* 2. Project Objectives
* 3. System Architecture
* 4. Technology Stack
* 5. System Workflow
* 6. Hardware Implementation
* 7. Serial Communication
* 8. Backend API
* 9. Camera and Media Storage
* 10. Dashboard and Feeding History
* 11. Integration Testing
* 12. Installation and Setup
* 13. Project Structure
* 14. Limitations and Future Improvements
* 15. Conclusion
* 16. Repository and License

⸻

1. 📌 Project Overview

The Automatic Pet Feeder is an IoT-based system designed to automate pet feeding and provide visual monitoring of feeding activities.

The project combines an ESP32 microcontroller, a simulated hardware environment in Wokwi, a Python Flask backend, camera integration, and a desktop dashboard.

When a user presses the feeding button, the ESP32 activates the feeding mechanism. A servo motor opens the food gate, allowing food to fall into the feeding area. An LED and buzzer provide visual and audio feedback.

After the feeding sequence is completed, the ESP32 sends a serial message to the laptop. The laptop application receives this message and triggers the camera system, which captures a photograph and records a 15-second video.

All feeding events are stored with timestamps and media references. The dashboard retrieves and displays the feeding history.

2. 🎯 Project Objectives

The main objectives of this project are:

* Automate the pet feeding process.
* Control the food dispensing mechanism using an ESP32.
* Provide audio and visual feedback during feeding.
* Establish communication between the ESP32 and a laptop.
* Capture photographs and videos after feeding.
* Maintain a timestamped feeding history.
* Provide a dashboard for monitoring feeding activities.
* Implement automated integration tests to verify backend reliability.

3. 🏗️ System Architecture

The system consists of four main components.

3.1 Hardware and ESP32 Controller

The ESP32 controls the feeding mechanism and handles user input.

Component	Function
ESP32	Main microcontroller
Push Button	Initiates feeding
Servo Motor	Opens and closes the food gate
LED	Visual feeding indication
Buzzer	Audio notification
Wokwi	Hardware simulation

The ESP32 runs MicroPython firmware.

3.2 Communication System

The ESP32 communicates with the laptop through serial communication.

After the feeding sequence is completed, the ESP32 sends the message:

FEED

The camera_listener.py program continuously monitors the serial connection. When it receives this message, it sends an HTTP POST request to the Flask backend.

3.3 Backend and Camera System

The backend is developed using Python and Flask.

The server.py file handles HTTP requests and camera operations. OpenCV is used to communicate with the laptop webcam.

The camera system performs the following operations:

1. Opens the webcam.
2. Captures a photograph.
3. Adds a timestamp to the photograph.
4. Saves the photograph in the photos/ directory.
5. Starts video recording in a background thread.
6. Records a 15-second video at 20 FPS.
7. Saves the video in the videos/ directory.
8. Stores feeding information in feeds.json.

3.4 Dashboard

The desktop dashboard is developed using Python Tkinter.

It communicates with the Flask backend and retrieves feeding records.

The dashboard displays:

* Server connection status.
* Total recorded feedings.
* Last feeding timestamp.
* Feeding history.
* Photograph references.
* Video references.

Users can select a feeding record and open its associated photograph or video.

4. 💻 Technology Stack

Technology	Purpose
Python	Backend and application logic
MicroPython	ESP32 programming
ESP32	Hardware controller
Wokwi	Hardware simulation
Flask	Backend API
OpenCV	Camera and video processing
Tkinter	Desktop dashboard
JSON	Feeding history storage
PySerial	Serial communication
Requests	HTTP communication
unittest	Automated integration testing
Git and GitHub	Version control

5. 🔄 System Workflow

The complete application follows this sequence:

1. The user presses the push button.
2. The ESP32 detects the button press.
3. The feeding function is executed.
4. The LED and buzzer provide feedback.
5. The servo motor opens the food gate.
6. Food is dispensed.
7. The servo motor closes the food gate.
8. The ESP32 sends the FEED serial message.
9. camera_listener.py receives the message.
10. The listener sends an HTTP POST request to /feed.
11. The Flask backend activates the camera.
12. OpenCV captures a photograph and records a video.
13. Feeding information is stored in feeds.json.
14. The dashboard retrieves and displays the feeding history.

System Flow Diagram

              USER
                |
                v
          PUSH BUTTON
                |
                v
        ESP32 CONTROLLER
                |
                v
          FEEDING LOGIC
                |
         +------+------+ 
         |      |      |
         v      v      v
        LED   BUZZER  SERVO
                       |
                       v
                 FOOD DISPENSED
                       |
                       v
                SERIAL MESSAGE
                     FEED
                       |
                       v
             camera_listener.py
                       |
                       v
                HTTP POST /feed
                       |
                       v
                 FLASK SERVER
                       |
                       v
                 OPENCV CAMERA
                       |
                 +-----+-----+
                 |           |
                 v           v
               PHOTO       VIDEO
                           (15 sec)
                 |           |
                 +-----+-----+
                       |
                       v
                   feeds.json
                       |
                       v
                   GET /feeds
                       |
                       v
                   DASHBOARD

6. ⚙️ Hardware Implementation

Main File: main.py

The ESP32 program handles the input and output operations.

Input Handling

A push button is connected to GPIO 4.

The program continuously checks the button state. A debounce mechanism of 30 milliseconds is used to avoid detecting multiple presses caused by electrical fluctuations.

When a valid button press is detected, the feed() function is executed.

Output Components

Component	GPIO Pin
Push Button	GPIO 4
LED	GPIO 18
Buzzer	GPIO 23
Servo Motor	GPIO 13

Feeding Sequence

The feed() function performs the following operations:

1. Turns on the LED.
2. Activates the buzzer for one second.
3. Moves the servo to 90 degrees to open the food gate.
4. Waits two seconds to allow food to fall.
5. Returns the servo to zero degrees to close the gate.
6. Turns off the LED.
7. Prints FEED to notify the laptop.

The serial notification connects the hardware operation with the laptop application.

7. 📡 Serial Communication

Main File: camera_listener.py

The camera listener runs on the laptop. It uses PySerial to connect to the Wokwi serial bridge.

Serial Connection

SERIAL_URL = "rfc2217://localhost:4000"

Camera Endpoint

CAMERA_URL = "http://127.0.0.1:5000/feed"

Working Process

* Continuously reads incoming serial messages.
* Checks whether the received message is FEED.
* Sends a POST request to the Flask backend.
* Triggers the camera capture process.

This connects the ESP32 feeding operation with the laptop camera system.

8. 🌐 Backend API

Main File: server.py

The Flask backend provides two main API endpoints.

8.1 POST /feed

This endpoint initiates the camera capture workflow.

Example Command:

curl -X POST http://127.0.0.1:5000/feed

Operations:

* Opens the camera.
* Captures a photograph.
* Starts video recording.
* Stores the feeding timestamp.
* Saves media references.
* Returns a JSON response.

Example Response:

{
  "message": "Feeding recorded",
  "time": "2026-12-03 10:00:00",
  "photo": "photos/feed_example.jpg",
  "video": "videos/feed_example.mp4"
}

8.2 GET /feeds

This endpoint retrieves all stored feeding records.

Example Command:

curl http://127.0.0.1:5000/feeds

The response contains the available feeding history in JSON format.

8.3 Error Handling

Situation	HTTP Status
Successful feeding capture	200
Camera unavailable	500
Frame capture failure	500
Another request during recording	409
Photo save failure	500

9. 📸 Camera and Media Storage

The camera system uses OpenCV to capture and process photographs and videos.

Media Storage Structure

Project/
│
├── photos/
│   └── feed_YYYY-MM-DD_HH-MM-SS.jpg
│
├── videos/
│   └── feed_YYYY-MM-DD_HH-MM-SS.mp4
│
└── feeds.json

Each feeding entry contains:

* Feeding date and time.
* Photograph path.
* Video path.

The video recording runs in a separate background thread so that the Flask server does not need to wait for the complete recording before responding.

10. 📊 Dashboard and Feeding History

Main File: dashboard_charvi.py

The dashboard uses Python Tkinter to provide a graphical user interface.

It communicates with the Flask backend and retrieves feeding history periodically.

Dashboard Features

* Server connection status.
* Total recorded feedings.
* Last feeding timestamp.
* Feeding history.
* Photograph references.
* Video references.

Opening Captured Media

Users can select a feeding record and use:

* Open Photo: Opens the associated photograph.
* Open Video: Opens the associated video.

The application opens the corresponding saved media file.

The dashboard provides an overview of feeding activities and makes previous feeding records accessible.

11. 🧪 Integration Testing

Main File: test_integration.py

The project includes an automated integration testing suite using Python’s unittest framework.

A FakeCamera class is used to simulate different camera conditions without requiring a physical webcam.

Test Cases

No.	Test Case	Purpose
1	Successful feeding request	Verifies successful camera capture and feeding-history creation.
2	Camera unavailable	Checks backend behaviour when the camera cannot open.
3	Frame capture failure	Checks error handling when a camera frame cannot be captured.
4	Second feeding request	Ensures another request is rejected during active video recording.
5	Empty feeding history	Verifies that an empty history returns an empty list.
6	Saved feeding history	Checks that previously stored feeding entries can be retrieved.

Running Integration Tests

Open the terminal in the project directory and execute:

python3 -m unittest -v test_integration.py

Expected Result

Ran 6 tests
OK

The camera and video-recording operations are mocked during automated testing.

The complete hardware and camera workflow must additionally be checked through manual Wokwi simulation.

12. 🚀 Installation and Setup

Prerequisites

Make sure the following are available:

* Python 3
* Visual Studio Code
* Git
* Wokwi environment
* Laptop webcam for real camera capture

Step 1: Clone the Repository

git clone https://github.com/aleesarizal/CML-automatic-pet-feeder.git

Step 2: Enter the Project Directory

cd CML-automatic-pet-feeder

Step 3: Install Dependencies

python3 -m pip install -r requirements.txt

Step 4: Start Wokwi Simulation

Open the project in Wokwi and start the ESP32 simulation using the configured MicroPython firmware.

The wokwi.toml file configures the serial bridge on port 4000.

Step 5: Start the Flask Backend

Open the first terminal:

python3 server.py

Backend address:

http://127.0.0.1:5000

Step 6: Start the Camera Listener

Open a second terminal:

python3 camera_listener.py

Step 7: Start the Dashboard

Open a third terminal:

python3 dashboard_charvi.py

Step 8: Test the Application

1. Confirm that the Wokwi simulation is running.
2. Confirm that the Flask backend is running.
3. Confirm that the serial listener is connected.
4. Open the dashboard.
5. Press the feeding button in the simulation.
6. Observe the LED, buzzer and servo operation.
7. Check the serial output for the FEED message.
8. Verify that the camera captures a photograph.
9. Wait approximately 15 seconds for the video to finish.
10. Check the feeding history in the dashboard.

13. 📁 Project Structure

CML-automatic-pet-feeder/
│
├── main.py
│   └── ESP32 feeding logic and hardware control
│
├── server.py
│   └── Flask backend and camera operations
│
├── camera_listener.py
│   └── Serial communication and camera triggering
│
├── dashboard_charvi.py
│   └── Desktop feeding-history dashboard
│
├── test_integration.py
│   └── Automated integration tests
│
├── INTEGRATION_TESTING.md
│   └── Testing documentation
│
├── diagram.json
│   └── Wokwi hardware simulation diagram
│
├── wokwi.toml
│   └── Wokwi firmware and serial configuration
│
├── micropython.bin
│   └── MicroPython firmware
│
├── requirements.txt
│   └── Python dependencies
│
├── photos/
│   └── Captured photographs
│
├── videos/
│   └── Recorded videos
│
├── feeds.json
│   └── Feeding history
│
├── .gitignore
│   └── Git ignore configuration
│
└── README.md
    └── Project documentation

14. 🔮 Limitations and Future Improvements

The current implementation provides a working feeding sequence, camera monitoring, feeding-history storage and a desktop dashboard.

Possible future improvements include:

* Automatic scheduled feeding.
* Food-level monitoring.
* Low-food notifications.
* Remote access to the dashboard.
* More detailed statistics and feeding trends.
* Improved persistent error and action logging.
* Cloud-based media storage.
* Mobile application integration.

Note: These are proposed extensions and are not represented as implemented features.

15. ✅ Conclusion

The Automatic Pet Feeder demonstrates the integration of embedded systems, IoT communication, backend development, camera technology and graphical user interfaces.

The ESP32 controls the feeding mechanism, while serial communication connects the hardware simulation with the laptop application.

The Flask backend handles camera operations and feeding records, while the Tkinter dashboard provides access to feeding history and captured media.

Automated integration testing further verifies the backend’s behaviour under successful and unsuccessful conditions.

The project demonstrates how hardware, software and communication technologies can work together to create an automated pet-feeding and monitoring system.

⸻

16. 🔗 Repository and License

GitHub Repository:
https://github.com/aleesarizal/CML-automatic-pet-feeder

Project: CML Group Examination Project – Automatic Pet Feeder

License: MIT

⸻

<p align="center">
  <b>🐾 AUTOMATIC PET FEEDER</b><br>
  Computer and Media Lab (CML) – Group Examination Project
</p>