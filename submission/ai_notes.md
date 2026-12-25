# Milestone — AI Development Notes

## 1. AI Tools Used

- **ChatGPT:** Used as a development assistant for architecture planning, Python and Streamlit implementation guidance, debugging, code reviews, test design, and documentation.
- **Groq API:** Used to power the AI Coach feature in Milestone.
- **Visual Studio Code:** Used to edit, organize, and maintain the project code.
- **Python and Streamlit:** Used to build and run the application.

## 2. Key Prompts and AI Assistance

I used prompts focused on building a beginner-friendly social fitness application.

Examples:

- "Help me design a beginner-first social fitness app with a simple, welcoming interface."
- "Create a modular Streamlit application structure using Python."
- "Help implement user onboarding, activity tracking, progress dashboards, and social circles."
- "Review this service file and identify issues in its integration with the database."
- "Help implement activity recommendations based on user preferences and recent activity history."
- "Create unit tests for the recommendation service."
- "Review the project documentation for accuracy and completeness."

AI assistance was used to explain implementation choices, generate and review code, identify potential bugs, and improve project documentation.

## 3. What I Fixed and Verified Myself

During development, I reviewed generated code, ran the application, and checked test results rather than relying only on AI-generated suggestions.

Examples of issues addressed:

- Corrected Streamlit HTML rendering issues where multiline HTML was displayed as text instead of being rendered.
- Corrected a navigation path that pointed to the wrong progress page filename.
- Reviewed the recommendation service and identified that its original scoring used onboarding preferences but did not use completed activity history.
- Added recent-activity ranking penalties so repeated activities remain available but other activities can receive higher priority.
- Ran unit tests for activity, AI Coach, circle, and recommendation functionality.
- Identified an incorrect test assertion when a recommendation test expected the opposite ranking order.

## 4. Responsible AI Use

- AI-generated code was reviewed and tested before being treated as complete.
- Groq API credentials are stored in environment configuration rather than hardcoded in source files.
- Fictional demo data is used for demonstration purposes.
- The AI Coach is intended for general activity encouragement, not medical diagnosis or treatment.
- Recommendations are rule-based and use saved preferences and recent activity history; they are not medical or health assessments.

## 5. My Contribution

I directed the development process, defined the project requirements and user experience, integrated the application components, reviewed code changes, ran tests, and investigated implementation issues.

AI acted as a development assistant. Decisions about the application's behaviour, review of changes, and verification of results remained part of my development process.

---

**Project:** Milestone  
**Tagline:** No pressure, just progress.