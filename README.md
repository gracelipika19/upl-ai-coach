# 🏏 UPL AI Coach

### AI-Powered Decision Intelligence System for Cricket Prediction Games

---

## 🚀 Overview

UPL AI Coach is a smart decision-support system designed to help users maximize their performance in cricket prediction platforms like the Unstop Prediction League (UPL).

Instead of relying on intuition or outdated player reputation, this system uses **data-driven scoring, recent form analysis, and strategy optimization** to recommend the best possible answers.

---

## ❗ Problem Statement

Cricket prediction platforms require users to answer multiple questions daily (match winner, top scorer, etc.).

However:

* Users rely on guesswork or bias
* Player reputation is often misleading
* Real-time form is ignored
* Maintaining streaks is difficult

👉 There is no system that helps users **optimize decisions intelligently under uncertainty**.

---

## 💡 Solution

UPL AI Coach transforms prediction into a **decision optimization problem**.

It:

* Evaluates all options (MCQ-based reasoning)
* Uses recent player form instead of historical averages
* Provides strategy recommendations (Safe / Balanced / Risky)
* Ensures reliable outputs even without external APIs

---

## ✨ Key Features

### 🧠 MCQ-Based Prediction Engine

* Scores all given options instead of guessing
* Improves accuracy significantly

### 📊 Form-Based Player Analysis

* Uses last 5 matches to determine performance
* Penalizes out-of-form players

### 🎯 Strategy Engine

* Classifies predictions into:

  * SAFE
  * BALANCED
  * RISKY
* Helps maximize expected points

### ⚡ Smart UI (Streamlit)

* Dropdown-based team & player selection
* Auto-filled inputs for faster decisions

### 🔄 Hybrid Data System

* API + Cache + Local fallback
* Ensures system reliability

### 🤖 Explainable AI (Optional)

* Provides reasoning for predictions
* Falls back to local explanations if API fails

---

## 🧩 Project Structure

```
upl_ai_coach/
│
├── app.py              # Streamlit UI
├── predictor.py        # Core scoring logic
├── strategy.py         # Strategy recommendation engine
├── agents.py           # AI explanations + fallback logic
├── simulator.py        # What-if simulation
├── tracker.py          # User performance tracking
├── api_client.py       # API integration (with fallback)
├── data/               # Cached player data
├── requirements.txt
```

---

## ⚙️ How It Works

1. User selects match / players
2. System evaluates each option
3. Scores based on:

   * Recent form
   * Consistency
   * Match context
4. Selects best option
5. Generates confidence + strategy

---

## 🖥️ Run Locally

```bash
git clone https://github.com/YOUR_USERNAME/upl-ai-coach.git
cd upl-ai-coach
pip install -r requirements.txt
streamlit run app.py
```

---

## 🔐 Environment Variables (Optional)

If using AI explanations:

```
GEMINI_API_KEY=your_key_here
```

---

## 📸 Demo

👉 (Add your demo video link here)

---

## 🌐 Live App

👉 (Add Streamlit deployment link if available)

---

## 📊 Future Improvements

* Real-time playing XI integration
* Advanced ML models (XGBoost / SHAP)
* OCR accuracy improvements
* Leaderboard-aware strategy optimization

---

## 🏆 Why This Project Stands Out

* Not just prediction → **decision optimization**
* Combines AI + strategy + UX
* Works even without external APIs
* Designed for real-world usability

---

## 👩‍💻 Author

**Grace Lipika Sakilay**

---

## ⭐ Acknowledgements

* Streamlit
* Cricket Data APIs
* Open-source community

---
