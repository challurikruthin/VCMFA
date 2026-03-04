# 🔐 Visual Cryptography-Based Multi-Factor Authentication System (VC-MFA)

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-Web%20App-lightgrey?logo=flask)
![SQLite](https://img.shields.io/badge/Database-SQLite-blue?logo=sqlite)
![Security](https://img.shields.io/badge/Security-MFA-green?logo=shield)
![License](https://img.shields.io/badge/License-Academic-orange)

> A secure two-factor authentication system that uses **Visual Cryptography** to split a secret image into two shares — one stored on the server, one held by the user — so that login requires **both a password AND a physical share key image**.

---

## 📌 Table of Contents

- [About the Project](#about-the-project)
- [How It Works](#how-it-works)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Installation & Setup](#installation--setup)
- [Usage](#usage)
- [Security Analysis](#security-analysis)
- [Screenshots](#screenshots)
- [Team](#team)

---

## 📖 About the Project

Traditional password-based authentication is vulnerable to phishing, brute force, and credential theft. This project implements a **Multi-Factor Authentication (MFA)** system using **Visual Cryptography (VC)** — a cryptographic technique where a secret image is split into two random-looking shares that individually reveal **nothing**, but together reconstruct the secret.

### The Core Idea

```
Secret Image  →  VC Algorithm  →  Share 1 (Server) + Share 2 (User)

Login:
  Factor 1 → Password         ✅
  Factor 2 → Share Key Image  ✅
  Both correct → ACCESS GRANTED 🎉
```

Neither share alone reveals any information — this is called **information-theoretic security**.

---

## ⚙️ How It Works

### Registration
1. User creates an account with username + password
2. System generates a **unique secret image** for the user
3. VC algorithm splits it into **Share 1** (saved on server) and **Share 2** (downloaded by user)
4. SHA-256 hash of Share 2 is stored in the database

### Login (2 Steps)
1. **Step 1** → Enter username + password (knowledge factor)
2. **Step 2** → Upload your Share 2 image (possession factor)
3. System hashes the uploaded image and compares to stored hash
4. ✅ Both match → Login successful | ❌ Mismatch → Attempt recorded

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔐 Two-Factor Authentication | Password + Visual Share Key |
| 🖼️ Visual Cryptography | (2,2) VC Scheme — no pixel expansion |
| 🔒 SHA-256 Hashing | Passwords and share keys — never stored in plaintext |
| 🚫 Account Lockout | Auto-lock after 3 failed share attempts |
| 📋 Login History | Full audit trail with timestamps |
| 📊 Share Reconstruction | Dashboard shows Share 1 + Share 2 → Secret |
| 🧪 VC Demo Page | Interactive live demonstration of the algorithm |
| ⚔️ Attack Simulation | 4 attack scenarios simulated and blocked |

---

## 🛠️ Tech Stack

- **Backend** — Python 3.11, Flask
- **Database** — SQLite
- **Image Processing** — NumPy, Pillow (PIL)
- **Cryptography** — hashlib (SHA-256)
- **Frontend** — HTML5, CSS3, JavaScript (ES6)

---

## 📁 Project Structure

```
VCMFA/
├── app.py                  # Main Flask application (all routes)
├── vc_algorithm.py         # Visual Cryptography core algorithm
├── database.py             # SQLite database management
├── users.db                # SQLite database (auto-created on first run)
│
├── templates/
│   ├── index.html          # Home page
│   ├── register.html       # Registration page
│   ├── login.html          # Login Step 1 — password
│   ├── verify.html         # Login Step 2 — share key upload
│   ├── download_share.html # Share key download page
│   ├── dashboard.html      # Secure dashboard
│   ├── demo.html           # Interactive VC demo
│   └── attack.html         # Attack simulation page
│
├── shares/                 # Server-side Share 1 storage (auto-created)
├── uploads/                # Temporary upload directory (auto-created)
└── README.md
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.11 or above
- pip

### Step 1 — Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/VC-MFA.git
cd VC-MFA
```

### Step 2 — Install Dependencies
```bash
pip install flask pillow numpy
```

### Step 3 — Run the Application
```bash
python app.py
```

### Step 4 — Open in Browser
```
http://127.0.0.1:5000
```

> ⚠️ The `users.db`, `shares/`, and `uploads/` are created automatically on first run.

---

## 📋 Usage

### Register a New Account
1. Go to `http://127.0.0.1:5000`
2. Click **Get Started** → Register
3. Enter username (min 3 chars) and password (min 6 chars)
4. **Download your Share Key image** — save it safely!

### Login
1. Go to Login page
2. **Step 1** — Enter username + password
3. **Step 2** — Upload your Share Key image
4. Access your secure dashboard

> ⚠️ **Important:** Keep your Share Key image safe. If you lose it, you cannot log in!

---

## 🔒 Security Analysis

| Attack Scenario | Defense | Result |
|---|---|---|
| Password-only attack | Share key required as Factor 2 | ✅ BLOCKED |
| Stolen share key | Password required as Factor 1 | ✅ BLOCKED |
| Wrong/fake share upload | SHA-256 hash mismatch | ✅ BLOCKED |
| Brute force (3 tries) | Account auto-locked | ✅ BLOCKED |

**Detection Rate: 100%** across all tested attack vectors.

The SHA-256 hash comparison provides mathematical security — probability of a random share matching = **2^-256 ≈ 8.6 × 10^-78**.

---

## 🖥️ Screenshots

> Register → Download Share → Login (Step 1) → Verify (Step 2) → Dashboard

| Page | Description |
|---|---|
| 🏠 Home | Animated landing page with project overview |
| 📝 Register | Account creation with automatic share generation |
| 🔑 Login | Step 1 — password verification |
| 📤 Verify | Step 2 — share key image upload |
| 🛡️ Dashboard | Shows both shares + reconstructed secret image |
| 🧪 Demo | Interactive live VC algorithm demonstration |
| ⚔️ Attack | Real-time attack simulation with terminal output |

---

## 👨‍💻 Team

| Name | Roll Number |
|---|---|
| G. Rajesh | 23WU0103015 |
| CH. Kruthin | 23WU0103008 |
| D.S. Karthikeya | 23WU0103011 |
| J. Rishi Rithvik | 23WU0103028 |

**Institution:** Woxsen University, School of Technology
**Department:** Computer Science Engineering (BIC)
**Academic Year:** 2024 – 2025

---

## 📚 References

1. Naor, M., & Shamir, A. (1994). *Visual cryptography*. EUROCRYPT, Springer.
2. NIST SP 800-63B (2020). *Digital Identity Guidelines: Authentication*. NIST.
3. Jover, R.P. (2020). *Security analysis of SMS as a second factor*. Communications of the ACM.

---

> 💡 **Note:** This project is built for academic purposes as a B.Tech final year project at Woxsen University.
