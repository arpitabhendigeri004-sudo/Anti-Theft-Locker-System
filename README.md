🔐 Anti-Theft Locker System

A hardware-free security simulation built with Python and Streamlit that demonstrates secure locker access, authentication, intrusion detection, event logging, and security monitoring.

🚀 Features
🔐 Administrator login
⌨️ Virtual password keypad
🔒 Locker lock/unlock simulation
🚨 Intrusion alarm after 3 failed attempts
🔄 Alarm reset and lockout protection
⏱️ Automatic locker locking
📊 Security dashboard
📈 Security analytics
📋 Persistent security event logs
🔎 Event filtering and searching
🗄️ SQLite database
🛡️ Security risk assessment
📥 CSV security report generation
🧠 System architecture visualization
⚙️ System settings and database management
💻 No physical hardware required
🛠️ Technologies Used
Python
Streamlit
SQLite
HTML/CSS
SHA-256
📂 Project Structure
Anti-Theft-Locker-System/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── locker_security.db

locker_security.db is generated automatically when the application runs and should not be uploaded to GitHub.

<img width="1533" height="788" alt="ss1" src="https://github.com/user-attachments/assets/7b4bdecd-cff4-4768-8850-8a864aa14d5e" />
<img width="1533" height="816" alt="ss2" src="https://github.com/user-attachments/assets/5924bb0d-7c74-4926-9802-25fafa683414" />
<img width="1533" height="816" alt="ss3" src="https://github.com/user-attachments/assets/f48a657f-7805-46fe-9fae-7da568a164ad" />
<img width="1533" height="820" alt="ss4" src="https://github.com/user-attachments/assets/b0baab00-7ba0-4174-ad8a-a14d14af1353" />
<img width="1533" height="820" alt="ss5" src="https://github.com/user-attachments/assets/d06175a6-3b69-4710-8e31-127a50893486" />
<img width="1533" height="820" alt="ss6" src="https://github.com/user-attachments/assets/d0dd1728-292d-4e7e-a2a4-b6f5bdfd2625" />
<img width="1533" height="820" alt="ss7" src="https://github.com/user-attachments/assets/495bcd53-24ff-4e25-9bb4-6ec2b9e04ccc" />

⚙️ Installation

Clone the repository:

git clone YOUR_GITHUB_REPOSITORY_URL

Open the project folder:

cd Anti-Theft-Locker-System

Install the required dependency:

pip install -r requirements.txt
▶️ Run the Application
streamlit run app.py

The application will open in your browser.

VS Code / Virtual Environment

If you are using the virtual environment created for this project:

.\.venv\Scripts\python.exe -m streamlit run app.py
🔑 Demo Credentials
Administrator Login
Username: admin
Password: admin123
Locker Password
1234
🔄 System Workflow
                 ADMIN LOGIN
                      │
                      ▼
               VIRTUAL KEYPAD
                      │
                      ▼
             PASSWORD AUTHENTICATION
                      │
              ┌───────┴───────┐
              │               │
           CORRECT           WRONG
              │               │
              ▼               ▼
        LOCKER UNLOCKED   ATTEMPT COUNTER
              │               │
              ▼               ▼
          AUTO LOCK      FAILED ATTEMPTS
                              │
                         ┌────┴────┐
                         │         │
                       < 3        ≥ 3
                         │         │
                         ▼         ▼
                       RETRY     ALARM
                                   │
                                   ▼
                                LOCKOUT
                                   │
                                   ▼
                           SQLITE DATABASE
                                   │
                         ┌─────────┴─────────┐
                         ▼                   ▼
                     ANALYTICS          EVENT LOGS
                         │                   │
                         └─────────┬─────────┘
                                   ▼
                            SECURITY REPORT
📊 Dashboard

The main dashboard provides real-time information about:

Locker status
Authentication attempts
Successful access
Failed access
Security score
Alarm status
Auto-lock countdown
Recent security events
📈 Security Analytics

The analytics section provides:

Successful authentication events
Failed authentication events
Alarm events
Event distribution
Authentication success rate
Security risk level
Security rating
📋 Event Logs

Every important security action is recorded in the SQLite database, including:

Administrator login
Administrator logout
Successful locker access
Failed locker access
Alarm activation
Alarm reset
Manual locking
Automatic locking

Logs can be searched and filtered by security level.

🗄️ Database

The application uses SQLite for persistent event storage.

The database is automatically created as:

locker_security.db

This allows security events to remain available even after restarting the application.

📥 Security Reports

Security events can be exported as a CSV file directly from the dashboard.

Example:

Timestamp,Event,Result,Level
2026-08-18 18:00:01,Locker Authentication,Access Granted,SUCCESS
2026-08-18 18:01:10,Locker Authentication,Access Denied,FAILED
2026-08-18 18:01:20,Security System,ALARM ACTIVATED,ALARM
🛡️ Security Logic

The system uses a three-attempt protection mechanism.

Correct Password
       ↓
Access Granted
       ↓
Locker Unlocked
       ↓
Automatic Lock

For incorrect passwords:

Wrong Password
      ↓
Attempt 1
      ↓
Attempt 2
      ↓
Attempt 3
      ↓
🚨 Alarm Activated
      ↓
🔒 Lockout

The administrator can reset the alarm through the control panel.

💻 Hardware-Free Simulation

This project demonstrates the logic of an embedded anti-theft locker without requiring physical components.

The software represents:

Physical System	Software Simulation
Keypad	Virtual keypad
Electronic lock	Locker status
Alarm circuit	Security alarm
Controller	Python application
Security log	SQLite database
Monitoring panel	Streamlit dashboard
🎯 Project Objectives
Demonstrate password-based access control
Simulate an electronic locker security system
Detect repeated unauthorized access attempts
Implement an intrusion alarm mechanism
Maintain persistent security logs
Analyze security events
Generate security reports
Provide an interactive monitoring dashboard

👩‍💻 Author

Arpita Bhendigeri
Electronics and Communication Engineering Student
