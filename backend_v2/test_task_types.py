from app.services.task_intelligence import classify_task_type

tasks = [
    "Confirm your participation in the placement drive",
    "Update your resume and upload the latest version",
    "Prepare for the technical interview",
    "Attend the technical interview",
    "Submit your application before the deadline",
    "Review the eligibility criteria",
    "Log in to the placement portal"
]

for task in tasks:
    print(task, "->", classify_task_type(task))

additional_tasks = [
    "Upload your academic documents",
    "Download your hall ticket",
    "Reply to the recruiter",
    "Attend the online assessment",
    "Verify your application details",
    "Upload your updated resume"
]

print("\nADDITIONAL TESTS")

for task in additional_tasks:
    print(task, "->", classify_task_type(task))