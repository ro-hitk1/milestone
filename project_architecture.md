# Milestone — Complete Project Architecture

**Tagline:** No pressure, just progress.  
**Project Type:** Beginner-first social fitness application  
**Technology:** Python, Streamlit, SQLite, Groq API

---

## 1. Architecture Overview

Milestone follows a modular, layered application architecture. The application separates its user interface, reusable components, business logic, database operations, and AI functionality.

The main architectural layers are:

1. **Presentation Layer** — Streamlit pages and reusable UI components.
2. **Application and Business Logic Layer** — Services that manage users, activities, progress, circles, and recommendations.
3. **AI Layer** — Groq-powered coaching, activity recommendations, plan generation, response validation, and fallback responses.
4. **Data Layer** — SQLite database, schema, models, repositories, and migrations.
5. **Configuration and Styling Layer** — Application settings, constants, theme, and responsive styling.

### High-level architecture

```text
                     USER
                      |
                      v
              STREAMLIT APPLICATION
                      |
                      v
              PRESENTATION LAYER
             +--------------------+
             | Streamlit Pages    |
             | Reusable Components|
             | Navigation         |
             +--------------------+
                      |
                      v
             BUSINESS LOGIC LAYER
             +--------------------+
             | User Service       |
             | Activity Service   |
             | Progress Service   |
             | Circle Service     |
             | Notification Svc  |
             | Recommendation Svc |
             +--------------------+
                 |           |
                 v           v
             DATA LAYER    AI LAYER
             +---------+  +-------------------+
             | SQLite  |  | AI Coach          |
             | Models  |  | Groq Client       |
             | Schema  |  | Prompt Templates  |
             | Repos   |  | Response Validator|
             | Seed    |  | Fallback Responses|
             | Migrate |  | Plan Generator    |
             +---------+  | Activity Recomm.  |
                          | Comeback Support  |
                          +-------------------+
                                |
                                v
                            GROQ API
```

---

## 2. Complete Project Directory Structure

```text
Milestone/
│
├── .streamlit/
│   └── config.toml
│
├── ai/
│   ├── __init__.py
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
│   └── Application images and static assets
│
├── components/
│   ├── __init__.py
│   ├── header.py
│   ├── navigation.py
│   ├── activity_card.py
│   ├── progress_card.py
│   ├── streak_card.py
│   ├── circle_card.py
│   ├── weekly_goal.py
│   ├── encouragement.py
│   ├── empty_states.py
│   ├── confirmation_dialog.py
│   └── responsive_layout.py
│
├── config/
│   ├── __init__.py
│   ├── constants.py
│   └── settings.py
│
├── database/
│   ├── __init__.py
│   ├── connection.py
│   ├── schema.py
│   ├── models.py
│   ├── repositories.py
│   ├── seed_data.py
│   └── migrations.py
│
├── docs/
│   └── project_architecture.md
│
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
│   ├── __init__.py
│   ├── user_service.py
│   ├── activity_service.py
│   ├── progress_service.py
│   ├── circle_service.py
│   ├── recommendation_service.py
│   └── notification_service.py
│
├── styles/
│   ├── __init__.py
│   ├── theme.py
│   ├── global_styles.py
│   ├── component_styles.py
│   └── responsive.py
│
├── submission/
│   └── Project submission documents
│
├── tests/
│   ├── test_activities.py
│   ├── test_ai_coach.py
│   └── test_circle.py
│
├── .env
├── .env.example
├── .gitignore
├── app.py
├── LICENSE
├── milestone.db
├── README.md
├── requirements.txt
└── test_ai_coach_live.py
```

---

## 3. Application Entry Point

### `app.py`

The main Streamlit application entry point.

Responsibilities:

- Starts the application.
- Displays the main dashboard.
- Provides access to the application's primary sections.
- Presents dashboard information and navigation links.

The application uses Streamlit's multipage navigation structure to connect the individual pages.

---

## 4. Presentation Layer

The presentation layer contains the pages users interact with.

### Pages

| File | Responsibility |
|---|---|
| `01_Home.py` | Main dashboard, activity overview, and navigation |
| `02_Onboarding.py` | New user setup and preference collection |
| `03_Todays_Move.py` | Daily activity discovery and activity interaction |
| `04_My_Circle.py` | Social fitness circle and community activity |
| `05_My_Progress.py` | Progress tracking and activity summaries |
| `06_AI_Coach.py` | AI-powered fitness guidance and conversation |
| `07_Profile.py` | Profile information and preference management |

Each page is responsible for presenting its feature and interacting with the appropriate service modules.

### Reusable Components

The `components/` directory contains reusable interface elements.

| Component | Responsibility |
|---|---|
| `header.py` | Shared page headers |
| `navigation.py` | Application navigation |
| `activity_card.py` | Activity information cards |
| `progress_card.py` | Progress summaries |
| `streak_card.py` | Activity streak display |
| `circle_card.py` | Social circle information |
| `weekly_goal.py` | Weekly activity goal display |
| `encouragement.py` | Encouraging messages |
| `empty_states.py` | Empty and no-data states |
| `confirmation_dialog.py` | Confirmation interactions |
| `responsive_layout.py` | Responsive layout helpers |

Using reusable components helps maintain consistent design and reduces repeated UI code.

---

## 5. Business Logic Layer

The `services/` directory contains the application's core business operations.

Pages should use these services rather than independently implementing database operations.

| Service | Responsibility |
|---|---|
| `user_service.py` | User creation, profile updates, settings, and preferences |
| `activity_service.py` | Activity-related operations |
| `progress_service.py` | Progress tracking and activity summaries |
| `circle_service.py` | Social circle operations |
| `recommendation_service.py` | Activity recommendation logic |
| `notification_service.py` | Notification-related operations |

### Example: User Onboarding Flow

1. The user opens the onboarding page.
2. The page collects profile information and preferences.
3. The page calls `UserService`.
4. The service validates and processes the information.
5. The repository layer handles database operations.
6. The application stores the user's ID in Streamlit session state.
7. The user can continue to the dashboard.

This separation keeps UI code and business logic easier to maintain and test.

---

## 6. Database Layer

Milestone uses SQLite for local application data storage.

The `database/` directory separates database responsibilities into individual modules.

| File | Responsibility |
|---|---|
| `connection.py` | Database connection management |
| `schema.py` | Database table definitions |
| `models.py` | Data models represented using Python dataclasses |
| `repositories.py` | Database query and persistence operations |
| `seed_data.py` | Fictional demonstration data |
| `migrations.py` | Database schema migration support |

### Database Design

The schema defines 11 application tables.

The database layer provides structured storage for application data, including user information, preferences, activities, progress, and other application features.

### Database Interaction Flow

```text
Streamlit Page
      |
      v
Service Module
      |
      v
Repository Module
      |
      v
SQLite Connection
      |
      v
Milestone Database
```

The repository layer separates SQL operations from the business logic layer.

---

## 7. AI Architecture

The `ai/` directory contains the application's AI functionality.

Milestone uses the Groq API to provide AI-powered coaching and fitness-related assistance.

### AI Modules

| File | Responsibility |
|---|---|
| `groq_client.py` | Communication with the Groq API |
| `prompt_templates.py` | Structured prompts and AI instructions |
| `response_validator.py` | Checks AI responses against defined validation rules |
| `fallback_responses.py` | Provides predefined responses when AI functionality is unavailable or unsuitable |
| `activity_recommender.py` | Recommends activities based on user preferences |
| `beginner_plan_generator.py` | Generates beginner-oriented activity plans |
| `comeback_support.py` | Provides supportive messages for users returning after a break |
| `ai_coach.py` | Coordinates AI coaching requests, conversation context, and response handling |

### AI Request Flow

```text
User Message
     |
     v
AI Coach Page
     |
     v
AI Coach Module
     |
     v
Prompt Templates
     |
     v
Conversation Context
     |
     v
Groq Client
     |
     v
Groq API
     |
     v
Response Validator
     |
     +----------------------+
     |                      |
     v                      v
 Valid Response       Fallback Response
     |                      |
     +----------+-----------+
                |
                v
          User Interface
```

### AI Features

- Conversational AI coaching.
- Beginner-friendly activity suggestions.
- Personalized activity planning.
- Encouragement for returning to exercise.
- Contextual follow-up conversations.
- Response validation and fallback handling.

### Conversation Context

The AI Coach page maintains conversation context using Streamlit session state.

Conversation history is passed to the AI coach when generating follow-up responses. This provides contextual continuity during the active session.

This session-based conversation context should not be confused with permanent conversation storage.

---

## 8. Configuration and Styling

### Configuration

The `config/` directory centralizes application configuration.

| File | Responsibility |
|---|---|
| `constants.py` | Shared application constants |
| `settings.py` | Application settings and configuration access |

Sensitive configuration values, including API credentials, should be supplied through environment variables or supported Streamlit secrets rather than committed to source control.

### Styling

The `styles/` directory manages the application's visual presentation.

| File | Responsibility |
|---|---|
| `theme.py` | Core visual theme |
| `global_styles.py` | Global application styling |
| `component_styles.py` | Reusable component styling |
| `responsive.py` | Responsive styling helpers |

The visual design follows a dark interface with lime-green accents, rounded cards, readable typography, and a beginner-friendly experience.

---

## 9. Main User Flows

### A. New User Flow

```text
Open Application
       |
       v
Onboarding
       |
       v
Enter Profile Details
       |
       v
Choose Activity Preferences
       |
       v
Save User Information
       |
       v
Home Dashboard
```

### B. Daily Activity Flow

```text
Home Dashboard
       |
       v
Today's Move
       |
       v
Explore Activities
       |
       v
Select an Activity
       |
       v
Activity Interaction
       |
       v
Progress Information
```

### C. AI Coaching Flow

```text
AI Coach Page
       |
       v
Enter a Question
       |
       v
Build Prompt and Context
       |
       v
Request Groq Response
       |
       v
Validate Response
       |
       v
Display Response
```

### D. Social Circle Flow

```text
My Circle
    |
    v
Circle Service
    |
    v
Retrieve Circle Information
    |
    v
Display Social Activity
```

### E. Profile Management Flow

```text
Profile Page
     |
     v
Load Current User
     |
     v
Edit Profile or Preferences
     |
     v
User Service
     |
     v
Save Changes
     |
     v
Refresh Profile
```

---

## 10. Testing Architecture

The `tests/` directory contains automated tests for important application functionality.

| Test File | Testing Focus |
|---|---|
| `test_activities.py` | Activity-related functionality |
| `test_ai_coach.py` | AI coaching logic |
| `test_circle.py` | Circle service functionality |

The project also includes `test_ai_coach_live.py` for live AI integration testing.

Testing should cover:

- Input validation.
- Service-layer behavior.
- Activity and circle operations.
- AI response handling.
- Fallback behavior.
- Error handling.
- Integration between application modules.

A successful unit test does not automatically establish that the entire Streamlit application works correctly. End-to-end integration and manual UI checks are also important.

---

## 11. Security and Privacy Architecture

Milestone follows several basic security and privacy practices:

- API credentials are stored outside the source code.
- `.env.example` provides a configuration template without real credentials.
- `.gitignore` should exclude `.env` and other sensitive local files.
- Fictional data is used for demonstration purposes.
- AI conversation history storage is opt-in.
- Disabling stored AI history triggers deletion through the user service.
- AI responses are checked using