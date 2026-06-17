import streamlit as st

from src.quizz_data import get_questions
from src.local_llm_quizz_generator import generate_questions_with_ollama
from src.job_description_processor import build_clean_interview_context


st.set_page_config(
    page_title="LLM Interview Trainer",
    page_icon="📓",
    layout="centered"
)


# Initializes the values that Streamlit needs to remember
# while the user interacts with the quizz.

def initialize_session_state() -> None:
    if "quizz_started" not in st.session_state:
        st.session_state.quizz_started = False

    if "questions" not in st.session_state:
        st.session_state.questions = []

    if "current_question_index" not in st.session_state:
        st.session_state.current_question_index = 0

    if "score" not in st.session_state:
        st.session_state.score = 0

    if "answer_submitted" not in st.session_state:
        st.session_state.answer_submitted = False

    if "selected_answer" not in st.session_state:
        st.session_state.selected_answer = None
    
    if "missed_questions" not in st.session_state:
        st.session_state.missed_questions = [] 


# Starts a new quizz using local questions.
def start_quizz(
    topic: str,
    difficulty: str,
    number_of_questions: int,
    use_local_llm: bool
) -> bool:

    if use_local_llm:
        questions = generate_questions_with_ollama(
            topic=topic,
            difficulty=difficulty,
            amount=number_of_questions
        )
    else:
        questions = get_questions(
            topic=topic,
            difficulty=difficulty,
            amount=number_of_questions
        )

    if not questions:
        return False

    st.session_state.questions = questions
    st.session_state.quizz_started = True
    st.session_state.current_question_index = 0
    st.session_state.score = 0
    st.session_state.answer_submitted = False
    st.session_state.selected_answer = None
    st.session_state.missed_questions = []

    return True

# Resets the quizz and returns the user to the setup screen.

def reset_quizz() -> None:
    st.session_state.quizz_started = False
    st.session_state.questions = []
    st.session_state.current_question_index = 0
    st.session_state.score = 0
    st.session_state.answer_submitted = False
    st.session_state.selected_answer = None
    st.session_state.missed_questions = []

def show_generation_error(error: Exception) -> None:
    """
    Shows a friendly error message when quizz generation fails.
    Technical details are printed only in the terminal.
    """

    print(f"[QUIZZ_GENERATION_ERROR] {repr(error)}")

    st.error("The quizz could not be generated.")
    st.write(
        "Try again with fewer questions, a shorter job description, or only the technical requirements and responsibilities."
    )
    st.write(
        "If you are using Ollama, make sure Ollama is running and the model is installed."
    )
        
# Shows the initial form where the user configures the quizz.

def show_quizz_setup() -> None:
    st.title("Interview Trainer")

    st.write(
        "Practice technical interview questions with a quizz based on the most relevant sections of a job description."
    )

    st.subheader("Create your quizz")

    st.info(
        "For better results, do not paste the full job offer. "
        "Paste only the sections related to responsibilities, requirements, must-have skills, nice-to-have skills, and tech stack."
    )

    with st.expander("What should I paste?", expanded=True):
        st.markdown(
            """
            Paste only the most useful sections of the job offer, such as:

            - About the role / About the job
            - Responsibilities
            - You will
            - Requirements
            - Must-Have
            - Nice to Have
            - What we're looking for
            - Tech stack
            - Tools and technologies

            Avoid pasting:

            - Benefits
            - Salary
            - Legal text
            - Privacy policy
            - Equal opportunity statements
            - Long company descriptions
            """
        )

    role_title = st.text_input(
        "Target role",
        placeholder="Example: Junior Full Stack Software Engineer, Backend Developer, Senior iOS Engineer"
    )

    interview_context = st.text_area(
        "Paste the relevant job sections",
        placeholder=(
            "Example:\n\n"
            "About the role:\n"
            "We are looking for a Junior Full Stack Software Engineer...\n\n"
            "Responsibilities:\n"
            "- Build and maintain frontend and backend features.\n"
            "- Write tests and documentation.\n"
            "- Work with product, design, and data teams.\n\n"
            "Requirements:\n"
            "- 1+ years of software development experience.\n"
            "- Knowledge of algorithms, data structures, and distributed systems.\n"
            "- Familiarity with Golang, TypeScript, React, AWS, DynamoDB, Lambda, SQS."
        ),
        height=300
    )

    difficulty = st.selectbox(
        "Choose the difficulty of the questions",
        ["Basic", "Intermediate", "Advanced", "Mixed"]
    )

    number_of_questions = st.slider(
        "Number of questions",
        min_value=1,
        max_value=5,
        value=5
    )

    use_local_llm = st.checkbox(
        "Generate questions with local LLM using Ollama",
        value=False
    )

    if st.button("Generate quizz"):
        if not role_title.strip() and not interview_context.strip():
            st.warning(
                "Please enter a target role or paste relevant job sections before generating the quizz."
            )
            return

        user_input = f"""
Target role:
{role_title.strip()}

Relevant job sections:
{interview_context.strip()}
""".strip()

        clean_interview_context = build_clean_interview_context(user_input)

        spinner_message = "Generating your quizz..."

        if use_local_llm:
            spinner_message = "Generating your quizz with Ollama. This may take a moment..."

        try:
            with st.spinner(spinner_message):
                quizz_was_created = start_quizz(
                    topic=clean_interview_context,
                    difficulty=difficulty,
                    number_of_questions=number_of_questions,
                    use_local_llm=use_local_llm
                )

        except Exception as error:
            show_generation_error(error)
            return

        if not quizz_was_created:
            st.warning(
                "No valid questions were generated. Try again with fewer questions or paste only technical responsibilities and requirements."
            )
            return

        st.rerun()
        
# Shows the current question, validates the answer,
# and allows the user to move to the next question.

def show_current_question() -> None:

    questions = st.session_state.questions
    current_index = st.session_state.current_question_index
    current_question = questions[current_index]
    total_questions = len(questions)

    st.title("Interview quizz")

    st.progress((current_index + 1) / total_questions)

    st.write(
        f"Question {current_index + 1} of {total_questions}"
    )

    st.caption(
        f"Difficulty: {current_question['level']} | Category: {current_question['category']}"
    )
    st.subheader(current_question["question"])

    if not st.session_state.answer_submitted:
        st.write("Choose your answer:")

        columns = st.columns(2)

        for option_index, option in enumerate(current_question["options"]):
            column = columns[option_index % 2]

            with column:
                if st.button(
                    option,
                    key=f"question_{current_index}_option_{option_index}",
                    use_container_width=True
                ):
                    st.session_state.selected_answer = option

                    if option == current_question["answer"]:
                        st.session_state.score += 1
                    else:
                        missed_questions = {
                            "question": current_question["question"],
                            "level": current_question["level"],
                            "category": current_question["category"],
                            "selected_answer": option,
                            "correct_answer": current_question["answer"],
                            "explanation": current_question["explanation"],
                        }
                        st.session_state.missed_questions.append(missed_questions)
                    
                    st.session_state.answer_submitted = True
                    st.rerun()

    else:
        selected_answer = st.session_state.selected_answer
        correct_answer = current_question["answer"]

        if selected_answer == correct_answer:
            st.success("Correct answer!")
        else:
            st.error("Incorrect answer.")
            st.write(f"Your answer: {selected_answer}")
            st.write(f"Correct answer: {correct_answer}")

        st.info(current_question["explanation"])

        is_last_question = current_index == total_questions - 1

        if is_last_question:
            if st.button("See final score", use_container_width=True):
                st.session_state.current_question_index += 1
                st.session_state.answer_submitted = False
                st.rerun()
        else:
            if st.button("Next question", use_container_width=True):
                st.session_state.current_question_index += 1
                st.session_state.answer_submitted = False
                st.session_state.selected_answer = None
                st.rerun()
  
# Counts how many questions the user has missed order by category
def get_missed_categories_summary(missed_questions: list[dict]) -> dict:
    summary = {}
    
    for missed_question in missed_questions:
        category = missed_question["category"]
        
        if category not in summary:
            summary[category] = 0
        
        summary[category] += 1
    
    return summary
                
# Shows the final score after the user finishes the quizz.
def show_final_score() -> None:
    total_questions = len(st.session_state.questions)
    score = st.session_state.score
    missed_questions = st.session_state.get("missed_questions", [])

    st.title("Quizz Finished")

    st.subheader(f"Your score is: {score}/{total_questions}")

    percentage = (score / total_questions) * 100

    if percentage >= 80:
        st.success("Great job! You are doing well.")
    elif percentage >= 50:
        st.warning("Good effort. Keep practicing.")
    else:
        st.error("You need more practice, but this is exactly why we are building this app.")

    st.divider()

    if missed_questions:
        st.subheader("Weak areas summary")

        missed_categories_summary = get_missed_categories_summary(missed_questions)

        for category, missed_count in missed_categories_summary.items():
            st.write(f"- {category}: {missed_count} missed question(s)")

        st.divider()

        st.subheader("Questions to review")

        st.write(
            "These are the questions you missed. Review them before your interview."
        )

        for index, missed_question in enumerate(missed_questions, start=1):
            with st.expander(f"{index}. {missed_question['question']}"):
                st.write(f"Difficulty: {missed_question['level']}")
                st.write(f"Category: {missed_question['category']}")
                st.write(f"Your answer: {missed_question['selected_answer']}")
                st.write(f"Correct answer: {missed_question['correct_answer']}")
                st.info(missed_question["explanation"])
    else:
        st.success("You did not miss any questions. Excellent work!")

    st.divider()

    if st.button("Start again"):
        reset_quizz()
        st.rerun()

def main() -> None:
    initialize_session_state()

    if not st.session_state.quizz_started:
        show_quizz_setup()
        return

    if st.session_state.current_question_index >= len(st.session_state.questions):
        show_final_score()
        return

    show_current_question()


main()