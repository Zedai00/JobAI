# resume_utils.py

import re

import fitz  # PyMuPDF
import nltk

try:
    nltk.data.find("tokenizers/punkt")
except LookupError:
    nltk.download("punkt", quiet=True)

try:
    nltk.data.find("corpora/stopwords")
except LookupError:
    nltk.download("stopwords", quiet=True)

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Define a simple skills database
SKILL_DB = [
    "python",
    "java",
    "react",
    "node",
    "sql",
    "flask",
    "django",
    "html",
    "css",
    "javascript",
    "machine learning",
    "deep learning",
    "pandas",
    "numpy",
    "data analysis",
    "nlp",
]


def extract_resume_text(file_path):
    """Extract raw text from a PDF file using PyMuPDF"""
    text = ""
    with fitz.open(file_path) as doc:
        for page in doc:
            text += page.get_text()
    return text


def extract_skills(text):
    """Extract skills from resume using basic NLTK tokenization and filtering"""
    text = text.lower()
    tokens = word_tokenize(text)
    filtered_tokens = [
        word for word in tokens if word not in stopwords.words("english")
    ]
    skills = [word for word in filtered_tokens if word in SKILL_DB]
    return list(set(skills))


def analyze_resume(file_path):
    """Analyze resume and calculate skill match percentage"""
    text = extract_resume_text(file_path)
    skills = extract_skills(text)
    score = int(len(skills) / len(SKILL_DB) * 100)
    missing_skills = list(set(SKILL_DB) - set(skills))
    return {"skills_found": skills, "missing_skills": missing_skills, "score": score}



from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def match_resume_to_jobs(skills, jobs):
    if isinstance(skills, list):
        skills = [s.lower() for s in skills]
        resume_text = " ".join(skills)
    else:
        resume_text = skills.lower()

    corpus = [resume_text]
    for job in jobs:
        job_text = f"{job['description']} {job['skills']}".lower()
        corpus.append(job_text)

    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(corpus)
    similarity_scores = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()

    job_scores = []
    for i, score in enumerate(similarity_scores):
        job = jobs[i]

        # Bonus for exact skill matches
        job_skill_set = set([s.strip() for s in job["skills"].lower().split(",")])
        matched_skills = set(skills) & job_skill_set
        bonus = len(matched_skills) * 5  # 5% bonus per matched skill

        final_score = min(100, round(score * 100 + bonus, 2))

        job_scores.append({
            "title": job["title"],
            "description": job["description"],
            "score": final_score
        })

    job_scores = sorted(job_scores, key=lambda x: x["score"], reverse=True)
    return job_scores[:5]


def calculate_resume_score(text, skills):
    """Score resume based on word count and provided skills"""
    word_count = len(text.split())
    skill_count = len(skills)

    # Calculate components
    length_score = min(word_count / 1000 * 50, 50)  # max 50
    skill_score = min(skill_count * 5, 50)  # max 50
    overall_score = round(length_score + skill_score, 2)

    return {
        "word_count": word_count,
        "skill_count": skill_count,
        "keyword_score": round(skill_score, 2),
        "length_score": round(length_score, 2),
        "overall_score": overall_score,
    }

