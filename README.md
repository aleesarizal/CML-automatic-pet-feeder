Automatic Pet Feeder
Computer and Media Lab (CML) – Group Examination Project
1. Project Overview
The Automatic Pet Feeder is an IoT-based system designed to automate pet feeding and provide visual monitoring of feeding activities.
The project combines an ESP32 microcontroller, a simulated hardware environment in Wokwi, a Python Flask backend, camera integration and a desktop dashboard.
When a user presses the feeding button, the ESP32 activates the feeding mechanism. A servo motor opens the food gate, allowing food to fall into the feeding area. An LED and buzzer provide visual and audio feedback.
After the feeding sequence is completed, the ESP32 sends a serial message to the laptop. The laptop application receives this message and triggers the camera system, which captures a photograph and records a 15-second video.
All feeding events are stored with timestamps and media references. The dashboard retrieves and displays the feeding history.
2. Project Objectives
The main objectives are:
	●	Automate the pet feeding process.
	●	Control the food dispensing mechanism using an ESP32.
	●	Provide audio and visual feedback during feeding.
	●	Establish communication between the ESP32 and a laptop.
	●	Capture photographs and videos after feeding.
	●	Maintain a timestamped feeding history.
	●	Provide a dashboard for monitoring feeding activities.
	●	Implement automated integration tests to verify backend reliability.
3. System Architecture
The system consists of four main components.
3.1 Hardware and ESP32 Controller
The ESP32 controls the feeding mechanism and handles user input.
The main components include:
|Component  |Function                          | |-----------|----------------------------------| |ESP32      |Main microcontroller              | |Push button|Initiates feeding                 | |Servo motor|Opens and closes the food gate    | |LED        |Indicates feeding activity        | |Buzzer     |Provides an audio notification    | |Wokwi      |Simulates the hardware environment|
The ESP32 runs MicroPython firmware.
3.2 Communication System
The ESP32 communicates with the laptop through a serial connection.
When feeding is completed, the ESP32 prints the message FEED.
The laptop-side camera_listener.py continuously monitors the serial connection. When it receives this message, it sends an HTTP POST request to the Flask backend.
The communication flow is:
	1.	User presses the button.
	2.	ESP32 processes the input.
	3.	Feeding mechanism operates.
	4.	ESP32 prints FEED.
	5.	Serial listener receives the message.
	6.	Listener sends a request to the backend.
	7.	Backend activates the camera.
3.3 Backend and Camera System
The backend is developed using Python and Flask.
The server.py file handles HTTP requests and camera operations.
OpenCV is used to communicate with the laptop webcam.
The camera system performs the following operations:
	●	Opens the webcam.
	●	Captures a photograph.
	●	Adds a date and time stamp to the photograph.
	●	Saves the photograph in the photos/ directory.
	●	Starts a background thread for video recording.
	●	Records a 15-second video at 20 FPS.
	●	Saves the video in the videos/ directory.
	●	Stores the feeding timestamp and media paths in feeds.json.
The backend also prevents a new feeding request while the previous video is being recorded.
3.4 Dashboard
The desktop dashboard is developed using Python Tkinter.
The dashboard is implemented in dashboard_charvi.py.
It communicates with the Flask backend and requests feeding history every two seconds.
The dashboard displays:
	●	Server connection status.
	●	Total number of recorded feedings.
	●	Time of the last feeding.
	●	Feeding history.
	●	Photograph file paths.
	●	Video file paths.
Users can select a feeding record and open its associated photograph or video.
4. Technology Stack
|Technology          |Purpose                        | |--------------------|-------------------------------| |MicroPython         |ESP32 programming              | |ESP32               |Hardware controller            | |Wokwi               |Hardware simulation            | |Python              |Backend and application logic  | |Flask               |HTTP API and backend server    | |OpenCV              |Webcam access and media capture| |Tkinter             |Desktop dashboard              | |JSON                |Feeding-history storage        | |Serial communication|ESP32-to-laptop communication  | |Requests            |HTTP communication             | |PySerial            |Serial connection handling     | |unittest            |Automated integration testing  |
5. Project Workflow
The complete application follows this workflow:
        USER
          |
          v
     Push Button
          |
          v
     ESP32 Controller
          |
          v
     Feeding Function
          |
     +----+----+
     |    |    |
     v    v    v
    LED Buzzer Servo
                 |
                 v
          Food Dispensed
                 |
                 v
           Serial Message
               FEED
                 |
                 v
       camera_listener.py
                 |
                 v
          HTTP POST /feed
                 |
                 v
            Flask Server
                 |
                 v
           OpenCV Camera
                 |
          +------+------+
          |             |
          v             v
       Photograph    Video
          |          (15 sec)
          |             |
          +------+------+
                 |
                 v
             feeds.json
                 |
                 v
           GET /feeds
                 |
                 v
             Dashboard
6. ESP32 Implementation
File: main.py
The ESP32 program handles the input and output operations.
Input Handling
A push button is connected to GPIO 4.
The program continuously checks the button state. It uses a debounce mechanism of 30 milliseconds to avoid detecting multiple presses caused by electrical fluctuations.
When a valid button press is detected, the feed() function is executed.
Output Handling
The output components are:
	●	LED connected to GPIO 18.
	●	Buzzer connected to GPIO 23.
	●	Servo motor connected to GPIO 13.
Feeding Sequence
The feed() function performs the following steps:
	1.	Turns on the LED.
	2.	Activates the buzzer for one second.
	3.	Moves the servo to 90 degrees to open the food gate.
	4.	Waits two seconds to allow food to fall.
	5.	Returns the servo to zero degrees to close the gate.
	6.	Turns off the LED.
	7.	Prints FEED to notify the laptop.
The serial notification is sent after the feeding operation is completed.
7. Serial Communication and Camera Listener
File: camera_listener.py
The camera listener runs on the laptop.
It uses PySerial to connect to the Wokwi serial bridge.
The configured serial connection is:
SERIAL_URL = "rfc2217://localhost:4000"
The camera endpoint is:
CAMERA_URL = "http://127.0.0.1:5000/feed"
The program continuously reads incoming serial messages.
When it receives FEED, it sends a POST request to the Flask server using the Requests library.
This connects the ESP32 feeding operation with the laptop camera system.
8. Backend API
File: server.py
The Flask backend provides two main API endpoints.
POST /feed
This endpoint initiates the camera capture workflow.
Example:
curl -X POST http://127.0.0.1:5000/feed
On successful execution:
	●	The camera is opened.
	●	A photograph is captured and saved.
	●	Video recording starts in a separate thread.
	●	A timestamped feeding entry is saved.
	●	A JSON response is returned.
Example response:
{
  "message": "Feeding recorded",
  "time": "2026-12-03 10:00:00",
  "photo": "photos/feed_example.jpg",
  "video": "videos/feed_example.mp4"
}
GET /feeds
This endpoint retrieves all stored feeding records.
Example:
curl http://127.0.0.1:5000/feeds
The response contains the available feeding history in JSON format.
Error Handling
The backend handles different error situations:
|Situation                       |HTTP Status| |--------------------------------|-----------| |Successful feeding capture      |200        | |Camera unavailable              |500        | |Frame capture failure           |500        | |Another request during recording|409        | |Photo save failure              |500        |
9. Camera and Media Storage
The camera system uses OpenCV to capture and process images and videos.
The generated media is stored locally.
Project/
|
├── photos/
|   └── feed_YYYY-MM-DD_HH-MM-SS.jpg
|
├── videos/
|   └── feed_YYYY-MM-DD_HH-MM-SS.mp4
|
└── feeds.json
Each feeding entry contains:
	●	Date and time.
	●	Photograph path.
	●	Video path.
The video recording runs in a separate background thread so that the Flask server can respond without waiting for the entire recording to finish.
10. Dashboard and Feeding History
File: dashboard_charvi.py
The dashboard uses Tkinter to provide a graphical interface.
It periodically communicates with the backend through the GET /feeds endpoint.
Dashboard Information
	●	Connection status.
	●	Total recorded feedings.
	●	Last feeding timestamp.
	●	Feeding history table.
	●	Photograph and video references.
Opening Media
Users can select a feeding record and use:
	●	Open photo
	●	Open video
The application opens the corresponding saved media file.
The dashboard provides an overview of feeding activity and makes previous feeding records accessible.
11. Integration Testing
File: test_integration.py
The project includes an automated integration test suite using Python’s unittest framework.
The tests verify the Flask backend and its interaction with the feeding-history storage.
A FakeCamera class is used to simulate different camera conditions without requiring a physical webcam.
Test Cases
|Test Case                 |Purpose                                                           | |--------------------------|------------------------------------------------------------------| |Successful feeding request|Verifies photo capture, video initiation and history creation.    | |Camera unavailable        |Checks the backend response when the camera cannot open.          | |Frame capture failure     |Checks error handling when a camera frame cannot be captured.     | |Second feeding request    |Ensures another request is rejected during active video recording.| |Empty feeding history     |Verifies that an empty history returns an empty list.             | |Saved feeding history     |Checks that previously stored feeding entries can be retrieved.   |
Running Integration Tests
python3 -m unittest -v test_integration.py
Expected result:
Ran 6 tests

OK
The camera and video-recording thread are mocked during automated testing. The complete hardware and camera workflow must additionally be checked through manual Wokwi simulation.
12. Installation and Setup
Prerequisites
	●	Python 3.
	●	Visual Studio Code.
	●	Git.
	●	Wokwi environment.
	●	A working laptop webcam for real camera capture.
Step 1: Clone the repository
git clone https://github.com/aleesarizal/CML-automatic-pet-feeder.git
Step 2: Enter the project directory
cd CML-automatic-pet-feeder
Step 3: Install dependencies
python3 -m pip install -r requirements.txt
Step 4: Start the Wokwi simulation
Open the project in Wokwi and start the ESP32 simulation using the configured MicroPython firmware.
The wokwi.toml file configures the serial bridge on port 4000.
Step 5: Start the Flask backend
Open a terminal:
python3 server.py
The backend runs at:
http://127.0.0.1:5000
Step 6: Start the camera listener
Open a second terminal:
python3 camera_listener.py
This connects the laptop to the Wokwi serial bridge.
Step 7: Start the dashboard
Open a third terminal:
python3 dashboard_charvi.py
Step 8: Test the application
	1.	Confirm that the Wokwi simulation is running.
	2.	Confirm that the Flask backend is running.
	3.	Confirm that the serial listener is connected.
	4.	Open the dashboard.
	5.	Press the feeding button in the simulation.
	6.	Observe the LED, buzzer and servo operation.
	7.	Check the serial output for the FEED message.
	8.	Verify that the camera captures a photograph.
	9.	Wait approximately 15 seconds for the video to finish.
	10.	Check the feeding history in the dashboard.
13. Project File Structure
CML-automatic-pet-feeder/
|
├── main.py
|   └── ESP32 feeding logic and hardware control
|
├── server.py
|   └── Flask backend and camera operations
|
├── camera_listener.py
|   └── Serial communication and camera triggering
|
├── dashboard_charvi.py
|   └── Desktop feeding-history dashboard
|
├── test_integration.py
|   └── Automated integration tests
|
├── INTEGRATION_TESTING.md
|   └── Testing documentation
|
├── diagram.json
|   └── Wokwi hardware simulation diagram
|
├── wokwi.toml
|   └── Wokwi firmware and serial configuration
|
├── micropython.bin
|   └── MicroPython firmware
|
├── requirements.txt
|   └── Python dependencies
|
├── photos/
|   └── Captured photographs
|
├── videos/
|   └── Recorded videos
|
├── feeds.json
|   └── Feeding history
|
├── .gitignore
|   └── Git ignore configuration
|
└── README.md
    └── Project documentation
14. Limitations and Future Improvements
The current implementation provides a working feeding sequence, camera monitoring, feeding-history storage and a desktop dashboard.
Possible future improvements include:
	●	Automatic scheduled feeding.
	●	Food-level monitoring.
	●	Low-food notifications.
	●	Remote access to the dashboard.
	●	More detailed statistics and feeding trends.
	●	Improved persistent error and action logging.
	●	Cloud-based media storage.
	●	Mobile application integration.
These are proposed extensions and are not represented as implemented features.
15. Conclusion
The Automatic Pet Feeder demonstrates the integration of embedded systems, IoT communication, backend development, camera technology and graphical user interfaces.
The ESP32 controls the feeding mechanism, while serial communication connects the hardware simulation with the laptop application.
The Flask backend handles camera operations and feeding records, while the Tkinter dashboard provides access to feeding history and captured media.
Automated integration testing further verifies the backend’s behaviour under successful and unsuccessful conditions.
The project demonstrates how hardware, software and communication technologies can work together to create an automated pet-feeding and monitoring system.
16. Repository
GitHub: https://github.com/aleesarizal/CML-automatic-pet-feeder
Project: CML Group Examination Project – Automatic Pet Feeder
License: MIT