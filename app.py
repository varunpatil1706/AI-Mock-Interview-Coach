
import streamlit as st
import re

from ai_engine import generate_question, evaluate_answer


# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="AI Mock Interview Coach",
    page_icon="🤖",
    layout="wide"
)


# --------------------------------
# SESSION STATE
# --------------------------------

defaults = {
    "started": False,
    "profile": {},
    "phase": "background",
    "question_number": 1,
    "current_question": "",
    "history": [],
    "feedback": "",
    "evaluated": False,
    "finished": False,
    "difficulty": "Easy"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------
# APPLICATION HEADER
# --------------------------------

st.title("🤖 AI Mock Interview Coach")

st.write(
    "Your personal AI-powered interview preparation assistant."
)

st.caption(
    "Personalized interviews based on your background and target job role."
)

st.divider()


# --------------------------------
# CANDIDATE PROFILE
# --------------------------------

if not st.session_state.started:

    st.header("👤 Candidate Profile")

    st.write("Tell us about yourself before starting the interview.")

    with st.form("candidate_profile"):

        name = st.text_input(
            "Candidate Name",
            placeholder="Enter your name"
        )

        domain = st.selectbox(
            "Current Domain / Background",
            [
                "Computer Science / IT",
                "Software Development",
                "Data Analytics",
                "Engineering",
                "Commerce / Management",
                "Science",
                "Non-IT",
                "Other"
            ]
        )

        experience = st.selectbox(
            "Experience Level",
            [
                "Fresher",
                "Less than 1 year",
                "1-2 years",
                "2-5 years",
                "More than 5 years"
            ]
        )

        knowledge = st.selectbox(
            "Technical Knowledge",
            [
                "Beginner",
                "Basic",
                "Intermediate",
                "Advanced"
            ]
        )

        skills = st.text_input(
            "Your Technical Skills",
            placeholder="Python, SQL, Java, HTML..."
        )

        target_role = st.selectbox(
            "Target Job Role",
            [
                "AI Engineer",
                "Python Developer",
                "Machine Learning Engineer",
                "Data Analyst",
                "Data Scientist",
                "Full Stack Developer"
            ]
        )

        submitted = st.form_submit_button(
            "Start My Interview",
            use_container_width=True
        )

        if submitted:

            if not name.strip():

                st.error("Please enter your name.")

            else:

                st.session_state.profile = {
                    "name": name.strip(),
                    "domain": domain,
                    "experience": experience,
                    "knowledge": knowledge,
                    "skills": skills,
                    "target_role": target_role
                }

                st.session_state.started = True

                st.rerun()


# --------------------------------
# INTERVIEW SECTION
# --------------------------------

if st.session_state.started and not st.session_state.finished:

    profile = st.session_state.profile

    st.subheader(f"Welcome, {profile['name']}! 👋")

    st.write(f"Target Role: **{profile['target_role']}**")

    # Phase configuration

    if st.session_state.phase == "background":

        phase_name = "Phase 1: Background Assessment"
        total_questions = 2

    else:

        phase_name = "Phase 2: Target Job Interview"
        total_questions = 3

    st.info(phase_name)

    st.write(
        f"Current Difficulty: **{st.session_state.difficulty}**"
    )

    st.progress(
        min(
            (st.session_state.question_number - 1)
            / total_questions,
            1.0
        )
    )

    st.write(
        f"Question {st.session_state.question_number} "
        f"of {total_questions}"
    )

    # Generate question

    if not st.session_state.current_question:

        with st.spinner("AI is preparing your question..."):

            st.session_state.current_question = generate_question(
                profile,
                st.session_state.phase,
                st.session_state.question_number,
                st.session_state.difficulty
            )

        st.rerun()

    # Display question

    st.subheader("🧠 Your Interview Question")

    st.markdown(st.session_state.current_question)

    # Answer submission

    if not st.session_state.evaluated:

        with st.form("answer_form"):

            answer = st.text_area(
                "Your Answer",
                height=180,
                placeholder="Write your answer here..."
            )

            submit_answer = st.form_submit_button(
                "Submit Answer & Get Feedback",
                use_container_width=True
            )

            if submit_answer:

                if not answer.strip():

                    st.warning("Please enter your answer.")

                else:

                    with st.spinner("AI is evaluating your answer..."):

                        feedback = evaluate_answer(
                            st.session_state.current_question,
                            answer,
                            profile
                        )

                    # Extract score from AI feedback

                    score_match = re.search(
                        r"Score:\s*(\d+)",
                        feedback,
                        re.IGNORECASE
                    )

                    if score_match:

                        score = int(score_match.group(1))

                        if score >= 8:

                            st.session_state.difficulty = "Advanced"

                        elif score >= 5:

                            st.session_state.difficulty = "Medium"

                        else:

                            st.session_state.difficulty = "Easy"

                    # Save answer history

                    st.session_state.history.append({
                        "phase": st.session_state.phase,
                        "question": st.session_state.current_question,
                        "answer": answer,
                        "feedback": feedback
                    })

                    st.session_state.feedback = feedback
                    st.session_state.evaluated = True

                    st.rerun()

    # Display feedback

    if st.session_state.evaluated:

        st.divider()

        st.subheader("📊 AI Evaluation")

        st.markdown(st.session_state.feedback)

        st.write(
            f"Next question difficulty: **{st.session_state.difficulty}**"
        )

        if st.button(
            "Next Question ➜",
            use_container_width=True
        ):

            if st.session_state.phase == "background":

                if st.session_state.question_number < 2:

                    st.session_state.question_number += 1

                else:

                    background_answers = [
                        item for item in st.session_state.history
                        if item["phase"] == "background"
                    ]

                    profile["background_results"] = "\n".join(
                        [
                            f"Question: {item['question']}\n"
                            f"Answer: {item['answer']}\n"
                            f"Feedback: {item['feedback']}"
                            for item in background_answers
                        ]
                    )

                    st.session_state.phase = "target"
                    st.session_state.question_number = 1

            else:

                if st.session_state.question_number < 3:

                    st.session_state.question_number += 1

                else:

                    st.session_state.finished = True

            st.session_state.current_question = ""
            st.session_state.feedback = ""
            st.session_state.evaluated = False

            st.rerun()


# --------------------------------
# FINAL PERFORMANCE REPORT
# --------------------------------

if st.session_state.finished:

    st.balloons()

    st.title("🏆 Interview Completed!")

    profile = st.session_state.profile

    st.success(
        f"Congratulations {profile['name']}! "
        "You have completed your AI interview."
    )

    st.subheader("Candidate Summary")

    st.write(f"**Domain:** {profile['domain']}")
    st.write(f"**Experience:** {profile['experience']}")
    st.write(f"**Target Role:** {profile['target_role']}")

    st.subheader("Interview Performance")

    history = st.session_state.history

    background_count = sum(
        1 for item in history
        if item["phase"] == "background"
    )

    target_count = sum(
        1 for item in history
        if item["phase"] == "target"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Questions", len(history))
    col2.metric("Background Questions", background_count)
    col3.metric("Job Questions", target_count)

    st.subheader("Detailed Feedback")

    for index, item in enumerate(history, start=1):

        phase_label = (
            "Background Assessment"
            if item["phase"] == "background"
            else "Target Job Interview"
        )

        with st.expander(f"Question {index}: {phase_label}"):

            st.write("**Question:**")
            st.write(item["question"])

            st.write("**Your Answer:**")
            st.write(item["answer"])

            st.write("**AI Feedback:**")
            st.write(item["feedback"])

    if st.button("Start New Interview"):

        for key, value in defaults.items():
            st.session_state[key] = value

        st.rerun()
