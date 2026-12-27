# Application

Application entry points and user-facing code live in this directory.

Run the initial dashboard from the repository root:

```bash
python -m streamlit run app/main.py
```

The dashboard provides a direct applicant profile form and a guided profile
assistant chat. The form collects detailed evidence for the age, English,
employment, education, partner, study and nomination categories. The chat
collects a concise profile and asks for the English test name plus overall and
module scores in one friendly prompt. Both save the same ApplicantProfile
model for the current session. Unknown inputs remain visible as incomplete
categories instead of being silently counted as zero.

The result is a points estimate, not a visa eligibility decision, invitation
prediction or migration advice. English test evidence is subject to test-date,
test-centre and visa-specific requirements.
