from app.services.ai_service import recover_missing_attendance_actions
from app.services.ai_service import analyze_email

test_cases = [
    {
        "sender": "placements@example.com",
        "subject": "Congratulations! You're Eligible for Nvidia Placement Drive",
        "body": """
        Congratulations! You are eligible for the Nvidia Placement Drive.
        Please confirm your participation and log in to the placement portal.
        """
    },
    {
        "sender": "recruitment@example.com",
        "subject": "MIDHANI Manager and Operative Trainee Job Notification",
        "body": """
        Applications are invited for various positions at MIDHANI.
        Review the eligibility criteria and submit your application
        before the specified deadline.
        """
    },
    {
        "sender": "placements@example.com",
        "subject": "Nvidia Campus Placement Drive - Next Steps",
        "body": """
        Congratulations! You have been shortlisted for the Nvidia Campus Placement Drive.

        Please complete the following activities:
        1. Confirm your participation in the placement drive.
        2. Update your resume and upload the latest version to the placement portal.
        3. Prepare for the technical interview.
        4. Attend the technical interview as per the scheduled invitation.

        Make sure all activities are completed before proceeding.
        """
    },
    {
    "sender": "hr@example.com",
    "subject": "Technical Interview Invitation - Google",
    "body": """
    Congratulations! You have been shortlisted for the Google recruitment process.

    Your technical interview has been scheduled.
    Please prepare for the interview and attend the interview
    as per the invitation.

    We look forward to meeting you.
    """
},
{
    "sender": "placements@example.com",
    "subject": "Microsoft Campus Placement - Final Round",
    "body": """
    You have been shortlisted for the Microsoft Campus Placement Drive.

    Please update your resume and upload it to the placement portal.
    Prepare for the final technical assessment.
    Attend the assessment according to the announced schedule.
    Confirm your participation before proceeding.
    """
},
{
    "sender": "careers@example.com",
    "subject": "Software Engineer Recruitment - Infosys",
    "body": """
    Infosys is inviting applications for Software Engineer positions.

    Review the eligibility criteria.
    Prepare your updated resume.
    Complete the online application form.
    Upload your academic documents.
    Submit the application before the deadline.
    """
}
]

for index, email in enumerate(test_cases, start=1):
    print(f"\n========== TEST {index} ==========")

    result = analyze_email(
        sender=email["sender"],
        subject=email["subject"],
        body=email["body"]
    )

    print("Category:", result["category"])
    print("Summary:", result["summary"])
    print("Action items:", result["action_items"])
    print("Context:", result["context"])
sample_body = """
1. Confirm your participation in the placement drive.
2. Update your resume and upload the latest version.
3. Prepare for the technical interview.
4. Attend the technical interview as per the scheduled invitation.
"""

sample_actions = [
    "Confirm your participation in the placement drive",
    "Update your resume and upload the latest version to the placement portal",
    "Prepare for the technical interview"
]

print("\n========== RECOVERY TEST ==========")

print(
    recover_missing_attendance_actions(
        body=sample_body,
        action_items=sample_actions
    )
)

from app.services.ai_service import remove_past_event_actions

recovered = recover_missing_attendance_actions(
    body=test_cases[2]["body"],
    action_items=[
        "Confirm your participation in the placement drive",
        "Update your resume and upload the latest version to the placement portal",
        "Prepare for the technical interview"
    ]
)

print("\n========== FILTER TEST ==========")
print("Before filter:", recovered)

filtered = remove_past_event_actions(recovered)

print("After filter:", filtered)