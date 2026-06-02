import boto3
import json
import re
import os
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

# Create Bedrock Runtime client for us-east-1
bedrock_client = boto3.client(
    service_name="bedrock-runtime",
    region_name="us-east-1"
)

MODEL_ID = "us.meta.llama4-maverick-17b-instruct-v1:0"

INFERENCE_CONFIG = {
    "maxTokens": 500,
    "temperature": 0.4,
    "topP": 0.9
}

FALLBACK_QUESTIONS = {
    "Python": {
        "Easy": [
            "Explain the difference between lists and tuples in Python. When would you choose to use a tuple instead of a list?",
            "What are Python's built-in data types? How do mutable and immutable types differ in terms of memory and behavior?",
            "How does the 'finally' block in exception handling behave in Python, especially if the 'try' block contains a 'return' statement?"
        ],
        "Medium": [
            "What is list comprehension in Python? Explain how it works and write an expression that filters even numbers from a list and squares them.",
            "Explain the concept of decorators in Python. How would you write a decorator that logs the execution time of a function?",
            "How do Python generators work? What is the difference between using 'yield' and a standard 'return' statement?"
        ],
        "Hard": [
            "What is the Global Interpreter Lock (GIL) in Python, and how does it affect multi-threaded CPU-bound programs?",
            "Explain the difference between shallow copy and deep copy. How would you implement them, and what are the implications of cyclical references?",
            "Describe the difference between classmethods, staticmethods, and regular instance methods in Python. Under what scenarios is each preferred?"
        ]
    },
    "Machine Learning": {
        "Easy": [
            "What is the difference between supervised and unsupervised machine learning? Give real-world examples of each.",
            "Explain the bias-variance tradeoff in machine learning and how it relates to underfitting and overfitting.",
            "What is cross-validation, and why is it used instead of a simple train-test split?"
        ],
        "Medium": [
            "How does a Decision Tree split data? Explain the difference between Gini Impurity and Information Gain (Entropy).",
            "Explain the difference between L1 (Lasso) and L2 (Ridge) regularization. What are their effects on the model weights?",
            "Describe the difference between Precision and Recall. When would you prioritize Recall over Precision in a model evaluation?"
        ],
        "Hard": [
            "How does gradient descent work mathematically? Contrast Batch, Stochastic (SGD), and Mini-batch Gradient Descent in terms of convergence speed and stability.",
            "Explain the architecture of a Support Vector Machine (SVM) and the mathematical intuition behind the kernel trick.",
            "Walk through the mechanism of self-attention in Transformer models. What are Query, Key, and Value vectors and how are they computed?"
        ]
    },
    "SQL": {
        "Easy": [
            "What is the difference between INNER JOIN, LEFT JOIN, and RIGHT JOIN in SQL?",
            "Explain the difference between the GROUP BY and ORDER BY clauses in SQL with examples.",
            "What are primary keys and foreign keys, and how do they enforce database integrity?"
        ],
        "Medium": [
            "Explain the difference between the WHERE and HAVING clauses in SQL. When must you use HAVING?",
            "What are window functions in SQL? Provide an example of how you would use ROW_NUMBER() or RANK() over a partition.",
            "What is database normalization? Explain the difference between First, Second, and Third Normal Form (1NF, 2NF, 3NF)."
        ],
        "Hard": [
            "Explain the ACID properties of database transactions. How does isolation level affect transaction concurrency?",
            "What are indexes in databases? Compare clustered and non-clustered indexes, and discuss their impact on write performance.",
            "Describe how you would troubleshoot and optimize a slow-running SQL query. What tools or strategies would you use?"
        ]
    },
    "Java": {
        "Easy": [
            "What is the difference between primitive types and reference types in Java? How are they stored in memory?",
            "Explain the concept of Method Overloading and Method Overriding in Java with examples.",
            "What is the difference between '==' and '.equals()' when comparing objects in Java?"
        ],
        "Medium": [
            "What is the difference between an interface and an abstract class in Java? When should you use one over the other?",
            "Explain how Exception Handling works in Java. What is the difference between checked and unchecked exceptions?",
            "How does Garbage Collection work in Java? Briefly explain the concept of heap memory segments (Young, Old, Permanent/Metaspace)."
        ],
        "Hard": [
            "Explain how a HashMap works internally in Java. What happens during a collision, and how has this changed in Java 8?",
            "What is the volatile keyword in Java, and how does it relate to instruction reordering and thread visibility?",
            "Describe the lifecycle of a Thread in Java. What is the difference between calling '.start()' and '.run()'?"
        ]
    },
    "Web Development": {
        "Easy": [
            "What is the difference between HTML semantic tags and non-semantic tags? Why is semantic HTML important?",
            "Explain the CSS Box Model. What are content, padding, border, and margin?",
            "What is the difference between 'let', 'const', and 'var' in JavaScript in terms of scope and hoisting?"
        ],
        "Medium": [
            "What is the difference between Client-Side Rendering (CSR) and Server-Side Rendering (SSR)? Compare their advantages.",
            "Explain the concept of CORS (Cross-Origin Resource Sharing). How does the browser enforce it, and how can it be resolved?",
            "How does the Virtual DOM in React work, and how does it improve rendering performance?"
        ],
        "Hard": [
            "Explain the event loop in JavaScript. How are synchronous code, microtasks (Promises), and macrotasks (setTimeout) scheduled and executed?",
            "Describe the difference between session storage, local storage, and cookies. Under what conditions is each appropriate?",
            "How would you optimize the loading time and performance of a modern web application? Mention code-splitting, lazy loading, and asset caching."
        ]
    }
}

def get_fallback_question(domain, difficulty, question_number):
    domain_norm = "Python"
    for d in FALLBACK_QUESTIONS:
        if d.lower() == domain.lower():
            domain_norm = d
            break
    diff_norm = "Medium"
    if difficulty in ["Easy", "Medium", "Hard"]:
        diff_norm = difficulty
    qs = FALLBACK_QUESTIONS[domain_norm][diff_norm]
    idx = (question_number - 1) % len(qs)
    return qs[idx]


# ---------------------------------------------------------------------------
# Original functions (kept for backward compatibility)
# ---------------------------------------------------------------------------

def generate_question(domain, question_number):
    """
    Sends a system prompt setting the role as a strict technical interviewer
    for the given domain, asks for exactly one interview question numbered
    question_number, no explanation, just the question.
    """
    try:
        system_prompt = (
            f"You are a strict technical interviewer for {domain}. "
            f"Ask exactly one technical interview question. "
            f"Number it as Question {question_number}. "
            f"Provide only the question, no explanation, no preamble."
        )

        response = bedrock_client.converse(
            modelId=MODEL_ID,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "text": (
                                f"Generate one {domain} technical interview question. "
                                f"This is question number {question_number}. "
                                f"Give only the question, nothing else."
                            )
                        }
                    ]
                }
            ],
            system=[{"text": system_prompt}],
            inferenceConfig=INFERENCE_CONFIG
        )

        question = response["output"]["message"]["content"][0]["text"].strip()
        return {"question": question}

    except Exception as e:
        print(f"Bedrock error in generate_question (falling back): {e}")
        question = get_fallback_question(domain, "Medium", question_number)
        return {"question": question}


def evaluate_answer(domain, question, student_answer):
    """
    Sends the original question and student answer, asks the model to respond
    in the exact format: SCORE, FEEDBACK, IDEAL ANSWER.
    Parses the response and returns a dict with keys score (int), feedback (str),
    ideal_answer (str).
    """
    try:
        system_prompt = (
            f"You are a strict technical interviewer evaluating a {domain} interview answer. "
            f"You must respond in EXACTLY this format and nothing else:\n\n"
            f"SCORE: (number 0 to 10)\n"
            f"FEEDBACK: (what was good and what was missing)\n"
            f"IDEAL ANSWER: (a model answer)\n\n"
            f"Do not add any other text before or after this format."
        )

        user_message = (
            f"Question: {question}\n\n"
            f"Student Answer: {student_answer}\n\n"
            f"Evaluate this answer strictly using the format:\n"
            f"SCORE: (number 0 to 10)\n"
            f"FEEDBACK: (what was good and what was missing)\n"
            f"IDEAL ANSWER: (a model answer)"
        )

        response = bedrock_client.converse(
            modelId=MODEL_ID,
            messages=[
                {
                    "role": "user",
                    "content": [{"text": user_message}]
                }
            ],
            system=[{"text": system_prompt}],
            inferenceConfig=INFERENCE_CONFIG
        )

        response_text = response["output"]["message"]["content"][0]["text"].strip()

        score = 0
        feedback = ""
        ideal_answer = ""

        score_match = re.search(r"SCORE:\s*(\d+)", response_text, re.IGNORECASE)
        if score_match:
            score = int(score_match.group(1))
            score = max(0, min(10, score))

        feedback_match = re.search(
            r"FEEDBACK:\s*(.*?)(?=IDEAL ANSWER:|$)", response_text, re.IGNORECASE | re.DOTALL
        )
        if feedback_match:
            feedback = feedback_match.group(1).strip()

        ideal_match = re.search(
            r"IDEAL ANSWER:\s*(.*)", response_text, re.IGNORECASE | re.DOTALL
        )
        if ideal_match:
            ideal_answer = ideal_match.group(1).strip()

        return {
            "score": score,
            "feedback": feedback,
            "ideal_answer": ideal_answer
        }

    except Exception as e:
        print(f"Bedrock error in evaluate_answer (falling back): {e}")
        words = len(student_answer.split()) if student_answer.strip() else 0
        if words == 0:
            score = 0
            feedback = "No answer was provided."
            ideal_answer = "An answer is required to evaluate."
        elif words < 5:
            score = 3
            feedback = "Your answer is very brief. Try to explain the concept in more detail, including its purpose and how it works."
            ideal_answer = f"A complete answer for a {domain} question should typically be at least 1-2 paragraphs detailing the mechanism, syntax, and use cases."
        elif any(w in student_answer.lower() for w in ["don't know", "dont know", "no idea", "skip"]):
            score = 2
            feedback = "You indicated you don't know the answer. It is best to review this topic and try practicing similar concepts."
            ideal_answer = "Please refer to technical documentation or textbook definitions for the correct concepts."
        else:
            keywords = ["framework", "method", "class", "function", "variable", "memory", "object", "design", "performance", "database"]
            matched_kws = [k for k in keywords if k in student_answer.lower()]
            score = min(9, 5 + len(matched_kws))
            feedback = "Good attempt! You mentioned several relevant technical terms. Your explanation shows a baseline understanding, but you could expand on specific implementation details, edge cases, and best practices."
            ideal_answer = f"A standard ideal answer for: '{question}' would involve defining the core concept, explaining its utility, presenting a quick code example/use case, and mentioning performance or architectural considerations."
            
        return {
            "score": score,
            "feedback": feedback,
            "ideal_answer": ideal_answer
        }


# ---------------------------------------------------------------------------
# New functions for the enhanced interview agent
# ---------------------------------------------------------------------------

def parse_resume(text):
    """Parse resume text and extract structured data using Bedrock."""
    try:
        system_prompt = (
            "You are an expert resume parser. Extract structured information from the resume text provided. "
            "Respond in EXACTLY this format and nothing else:\n\n"
            "NAME: (candidate full name)\n"
            "SKILLS: (comma-separated list of technical skills found)\n"
            "EXPERIENCE: (brief summary of work experience)\n"
            "EDUCATION: (education details)\n"
            "YEARS: (estimated total years of professional experience as a number)"
        )

        response = bedrock_client.converse(
            modelId=MODEL_ID,
            messages=[{"role": "user", "content": [{"text": f"Parse this resume and extract structured data:\n\n{text}"}]}],
            system=[{"text": system_prompt}],
            inferenceConfig=INFERENCE_CONFIG
        )
        response_text = response["output"]["message"]["content"][0]["text"].strip()

        name = ""
        skills = []
        experience = ""
        education = ""
        years = 0

        m = re.search(r"NAME:\s*(.*?)(?=\nSKILLS:|\n[A-Z]+:|$)", response_text, re.IGNORECASE | re.DOTALL)
        if m:
            name = m.group(1).strip()

        m = re.search(r"SKILLS:\s*(.*?)(?=\nEXPERIENCE:|\n[A-Z]+:|$)", response_text, re.IGNORECASE | re.DOTALL)
        if m:
            skills = [s.strip() for s in m.group(1).split(",") if s.strip()]

        m = re.search(r"EXPERIENCE:\s*(.*?)(?=\nEDUCATION:|\n[A-Z]+:|$)", response_text, re.IGNORECASE | re.DOTALL)
        if m:
            experience = m.group(1).strip()

        m = re.search(r"EDUCATION:\s*(.*?)(?=\nYEARS:|\n[A-Z]+:|$)", response_text, re.IGNORECASE | re.DOTALL)
        if m:
            education = m.group(1).strip()

        m = re.search(r"YEARS:\s*(\d+)", response_text, re.IGNORECASE)
        if m:
            years = int(m.group(1))

        return {
            "name": name,
            "skills": skills,
            "experience": experience,
            "education": education,
            "years": years
        }

    except Exception as e:
        print(f"Bedrock error in parse_resume (falling back): {e}")
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        name = "Candidate"
        if lines:
            for line in lines[:3]:
                if len(line) < 30 and "@" not in line and not any(x in line.lower() for x in ["resume", "curriculum", "contact", "email"]):
                    name = line
                    break
                    
        common_skills = [
            "Python", "Java", "JavaScript", "TypeScript", "C++", "HTML", "CSS", "SQL",
            "React", "Angular", "Vue", "Node.js", "Express", "Django", "Flask", "Spring",
            "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "Scikit-Learn",
            "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Git", "PostgreSQL", "MySQL", "MongoDB"
        ]
        skills = []
        for skill in common_skills:
            pattern = r"\b" + re.escape(skill) + r"\b"
            if re.search(pattern, text, re.IGNORECASE):
                skills.append(skill)
                
        education = "N/A"
        edu_matches = re.findall(r"\b(Bachelor|B\.S\.|M\.S\.|Ph\.D\.|Master|University|College)\b.*", text, re.IGNORECASE)
        if edu_matches:
            education = edu_matches[0].strip()
            
        years = 0
        years_match = re.search(r"(\d+)\+?\s*(?:years?|yrs?)\b", text, re.IGNORECASE)
        if years_match:
            years = int(years_match.group(1))
            
        experience = "Parsed via local backup parser."
        for line in lines:
            if any(kw in line.lower() for kw in ["developer", "engineer", "manager", "intern", "architect", "analyst"]):
                experience = line
                break
                
        return {
            "name": name,
            "skills": skills,
            "experience": experience,
            "education": education,
            "years": years
        }


def parse_job_description(text):
    """Parse job description text and extract structured data."""
    try:
        system_prompt = (
            "You are an expert job description parser. Extract structured information. "
            "Respond in EXACTLY this format and nothing else:\n\n"
            "ROLE: (job title)\n"
            "REQUIRED_SKILLS: (comma-separated list of required technical skills)\n"
            "RESPONSIBILITIES: (brief summary of key responsibilities)\n"
            "EXPERIENCE_REQUIRED: (years of experience required as a number)\n"
            "DOMAIN: (primary technical domain, e.g. Python, Java, ML, Web Development, SQL)"
        )

        response = bedrock_client.converse(
            modelId=MODEL_ID,
            messages=[{"role": "user", "content": [{"text": f"Parse this job description:\n\n{text}"}]}],
            system=[{"text": system_prompt}],
            inferenceConfig=INFERENCE_CONFIG
        )
        response_text = response["output"]["message"]["content"][0]["text"].strip()

        role = ""
        required_skills = []
        responsibilities = ""
        experience_required = 0
        domain = ""

        m = re.search(r"ROLE:\s*(.*?)(?=\nREQUIRED_SKILLS:|\n[A-Z_]+:|$)", response_text, re.IGNORECASE | re.DOTALL)
        if m:
            role = m.group(1).strip()

        m = re.search(r"REQUIRED_SKILLS:\s*(.*?)(?=\nRESPONSIBILITIES:|\n[A-Z_]+:|$)", response_text, re.IGNORECASE | re.DOTALL)
        if m:
            required_skills = [s.strip() for s in m.group(1).split(",") if s.strip()]

        m = re.search(r"RESPONSIBILITIES:\s*(.*?)(?=\nEXPERIENCE_REQUIRED:|\n[A-Z_]+:|$)", response_text, re.IGNORECASE | re.DOTALL)
        if m:
            responsibilities = m.group(1).strip()

        m = re.search(r"EXPERIENCE_REQUIRED:\s*(\d+)", response_text, re.IGNORECASE)
        if m:
            experience_required = int(m.group(1))

        m = re.search(r"DOMAIN:\s*(.*?)(?=\n|$)", response_text, re.IGNORECASE)
        if m:
            domain = m.group(1).strip()

        return {
            "role": role,
            "required_skills": required_skills,
            "responsibilities": responsibilities,
            "experience_required": experience_required,
            "domain": domain
        }

    except Exception as e:
        print(f"Bedrock error in parse_job_description (falling back): {e}")
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        role = "Software Engineer"
        for line in lines[:3]:
            if len(line) < 50 and any(kw in line.lower() for kw in ["engineer", "developer", "designer", "architect", "manager", "analyst", "specialist"]):
                role = line
                break
                
        common_skills = [
            "Python", "Java", "JavaScript", "TypeScript", "C++", "HTML", "CSS", "SQL",
            "React", "Angular", "Vue", "Node.js", "Express", "Django", "Flask", "Spring",
            "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "Scikit-Learn",
            "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Git", "PostgreSQL", "MySQL", "MongoDB"
        ]
        required_skills = []
        for skill in common_skills:
            pattern = r"\b" + re.escape(skill) + r"\b"
            if re.search(pattern, text, re.IGNORECASE):
                required_skills.append(skill)
                
        experience_required = 0
        years_match = re.search(r"(\d+)\+?\s*(?:years?|yrs?)\b", text, re.IGNORECASE)
        if years_match:
            experience_required = int(years_match.group(1))
            
        domain = "Python"
        domain_counts = {}
        for skill in required_skills:
            for dom, skills_list in [
                ("Python", ["python", "django", "flask"]),
                ("Machine Learning", ["machine learning", "deep learning", "tensorflow", "pytorch", "scikit-learn"]),
                ("SQL", ["sql", "postgresql", "mysql", "mongodb"]),
                ("Java", ["java", "spring"]),
                ("Web Development", ["javascript", "typescript", "react", "html", "css", "vue", "angular", "node.js"])
            ]:
                if skill.lower() in skills_list:
                    domain_counts[dom] = domain_counts.get(dom, 0) + 1
        if domain_counts:
            domain = max(domain_counts, key=domain_counts.get)
            
        return {
            "role": role,
            "required_skills": required_skills,
            "responsibilities": "Parsed via local backup parser.",
            "experience_required": experience_required,
            "domain": domain
        }


def generate_question_with_context(domain, question_number, difficulty, resume_data=None, jd_data=None, asked_questions=None):
    """Generate a context-aware interview question using resume & JD data."""
    try:
        parts = [
            f"You are a strict technical interviewer for {domain}.",
            f"Generate a {difficulty} difficulty interview question.",
        ]

        if resume_data and resume_data.get("skills"):
            parts.append(f"The candidate's skills include: {', '.join(resume_data['skills'])}.")
        if jd_data and jd_data.get("required_skills"):
            parts.append(f"The job requires: {', '.join(jd_data['required_skills'])}.")
        if jd_data and jd_data.get("role"):
            parts.append(f"The role is: {jd_data['role']}.")
        if asked_questions:
            parts.append(f"Do NOT repeat these previously asked questions: {'; '.join(asked_questions)}")

        parts.append(
            "\nRespond in EXACTLY this format:\n"
            "QUESTION: (the interview question)\n"
            "DIFFICULTY: (Easy or Medium or Hard)\n"
            "TOPIC: (the specific topic this question covers)"
        )

        system_prompt = " ".join(parts)

        response = bedrock_client.converse(
            modelId=MODEL_ID,
            messages=[{
                "role": "user",
                "content": [{"text": f"Generate a {difficulty} difficulty question #{question_number} for a {domain} interview."}]
            }],
            system=[{"text": system_prompt}],
            inferenceConfig=INFERENCE_CONFIG
        )
        response_text = response["output"]["message"]["content"][0]["text"].strip()

        question = response_text
        diff = difficulty
        topic = domain

        m = re.search(r"QUESTION:\s*(.*?)(?=\nDIFFICULTY:|$)", response_text, re.IGNORECASE | re.DOTALL)
        if m:
            question = m.group(1).strip()

        m = re.search(r"DIFFICULTY:\s*(.*?)(?=\nTOPIC:|$)", response_text, re.IGNORECASE)
        if m:
            diff = m.group(1).strip()

        m = re.search(r"TOPIC:\s*(.*?)(?=\n|$)", response_text, re.IGNORECASE)
        if m:
            topic = m.group(1).strip()

        return {"question": question, "difficulty": diff, "topic": topic}

    except Exception as e:
        print(f"Bedrock error in generate_question_with_context (falling back): {e}")
        question = get_fallback_question(domain, difficulty, question_number)
        return {"question": question, "difficulty": difficulty, "topic": domain}


def generate_interview_summary(domain, questions, answers, scores, feedbacks, resume_data=None, jd_data=None):
    """Generate a comprehensive interview summary with hiring recommendation."""
    try:
        qa_text = ""
        for i in range(len(questions)):
            qa_text += f"\nQ{i+1}: {questions[i]}\nAnswer: {answers[i]}\nScore: {scores[i]}/10\nFeedback: {feedbacks[i]}\n"

        ctx = f"Domain: {domain}\n"
        if resume_data and resume_data.get("name"):
            ctx += f"Candidate: {resume_data['name']}\n"
        if jd_data and jd_data.get("role"):
            ctx += f"Role: {jd_data['role']}\n"
        avg = sum(scores) / len(scores) if scores else 0
        ctx += f"Average Score: {avg:.1f}/10\n"

        system_prompt = (
            "You are an expert interview evaluator. Provide a comprehensive summary. "
            "Respond in EXACTLY this format:\n\n"
            "STRENGTHS: (comma-separated list of candidate strengths)\n"
            "IMPROVEMENTS: (comma-separated list of areas needing improvement)\n"
            "STUDY_PLAN: (brief study recommendations)\n"
            "HIRING: (Strong Yes / Yes / Maybe / No)\n"
            "SUMMARY: (2-3 sentence overall assessment)"
        )

        response = bedrock_client.converse(
            modelId=MODEL_ID,
            messages=[{"role": "user", "content": [{"text": f"{ctx}\nInterview Q&A:\n{qa_text}\n\nProvide a comprehensive interview summary."}]}],
            system=[{"text": system_prompt}],
            inferenceConfig=INFERENCE_CONFIG
        )
        response_text = response["output"]["message"]["content"][0]["text"].strip()

        strengths = []
        improvements = []
        study_plan = ""
        hiring = "Maybe"
        summary = ""

        m = re.search(r"STRENGTHS:\s*(.*?)(?=\nIMPROVEMENTS:|\n[A-Z_]+:|$)", response_text, re.IGNORECASE | re.DOTALL)
        if m:
            strengths = [s.strip() for s in m.group(1).split(",") if s.strip()]

        m = re.search(r"IMPROVEMENTS:\s*(.*?)(?=\nSTUDY_PLAN:|\n[A-Z_]+:|$)", response_text, re.IGNORECASE | re.DOTALL)
        if m:
            improvements = [s.strip() for s in m.group(1).split(",") if s.strip()]

        m = re.search(r"STUDY_PLAN:\s*(.*?)(?=\nHIRING:|\n[A-Z_]+:|$)", response_text, re.IGNORECASE | re.DOTALL)
        if m:
            study_plan = m.group(1).strip()

        m = re.search(r"HIRING:\s*(.*?)(?=\nSUMMARY:|\n[A-Z_]+:|$)", response_text, re.IGNORECASE)
        if m:
            hiring = m.group(1).strip()

        m = re.search(r"SUMMARY:\s*(.*?)$", response_text, re.IGNORECASE | re.DOTALL)
        if m:
            summary = m.group(1).strip()

        return {
            "strengths": strengths,
            "improvements": improvements,
            "study_plan": study_plan,
            "hiring_recommendation": hiring,
            "summary": summary
        }

    except Exception as e:
        print(f"Bedrock error in generate_interview_summary (falling back): {e}")
        avg = sum(scores) / len(scores) if scores else 0
        if avg >= 8:
            strengths = ["Strong conceptual understanding", "Excellent problem solving", "Clear explanations"]
            improvements = ["Could optimize edge cases in code", "Explore advanced scaling patterns"]
            hiring = "Strong Yes"
        elif avg >= 6:
            strengths = ["Good knowledge of core concepts", "Able to answer standard questions", "Clear communication"]
            improvements = ["Deepen knowledge on advanced topics", "Provide more concrete examples"]
            hiring = "Yes"
        elif avg >= 4:
            strengths = ["Basic understanding of the domain", "Willingness to attempt all questions"]
            improvements = ["Review fundamental principles", "Improve technical precision in answers"]
            hiring = "Maybe"
        else:
            strengths = ["Attempted the questions"]
            improvements = ["Review basic fundamentals", "Practice coding and system design principles"]
            hiring = "No"
            
        study_plan = f"Focus on core {domain} concepts. Review topics where score was low. Practice coding exercises."
        summary = f"The candidate demonstrated a {hiring} match for the {domain} interview. Average score is {avg:.1f}/10."
        
        return {
            "strengths": strengths,
            "improvements": improvements,
            "study_plan": study_plan,
            "hiring_recommendation": hiring,
            "summary": summary
        }
