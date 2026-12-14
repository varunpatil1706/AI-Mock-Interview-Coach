
import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("Groq API key not found!")

# Initialize Groq client
client = Groq(api_key=api_key)

MODEL = "openai/gpt-oss-120b"


# Generate interview question
def generate_question(profile, phase, question_number,difficulty):

    if phase == "background":

        prompt = f"""
        You are an experienced technical interviewer.

        Candidate Profile:
        Domain: {profile['domain']}
        Experience: {profile['experience']}
        Knowledge: {profile['knowledge']}
        Target Role: {profile['target_role']}

        This is a background assessment interview.

        Ask question number {question_number}.

        Current Difficulty Level: {difficulty}


        Rules:
        1. Start from the candidate's existing domain.
        2. Consider their experience and knowledge.
        3. Ask one question only.
        4. Keep the difficulty appropriate.
        5. Do not provide the answer.
        7. Use simple and clear English.
        8. Avoid unnecessarily complex technical words.
        9. Keep questions suitable for the candidate's experience level.
        10. Ask questions in a natural conversational interview style .
        11. If a technical term is necessary, make the question easy to understand.
        12. Ask questions according to the current difficulty level.
        13. Easy: Ask basic concept questions.
        14. Medium: Ask practical and code-based questions.
        15. Advanced: Ask real-world scenario and problem-solving questions.
        """

    else:

        prompt = f"""
        You are an expert technical interviewer.

        Candidate Profile:
        Previous Domain: {profile['domain']}
        Experience: {profile['experience']}
        Knowledge: {profile['knowledge']}
        Target Job Role: {profile['target_role']}

        Background Assessment Results:
        {profile.get('background_results', 'Not available')}

        This is a target job technical interview.

        Ask question number {question_number}.

        Rules:
        1. Focus on the target job role.
        2. Consider the candidate's previous knowledge.
        3. Ask practical and technical questions.
        4. Gradually increase difficulty.
        5. Ask one question only.
        6. Do not provide the answer.
        """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a professional AI technical interviewer."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.7,
        max_completion_tokens=1024
    )

    return response.choices[0].message.content


# Evaluate candidate answer
def evaluate_answer(question, answer, profile):

    prompt = f"""
    You are an expert technical interviewer.

    Candidate Target Role: {profile['target_role']}

    Interview Question:
    {question}

    Candidate Answer:
    {answer}

    Evaluate the answer fairly.

    Provide:

    1. Score: X/10 (Write exactly in this format)
    2. Correct points
    3. Missing points
    4. Technical accuracy
    5. Improved answer
    6. Suggestions

    Be constructive and beginner-friendly.
    Do not give full marks for incorrect answers.
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a strict but helpful technical evaluator."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        max_completion_tokens=1200
    )

    return response.choices[0].message.content
