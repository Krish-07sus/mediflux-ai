# MediFlux AI: Clinical Liver Disease Diagnostic Engine

## 📌 Problem Statement
Liver diseases are a major global health challenge, often diagnosed too late due to a lack of accessible screening tools in rural areas. Manual interpretation of lab reports can be slow, and constant internet access for cloud-based AI is not always available in remote clinics.

## 💡 Solution Overview
**MediFlux AI** is an "Edge-ready" diagnostic tool designed to work with zero-internet dependency once deployed.
* **Data-Driven:** Trained on 500,000+ clinical records from the official **MIMIC-IV** ICU dataset.
* **Diagnostic Depth:** Moves beyond simple risk alerts to classify 6 specific conditions: Normal, Fatty Liver, Hepatitis, Alcoholic Liver Disease, Fibrosis, and Cirrhosis.
* **Advanced ML:** Uses an ensemble of Random Forest and Gradient Boosting with **Polynomial Features** to detect complex biological enzyme ratios.

## ⚙️ Setup Instructions
1. **Clone the Project:**
   `git clone https://github.com/YOUR_USERNAME/mediflux-ai.git`
2. **Install Dependencies:**
   `pip install -r requirements.txt`
3. **Initialize Database:**
   The app uses a local `database.db` to store user history securely.
4. **Launch Application:**
   `python3 app.py`
5. **Local Access:** Open `http://127.0.0.1:8080` in your browser.

## 🔗 Live Demo Link
**[https://ammonia-rocker-wired.ngrok-free.dev](https://ammonia-rocker-wired.ngrok-free.dev)**
*(Note: When using only the link .Please ensure you are conected to INTERNET.)*
