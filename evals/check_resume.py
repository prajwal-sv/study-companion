from pypdf import PdfReader

# Open the resume and look at each page
reader = PdfReader("evals/docs/Prajwal_Wankhede_Resume_ATS.pdf")
for number, page in enumerate(reader.pages, start=1):
    text = " ".join((page.extract_text() or "").split())
    # Print which page contains each answer
    for phrase in ["22 crops", "28 stations", "SMOTE", "99.55%", "18 automated tests"]:
        if phrase in text:
            print("page", number, "has", phrase)