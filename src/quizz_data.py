from copy import deepcopy
from random import shuffle


def get_questions(topic: str, difficulty: str, amount: int) -> list[dict]:
    """
    Returns a list of local quizz questions.

    Right now, questions are hardcoded.
    Later, this function can be replaced with an LLM generator.

    Parameters:
    - topic: role or technology selected by the user.
    - difficulty: Basic, Intermediate, Advanced, or Mixed.
    - amount: number of questions requested by the user.
    """

    questions = [
        {
            "level": "Basic",
            "category": "Swift Basics",
            "question": "What is Swift mainly used for in iOS development?",
            "options": [
                "Building iOS, macOS, watchOS, and tvOS applications",
                "Creating database servers",
                "Designing hardware chips",
                "Managing cloud infrastructure only"
            ],
            "answer": "Building iOS, macOS, watchOS, and tvOS applications",
            "explanation": "Swift is Apple's modern programming language used to build applications across Apple platforms."
        },
        {
            "level": "Basic",
            "category": "UIKit",
            "question": "What is UIKit?",
            "options": [
                "A database framework",
                "A framework for building iOS user interfaces",
                "A package manager",
                "A testing framework"
            ],
            "answer": "A framework for building iOS user interfaces",
            "explanation": "UIKit is used to build and manage graphical user interfaces for iOS apps."
        },
        {
            "level": "Intermediate",
            "category": "Architecture",
            "question": "What problem does MVVM help solve?",
            "options": [
                "It removes the need for testing",
                "It separates UI logic from business and presentation logic",
                "It replaces Swift",
                "It automatically creates APIs"
            ],
            "answer": "It separates UI logic from business and presentation logic",
            "explanation": "MVVM helps separate responsibilities between the View and the ViewModel."
        },
        {
            "level": "Intermediate",
            "category": "Networking",
            "question": "What is URLSession commonly used for?",
            "options": [
                "Making network requests",
                "Creating animations",
                "Saving images to the asset catalog",
                "Managing app icons"
            ],
            "answer": "Making network requests",
            "explanation": "URLSession is Apple's native API for making HTTP requests."
        },
        {
            "level": "Advanced",
            "category": "Memory Management",
            "question": "What is a retain cycle in Swift?",
            "options": [
                "A loop that improves app performance",
                "A memory issue where objects keep strong references to each other",
                "A SwiftUI animation technique",
                "A type of unit test"
            ],
            "answer": "A memory issue where objects keep strong references to each other",
            "explanation": "A retain cycle happens when objects hold strong references to each other, preventing ARC from releasing them."
        },
        {
            "level": "Advanced",
            "category": "Memory Management",
            "question": "Why would you use weak self inside a closure?",
            "options": [
                "To make the closure run faster",
                "To avoid a potential retain cycle",
                "To force the app to reload",
                "To convert a class into a struct"
            ],
            "answer": "To avoid a potential retain cycle",
            "explanation": "Using weak self prevents the closure from strongly capturing the object."
        }
    ]

    if difficulty != "Mixed":
        questions = [
            question for question in questions
            if question["level"] == difficulty
        ]

    selected_questions = deepcopy(questions[:amount])

    for question in selected_questions:
        shuffle(question["options"])

    return selected_questions