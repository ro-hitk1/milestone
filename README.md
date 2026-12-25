# 🌱 Milestone — No Pressure, Just Progress

**Every rep moves you forward.**

Milestone is a beginner-first social fitness application designed to make physical activity feel approachable, achievable, and encouraging.

Instead of focusing on intense workouts or competition, Milestone helps users build consistent habits through small activities, personal progress tracking, supportive social goals, and AI-powered guidance.

---

## 🎯 Problem Statement

Starting a fitness routine can feel intimidating, especially for beginners. Many fitness applications emphasize performance, difficult targets, and competition, which can discourage people who are just getting started.

Milestone addresses this problem by encouraging small, manageable actions and celebrating consistency rather than perfection.

## ✨ Key Features

- **Home Dashboard:** A central overview of activity, goals, and suggested next steps.
- **Beginner-Friendly Onboarding:** Set activity preferences, experience level, and weekly goals.
- **Today's Move:** Discover simple activities and record completed efforts.
- **My Circle:** Share progress and work toward collective activity goals.
- **My Progress:** Review personal activity and milestones.
- **AI Coach:** Get supportive, conversational fitness guidance and activity suggestions.
- **Profile Management:** Update personal preferences and application settings.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Streamlit | User interface |
| SQLite | Local data storage |
| Groq API | AI-powered coaching |
| HTML and CSS | Custom interface styling |
| Git and GitHub | Version control and project hosting |

## 🎨 Design Philosophy

Milestone uses a dark interface with lime-green accents to create a clean, focused experience.

Design principles:

- Beginner-first experience.
- Simple and understandable navigation.
- Encouraging language instead of pressure.
- Clear progress indicators.
- Responsive layouts.
- Consistent visual components.

**Tagline:** No pressure, just progress.

## 📁 Project Structure

```text
Milestone/
│
├── .streamlit/
├── ai/
│   ├── groq_client.py
│   ├── prompt_templates.py
│   ├── response_validator.py
│   ├── fallback_responses.py
│   ├── activity_recommender.py
│   ├── beginner_plan_generator.py
│   ├── comeback_support.py
│   └── ai_coach.py
│
├── assets/
├── components/
├── config/
├── database/
├── docs/
├── pages/
│   ├── 01_Home.py
│   ├── 02_Onboarding.py
│   ├── 03_Todays_Move.py
│   ├── 04_My_Circle.py
│   ├── 05_My_Progress.py
│   ├── 06_AI_Coach.py
│   └── 07_Profile.py
│
├── services/
├── styles/
├── submission/
├── tests/
│
├── .env.example
├── .gitignore
├── app.py
├── requirements.txt
├── README.md
└── LICENSE
```

## 🚀 Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Milestone
```

Replace `YOUR_GITHUB_REPOSITORY_URL` with your actual GitHub repository URL.

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file using `.env.example` as a reference.

Add your Groq API credentials using the environment variable names specified in the example configuration.

**Important:** Never commit `.env` or expose API keys in source code, screenshots, or public repositories.

### 5. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🤖 AI Integration

Milestone uses a Groq-hosted language model to provide conversational coaching and beginner-friendly activity guidance.

AI functionality includes:

- Conversational fitness support.
- Beginner-friendly activity recommendations.
- Simple workout plan generation.
- Encouragement for users returning after a break.
- Response validation and fallback handling.
- Context-aware conversational follow-ups during an active session.

AI responses are intended to provide general wellness and activity guidance. They are not a substitute for professional medical advice, diagnosis, or treatment.

## 🔐 Privacy and Data

- Application data is stored using SQLite.
- API credentials are managed through environment configuration.
- AI conversation history is controlled through an opt-in preference.
- Disabling AI history clears stored AI conversation history.
- Demo content should not be interpreted as real user activity.
- Users should avoid entering sensitive personal or medical information.

## 🧪 Testing

The project includes tests for core application functionality, including:

- Activity management.
- AI Coach functionality.
- Social circle services.
- Recommendation and supporting logic.

Run the test suite using:

```bash
python -m unittest discover -s tests -v
```

## ⚠️ Current Limitations

- Some dashboard information is demonstration content rather than live user-specific statistics.
- AI responses depend on API availability and configured credentials.
- The application provides general fitness guidance, not personalized medical advice.
- Local SQLite storage is intended for the current application setup and is not a substitute for a production multi-user database.
- AI conversation memory is session-based unless explicitly supported by the application's stored history functionality.

## 🔮 Future Improvements

Milestone aims to grow into a more personalized, engaging, and accessible fitness companion. Future development will focus on:

- **Smarter Activity Insights:** Introduce detailed activity analytics, consistency trends, and meaningful progress summaries to help users understand their growth over time.
- **Stronger Social Connections:** Expand My Circle with friend interactions, shared challenges, group milestones, and community encouragement.
- **Personalized Fitness Journeys:** Offer more beginner-friendly activity plans that adapt to individual preferences, experience levels, available time, and personal goals.
- **Visual Progress Tracking:** Develop interactive dashboards, achievement milestones, and progress visualizations that make even small improvements visible.
- **Scalable and Reliable Infrastructure:** Strengthen data management, security, performance, and deployment to support a wider user base.
- **Inclusive User Experience:** Improve accessibility, mobile responsiveness, and ease of navigation so that more people can participate comfortably.

## 💡 Our Vision

We believe fitness should be an encouraging journey, not an intimidating challenge.

Milestone is built on the idea that meaningful progress begins with small, achievable actions. You do not need a perfect routine, expensive equipment, or extraordinary motivation to get started. You simply need a starting point that feels right for you.

A short walk, a few minutes of stretching, or showing up again after a break — every effort is worth recognizing.

Our goal is to make fitness feel less like a competition and more like a supportive journey, where personal growth matters more than comparison and consistency matters more than perfection.

**Because progress isn't measured by how far ahead you are of others, but by how far you've come yourself.**

### 🌱 Milestone — No Pressure, Just Progress.

*Every rep moves you forward.*

---

**Milestone — No Pressure, Just Progress.**
