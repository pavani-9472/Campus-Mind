from backend.agents.exam_priority_agent import ExamPriorityAgent


cross_document_analysis = {
    "repeated_topics": [
        {
            "topic": "Operating System",
            "frequency": 5,
            "priority": "High",
            "reason": "Appears multiple times across short answer, descriptive, and repeated question sections."
        },
        {
            "topic": "Central Processing Unit (CPU)",
            "frequency": 3,
            "priority": "High",
            "reason": "Frequently tested in short answers and descriptive questions."
        },
        {
            "topic": "Computer System Components",
            "frequency": 3,
            "priority": "High",
            "reason": "Highlighted in multiple sections including important repeated questions."
        },
        {
            "topic": "Machine Learning Basics",
            "frequency": 3,
            "priority": "High",
            "reason": "Covered by multiple questions."
        },
        {
            "topic": "Computer Memory",
            "frequency": 2,
            "priority": "Medium",
            "reason": "Appears in definition and descriptive formats."
        },
        {
            "topic": "Neural Networks",
            "frequency": 2,
            "priority": "High",
            "reason": "Addressed by questions on architecture and deep learning."
        },
        {
            "topic": "Natural Language Processing",
            "frequency": 2,
            "priority": "High",
            "reason": "Featured through questions on NLP definitions and tasks."
        }
    ],

    "repeated_questions": [
        {
            "question": "Explain the components of a computer system with suitable examples.",
            "frequency": 2,
            "priority": "High",
            "reason": "Appears in multiple sections."
        },
        {
            "question": "Explain the role and functions of the CPU within a computer system.",
            "frequency": 2,
            "priority": "High",
            "reason": "Covered across descriptive and important sections."
        },
        {
            "question": "Explain the primary functions of an operating system.",
            "frequency": 2,
            "priority": "High",
            "reason": "Appears in multiple sections."
        }
    ],

    "important_subjects": [
        {
            "subject": "Computer Science Basics",
            "frequency": 1,
            "reason": "Contains multiple high-frequency topics."
        },
        {
            "subject": "Artificial Intelligence",
            "frequency": 1,
            "reason": "Contains AI, ML, neural networks and NLP topics."
        }
    ],

    "document_relationships": [
        {
            "document_1": "campus_mind_test_5_page.pdf",
            "document_2": "Campus_Mind_Previous_Question_Paper.pdf",
            "relationship": "Both are academic technology-related documents."
        }
    ]
}


print("\n========================================")
print("STEP 25C: EXAM PRIORITY ANALYSIS")
print("========================================")


agent = ExamPriorityAgent()

result = agent.run(
    cross_document_analysis
)


print("\nEXAM PRIORITY ANALYSIS SUCCESSFUL")

print("\nHIGH PRIORITY TOPICS:")
print(result.get("high_priority_topics", []))

print("\nMEDIUM PRIORITY TOPICS:")
print(result.get("medium_priority_topics", []))

print("\nHIGH PRIORITY QUESTIONS:")
print(result.get("high_priority_questions", []))

print("\nMEDIUM PRIORITY QUESTIONS:")
print(result.get("medium_priority_questions", []))

print("\nSTUDY RECOMMENDATION:")
print(result.get("study_recommendation", []))