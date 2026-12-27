# Application

Application entry points and user-facing code live in this directory.

Run the initial dashboard from the repository root:

```bash
python -m streamlit run app/main.py
```

The dashboard provides both a direct applicant profile form and a guided
profile assistant chat. Both save the same ApplicantProfile model for the
current session. In chat, users can answer naturally, ask for an explanation,
or say “skip” when a detail is unknown.
