"""
Parse and map all PYQ papers in pyqs/ to the BIC703 syllabus.
Prioritizes Tier 1 (BIC703) papers, keeps Tier 2 (BCS602) papers filtered
strictly to BIC703 syllabus scope, deduplicates ML_QP1.pdf, and excludes 21CS54.
"""

import json
import os
from collections import defaultdict

SYLLABUS_MODULES = {
    "M1": {
        "title": "Introduction & Understanding Data - 1",
        "chapters": "Ch. 1, Ch. 2 (2.1-2.5)",
    },
    "M2": {
        "title": "Understanding Data - 2 & Basic Learning Theory",
        "chapters": "Ch. 2 (2.6-2.8, 2.10), Ch. 3 (3.3, 3.4, 3.6)",
    },
    "M3": {
        "title": "Similarity-based Learning, Regression & Decision Trees",
        "chapters": "Ch. 4 (4.2-4.5), Ch. 5 (5.1-5.3, 5.5-5.7), Ch. 6 (6.1, 6.2)",
    },
    "M4": {
        "title": "Bayesian Learning & Artificial Neural Networks",
        "chapters": "Ch. 8 (8.1-8.4), Ch. 10 (10.1-10.5, 10.9-10.11)",
    },
    "M5": {
        "title": "Clustering Algorithms & Reinforcement Learning",
        "chapters": "Ch. 13 (13.1-13.6), Ch. 14 (14.1-14.10)",
    },
}

PYQ_PAPERS = [
    {
        "file": "ml1.pdf",
        "subject_code": "BIC703",
        "exam": "Dec.2025/Jan.2026",
        "tier": 1,
        "status": "primary",
    },
    {
        "file": "ml2.pdf",
        "subject_code": "BIC703",
        "exam": "June/July 2026",
        "tier": 1,
        "status": "primary",
    },
    {
        "file": "BCS602 Model question paper.pdf",
        "subject_code": "BCS602",
        "exam": "Model QP",
        "tier": 2,
        "status": "supplementary",
    },
    {
        "file": "June-July.2025 - BCS602.pdf",
        "subject_code": "BCS602",
        "exam": "June/July 2025",
        "tier": 2,
        "status": "supplementary",
    },
    {
        "file": "June-July.2025 - BCS602 Make-Up Exam.pdf",
        "subject_code": "BCS/BIS602",
        "exam": "June/July 2025 Make-Up",
        "tier": 2,
        "status": "supplementary",
    },
    {
        "file": "Dec.2025- Jan.2026 - BCS602.pdf",
        "subject_code": "BCS602",
        "exam": "Dec.2025/Jan.2026 (BCS602)",
        "tier": 2,
        "status": "supplementary",
    },
    {
        "file": "ML_QP1.pdf",
        "subject_code": "BCS602",
        "exam": "June/July 2025 (Duplicate scan of June-July.2025 - BCS602.pdf)",
        "tier": 2,
        "status": "deduplicated",
    },
    {
        "file": "Dec.2024-Jan.2025-21CS54.pdf",
        "subject_code": "21CS54",
        "exam": "Dec.2024/Jan.2025",
        "tier": 0,
        "status": "excluded_different_syllabus",
    },
]

# Structured question catalog verified from OCR and rendered QP pages
QUESTIONS = [
    # --- TIER 1: BIC703 Dec.2025/Jan.2026 (ml1.pdf) ---
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M1", "q": "1a", "marks": 10, "topic": "Types of Machine Learning", "text": "Explain the different types of Machine Learning with a neat diagram."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M1", "q": "1b", "marks": 10, "topic": "Quartiles & IQR Numerical", "text": "Explain Quartile and inter-quartile range. For patients age list {12, 14, 19, 22, 24, 26, 28, 31, 34}, find the IQR."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M1", "q": "2a", "marks": 10, "topic": "Data Preprocessing", "text": "Explain data preprocessing with an example."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M1", "q": "2b", "marks": 10, "topic": "Binning & Central Tendency", "text": "Consider S={12, 14, 19, 22, 26, 28, 31, 34}. Apply various binning techniques and show the result. Explain central tendency with example."},

    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M2", "q": "3a", "marks": 8, "topic": "Bivariate & Multivariate Data", "text": "Describe bivariate and multivariate data with example."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M2", "q": "3b", "marks": 12, "topic": "Covariance & Correlation Numerical", "text": "What is meant by covariance and correlation? Find covariance and correlation for X={1,2,3,4,5}, Y={1,4,9,16,25}."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M2", "q": "4a", "marks": 8, "topic": "Find-S Algorithm & Limitations", "text": "Write the hypothesis space search by Find-S algorithm and write its limitation."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M2", "q": "4b", "marks": 12, "topic": "Candidate Elimination Numerical", "text": "Apply the candidate elimination algorithm on dataset (CGPA, Interactiveness, Practical knowledge, Logical thinking -> Job offer) and derive version space."},

    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M3", "q": "5a", "marks": 8, "topic": "Types of Regression & Limitations", "text": "Show the different types of regression method and list out its limitation."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M3", "q": "5b", "marks": 12, "topic": "Weighted k-NN Numerical", "text": "Apply weighted k-NN algorithm using the 8-row student dataset to classify test set data (7.6, 60, 8) where K=3."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M3", "q": "6a", "marks": 8, "topic": "Decision Tree Structure, Advantages & Disadvantages", "text": "Describe decision tree learning with its structure, advantages and disadvantages."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M3", "q": "6b", "marks": 12, "topic": "ID3 / Decision Tree Numerical (Job Offer)", "text": "Assess student's performance during course of study (10 instances: CGPA, Interactions, Practical Knowledge, Communication skills -> Job offer) using decision tree."},

    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M4", "q": "7a", "marks": 10, "topic": "Perceptron Model & Algorithm", "text": "Explain the perceptron model with neat diagram and algorithm."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M4", "q": "7b", "marks": 10, "topic": "Naive Bayes Numerical (Job Offer)", "text": "Assess a student performance using Naive Bayes algorithm with the dataset provided in Q.6(b). Predict whether a student gets a job offer or not."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M4", "q": "8a", "marks": 10, "topic": "Types of Artificial Neural Networks", "text": "Explain the different types of artificial neural network with diagram."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M4", "q": "8b", "marks": 10, "topic": "Perceptron AND-Gate Numerical", "text": "Perceptron Boolean AND with initial w1=0.3, w2=0.2, lr=0.2, bias theta=0.4, binary step f(x) >= 0 -> 1 else 0; update weights until desired output."},

    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M5", "q": "9a", "marks": 6, "topic": "Classification vs Clustering, Applications & Challenges", "text": "What is difference between classification and clustering? Write down its applications and challenges."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M5", "q": "9b", "marks": 6, "topic": "Mean Shift Clustering", "text": "Write short notes on mean shift clustering."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M5", "q": "9c", "marks": 8, "topic": "Single Linkage Hierarchical Clustering Numerical", "text": "Consider array of points {(1,4),(2,8),(5,10),(12,18),(14,28)}. Apply single linkage algorithm."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M5", "q": "10a", "marks": 6, "topic": "Reinforcement vs Supervised Learning", "text": "Write down the difference between Reinforcement and supervised learning."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M5", "q": "10b", "marks": 6, "topic": "MDP & Multi-Arm Bandit Problem", "text": "Explain concepts of Markov decision process and multiarm Bandit problem."},
    {"paper": "ml1.pdf", "code": "BIC703", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M5", "q": "10c", "marks": 8, "topic": "Chebyshev Distance Numerical", "text": "What is chebyshev distance? Find out the distance if coordinates are (0, 3) and (5, 8)."},

    # --- TIER 1: BIC703 June/July 2026 (ml2.pdf) ---
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M1", "q": "1a", "marks": 8, "topic": "Definition & Types of Machine Learning", "text": "Define Machine Learning. Explain different types of Machine Learning."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M1", "q": "1b", "marks": 8, "topic": "Big Data Elements & Types", "text": "Explain the elements of Bigdata and its types."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M1", "q": "1c", "marks": 4, "topic": "Need / Importance of Machine Learning", "text": "Explain with examples why Machine Learning is important."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M1", "q": "2a", "marks": 8, "topic": "Descriptive Statistics & Data Types", "text": "What is Descriptive Statistics? Explain its data types."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M1", "q": "2b", "marks": 8, "topic": "Central Tendency & Dispersion", "text": "Explain Central Tendency and Dispersion in data visualization."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M1", "q": "2c", "marks": 4, "topic": "Univariate Data Analysis", "text": "Mention the key aspects of Univariate Data Analysis."},

    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M2", "q": "3a", "marks": 8, "topic": "Univariate vs Bivariate vs Multivariate Data", "text": "Distinguish between Univariate, Bi-Variate and Multivariate data with suitable example."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M2", "q": "3b", "marks": 8, "topic": "Feature Engineering & Dimensionality Reduction", "text": "Explain how feature engineering and dimensionality reduction together can improve model training speed and accuracy."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M2", "q": "3c", "marks": 4, "topic": "Instance-based vs Model-based Learning", "text": "Differentiate between instance based Learning and model based Learning."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M2", "q": "4a", "marks": 8, "topic": "Mean, Correlation & Simple Linear Regression Numerical", "text": "Hours studied X={2,4,6,8}, Marks Y={60,70,85,95}: mean, correlation r, linear regression Y on X, predict X=5."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M2", "q": "4b", "marks": 8, "topic": "LU Decomposition Numerical", "text": "Solve the LU decomposition using Gaussian elimination for A=[[1,2,4],[3,3,2],[3,4,2]]. Verify the results."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M2", "q": "4c", "marks": 4, "topic": "Dimensionality Reduction Purpose", "text": "What is dimensionality reduction and why it is used in Machine Learning."},

    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M3", "q": "5a", "marks": 8, "topic": "k-NN Principle, Advantages & Limitations", "text": "Explain the principle of K-NN Learning. Mention advantages and limitation of this approach."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M3", "q": "5b", "marks": 8, "topic": "Locally Weighted Regression (LWR)", "text": "Explain how the hypothesis function and cost function are adapted in LWR and describe the role of Nearest neighbors in this method."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M3", "q": "5c", "marks": 4, "topic": "Entropy & Information Gain", "text": "Define the terms: i) Entropy ii) Information Gain."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M3", "q": "6a", "marks": 8, "topic": "Locally Weighted Regression Numerical", "text": "Consider simple examples (Salary in Lakhs vs Expenditure in thousands: (5,25),(1,5),(2,7),(1,8)). Apply Locally Weighted regression."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M3", "q": "6b", "marks": 8, "topic": "Weighted 3-NN Numerical", "text": "Given training data {(1,2,Yes),(2,3,Yes),(3,3,No),(5,1,No)}, use weighted 3-NN with inverse distance weighting to classify query X=(2,2)."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M3", "q": "6c", "marks": 4, "topic": "Logistic Regression", "text": "Explain briefly Logistic Regression."},

    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M4", "q": "7a", "marks": 8, "topic": "Bayes Theorem Numerical (Volleyball)", "text": "50 players: 10% school A fall sick, 5% school B fall sick, 60% from A, 40% from B. Find P(A | sick)."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M4", "q": "7b", "marks": 8, "topic": "Probability-based Learning & Bayes Theorem", "text": "What is the probability based Learning in Machine Learning? Explain how Bayes theorem are used in this approach."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M4", "q": "7c", "marks": 4, "topic": "MAP Rule in Bayes Classification", "text": "What is the MAP rule in Bayes classification?"},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M4", "q": "8a", "marks": 8, "topic": "Activation Functions in ANN", "text": "Explain types of Activation Function in ANN."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M4", "q": "8b", "marks": 8, "topic": "Types of Artificial Neural Networks", "text": "Explain different types of ANN."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M4", "q": "8c", "marks": 4, "topic": "Perceptron Learning Theory", "text": "Explain briefly Perceptron Learning Theory."},

    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M5", "q": "9a", "marks": 8, "topic": "Dendrogram & Hierarchical Clustering", "text": "Draw a Dendrogram and explain how cluster are formed using hierarchical clustering."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M5", "q": "9b", "marks": 8, "topic": "Cluster Evaluation & Importance", "text": "What is cluster evaluation in Machine Learning? Explain its importance."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M5", "q": "9c", "marks": 4, "topic": "Clustering Significance", "text": "What is clustering in Machine Learning? Explain its significations."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M5", "q": "10a", "marks": 8, "topic": "Components of Reinforcement Learning", "text": "List and explain main components of a Reinforcement Learning system."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M5", "q": "10b", "marks": 8, "topic": "Markov Property in RL", "text": "Explain the Markov property in the context of reinforcement learning."},
    {"paper": "ml2.pdf", "code": "BIC703", "tier": 1, "exam": "June/July 2026", "module": "M5", "q": "10c", "marks": 4, "topic": "Model-based vs Model-free RL", "text": "Differentiate between Model-based and Model-free reinforcement learning method."},

    # --- TIER 2: BCS602 Supplementary (strictly filtered to BIC703 syllabus scope) ---
    # Model QP
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M1", "q": "1a", "marks": 10, "topic": "ML Definition & Relation to Other Fields", "text": "Define Machine Learning. Explain its relationship to other fields with diagram."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M1", "q": "1b", "marks": 10, "topic": "Types of Machine Learning", "text": "Explain different types of machine learning with a diagram."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M1", "q": "2a", "marks": 10, "topic": "Big Data 6V's", "text": "Define data. Explain 6V's of Big Data."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M1", "q": "2b", "marks": 10, "topic": "Data Preprocessing", "text": "Explain data preprocessing with an example."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M2", "q": "3a", "marks": 12, "topic": "PCA Numerical", "text": "Apply and explain PCA for data points (2,6) and (1,7) and prove that PCA works."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M2", "q": "3b", "marks": 8, "topic": "Discrete & Continuous Probability Distributions", "text": "Explain continuous and discrete probability distributions."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M2", "q": "4a", "marks": 10, "topic": "Design a Learning System (Chess)", "text": "Design a learning system for chess game."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M2", "q": "4b", "marks": 10, "topic": "Candidate Elimination Numerical", "text": "Explain and apply candidate elimination algorithm for the given dataset."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M3", "q": "5a", "marks": 10, "topic": "LWR vs Linear Regression & Multiple Linear vs Logistic Regression", "text": "Distinguish between i. LWR and Linear regression ii. Multiple linear regression and Logistic regression."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M3", "q": "5b", "marks": 10, "topic": "Weighted k-NN Numerical", "text": "Apply weighted KNN algorithm using given dataset to classify (7.6, 60, 8) where k=3."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M3", "q": "6a", "marks": 14, "topic": "ID3 Entropy & Information Gain Numerical", "text": "Make use of entropy and information gain to discover the root node using ID3 algorithm."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M3", "q": "6b", "marks": 6, "topic": "Decision Tree Structure, Advantages & Disadvantages", "text": "Analyze decision tree learning with its structure, advantages, and disadvantages."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M4", "q": "7a", "marks": 8, "topic": "Bayes Theorem, hML & hMAP", "text": "Define prior probability. Explain Bayes theorem, hML and hMAP with an example."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M4", "q": "7b", "marks": 12, "topic": "Naive Bayes for Continuous Attributes", "text": "Analyze student performance using Naive Bayes algorithm for continuous attribute (predict job offer)."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M4", "q": "8a", "marks": 10, "topic": "Types of Artificial Neural Networks", "text": "Analyze different types of artificial neural network with diagram."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M4", "q": "8b", "marks": 10, "topic": "Activation Functions in ANN", "text": "Define activation function. Explain different types of activation function."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M5", "q": "9a", "marks": 10, "topic": "Grid-based Clustering (CLIQUE)", "text": "Analyze Grid based approach and mention the steps of CLIQUE."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M5", "q": "9b", "marks": 10, "topic": "K-Means Clustering Numerical", "text": "Apply k-means clustering algorithm for {(2,4),(4,6),(6,8),(10,4),(12,4)} with initial seeds objects 2 and 5."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M5", "q": "10a", "marks": 10, "topic": "RL Characteristics, Applications & Challenges", "text": "Determine characteristics, application and challenges of reinforcement learning."},
    {"paper": "BCS602 Model question paper.pdf", "code": "BCS602", "tier": 2, "exam": "Model QP", "module": "M5", "q": "10b", "marks": 10, "topic": "Components of Reinforcement Learning", "text": "Analyze components of reinforcement learning with a diagram."},

    # June-July.2025 - BCS602.pdf
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M1", "q": "1a", "marks": 7, "topic": "Tom Mitchell Definition & Challenges of ML", "text": "State Tom Mitchell's definition of machine learning. List and explain challenges of ML."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M1", "q": "1b", "marks": 7, "topic": "Univariate Data Visualization Aids", "text": "List and explain visualization aids available for univariate data analysis with example."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M1", "q": "1c", "marks": 6, "topic": "Quartiles & IQR Numerical", "text": "For patients age list {12, 14, 19, 22, 24, 26, 28, 31, 34}, find the IQR."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M1", "q": "2a", "marks": 7, "topic": "Machine Learning Process", "text": "Explain in detail the machine learning process with a neat diagram."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M1", "q": "2b", "marks": 7, "topic": "Data Preprocessing (Missing Data)", "text": "Explain data preprocessing with measures to solve the problem of missing data."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M1", "q": "2c", "marks": 6, "topic": "5-Point Summary & Box Plot Numerical", "text": "Find the 5-point summary of {13, 11, 2, 3, 4, 8, 9} and plot the box plot."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M2", "q": "3a", "marks": 10, "topic": "PCA Numerical", "text": "Let data points be (2,6) and (1,7). Apply PCA and find transformed data."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M2", "q": "3b", "marks": 10, "topic": "Candidate Elimination Numerical", "text": "Apply candidate elimination algorithm on Table Q.3(b) to obtain complete version space."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M2", "q": "4a", "marks": 10, "topic": "SVD Numerical", "text": "Find Singular Value Decomposition (SVD) of matrix A=[[1,2],[4,9]]."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M2", "q": "4b", "marks": 10, "topic": "Find-S Numerical (EnjoySport)", "text": "Write Find-S algorithm and apply to EnjoySport dataset."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M3", "q": "5a", "marks": 6, "topic": "k-NN Numerical", "text": "Apply k-NN for 8-row student dataset, test instance (6.1, 40, 5), K=3."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M3", "q": "5b", "marks": 7, "topic": "Types of Regression & Limitations", "text": "Explain types of regression methods and limitations of regression methods."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M3", "q": "5c", "marks": 7, "topic": "Decision Tree Structure & ID3 Procedure", "text": "Explain structure of decision tree and write procedure to construct decision tree using ID3."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M3", "q": "6a", "marks": 7, "topic": "Nearest Centroid Classifier Numerical", "text": "Write nearest centroid classifier algorithm and apply to test instance (6, 5)."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M3", "q": "6b", "marks": 6, "topic": "Regression vs Correlation, Causation, Linearity", "text": "Distinguish between i) Regression and correlation ii) Regression and causation iii) Linearity and non-linearity."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M3", "q": "6c", "marks": 7, "topic": "Decision Tree Advantages/Disadvantages & General Algorithm", "text": "Explain advantages and disadvantages of decision tree. Write general algorithm."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M4", "q": "7a", "marks": 10, "topic": "Naive Bayes Numerical (Stolen Car)", "text": "Using Naive Bayes classify (Red, SUV, Domestic) from 10-row stolen car dataset."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M4", "q": "7b", "marks": 10, "topic": "Artificial Neuron & ANN Structure", "text": "Explain simple model of an artificial neuron along with artificial neural network structure."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M4", "q": "8a", "marks": 10, "topic": "Bayes Theorem, MAP & ML Hypotheses", "text": "Explain Bayes theorem, MAP hypothesis and ML hypothesis in detail."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M4", "q": "8b", "marks": 10, "topic": "Activation Functions in ANN", "text": "Explain different activation functions used in artificial neural network."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M5", "q": "9a", "marks": 10, "topic": "K-Means Clustering Numerical", "text": "Cluster 5 objects {(2,4),(4,6),(6,8),(10,4),(12,4)} using K-Means with seeds (4,6) and (12,4)."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M5", "q": "9b", "marks": 10, "topic": "Components of Reinforcement Learning", "text": "Explain the various components of reinforcement learning."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M5", "q": "10a", "marks": 4, "topic": "Manhattan & Chebyshev Distance Numerical", "text": "Find Manhattan and Chebyshev distance between (0, 3) and (5, 8)."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M5", "q": "10b", "marks": 6, "topic": "Mean Shift Clustering", "text": "Explain the mean shift clustering algorithm."},
    {"paper": "June-July.2025 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "June/July 2025", "module": "M5", "q": "10c", "marks": 10, "topic": "RL Characteristics, Challenges & Applications", "text": "List and explain i) Characteristics ii) Challenges iii) Applications of RL."},

    # June-July.2025 Make-Up Exam
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M1", "q": "1a", "marks": 10, "topic": "Knowledge Pyramid", "text": "Illustrate the knowledge pyramid and distinguish Data, Information, Knowledge and Intelligence."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M1", "q": "1b", "marks": 10, "topic": "Descriptive Statistics & Data Types", "text": "Discuss descriptive statistics and fundamental concepts of data types based on variables."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M1", "q": "2a", "marks": 10, "topic": "Need & Types of ML", "text": "Why is ML needed for business organization? List out and explain types of ML."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M1", "q": "2b", "marks": 10, "topic": "Central Tendency & Dispersion", "text": "Define Central Tendency, measures of central tendencies, and importance of dispersion."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M2", "q": "3a", "marks": 10, "topic": "Gaussian Elimination Numerical", "text": "Row operations in Gaussian Elimination and solve 2x1+4x2=6, 4x1+3x2=7."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M2", "q": "3b", "marks": 10, "topic": "Find-S Numerical", "text": "Apply Find-S on 4-instance student job-offer dataset."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M2", "q": "4a", "marks": 10, "topic": "Candidate Elimination Numerical", "text": "Generate version space for the same 4-instance training dataset."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M2", "q": "4b", "marks": 10, "topic": "Model Selection & ML Process", "text": "Four basic steps in ML process, model performance vs complexity, model selection approaches."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M3", "q": "5a", "marks": 10, "topic": "k-NN Numerical", "text": "Classify (6.1, 40, 5) with K=3 using 8-row student dataset."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M3", "q": "5b", "marks": 10, "topic": "Types of Regression & Limitations", "text": "List and explain various types of regression methods and limitations."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M3", "q": "6a", "marks": 10, "topic": "Weighted k-NN Numerical", "text": "Use weighted k-NN to classify (7.6, 60, 8), K=3."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M3", "q": "6b", "marks": 10, "topic": "Decision Tree Structure, Advantages & Disadvantages", "text": "How structure of decision tree helps classify instance; advantages and disadvantages."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M4", "q": "7a", "marks": 10, "topic": "Biological vs Artificial Neuron (McCulloch-Pitts)", "text": "Compare biological neuron and artificial neuron. Illustrate McCulloch & Pitts mathematical model."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M4", "q": "7b", "marks": 10, "topic": "Probability-based Learning, MAP & ML", "text": "Explain probabilistic-based learning, MAP and ML hypotheses."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M4", "q": "8a", "marks": 10, "topic": "Activation Functions in ANN", "text": "Define activation function; list linear and nonlinear activation functions and explain any two."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M4", "q": "8b", "marks": 10, "topic": "ANN Structure & Types", "text": "Illustrate ANN structure. List and explain types of ANNs."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M5", "q": "9a", "marks": 10, "topic": "Classification vs Clustering, Applications & Challenges", "text": "Define & distinguish classification and clustering; applications and challenges."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M5", "q": "9b", "marks": 10, "topic": "K-Means Clustering Numerical", "text": "Cluster 5 objects using K-means with seeds (4,6) and (12,4)."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M5", "q": "10a", "marks": 10, "topic": "RL vs Supervised/Unsupervised & Components", "text": "How RL differs from supervised and unsupervised learning; components of RL."},
    {"paper": "June-July.2025 - BCS602 Make-Up Exam.pdf", "code": "BCS/BIS602", "tier": 2, "exam": "June/July 2025 Make-Up", "module": "M5", "q": "10b", "marks": 10, "topic": "Q-Learning vs SARSA", "text": "Elucidate Q-Learning algorithm. How is Q-Learning different from SARSA Learning?"},

    # Dec.2025-Jan.2026 - BCS602.pdf (filtered to BIC703 modules)
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M1", "q": "1a", "marks": 6, "topic": "Machine Learning Process & Applications", "text": "Explain ML process and its applications with suitable diagram."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M2", "q": "1b", "marks": 8, "topic": "Dimensionality Reduction Purpose", "text": "Explain purpose of dimensionality reduction and importance in ML (appeared in BCS602 M1; mapped to BIC703 M2)."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M1", "q": "1c", "marks": 6, "topic": "Min-Max Scaling, Z-Score, Mean, SD, Median, Dispersion", "text": "Short notes on Min-Max Scaling, Z-score, Mean, Standard Deviation, Median, Dispersion."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M1", "q": "2a", "marks": 6, "topic": "Big Data Elements, Data Types & Analytics", "text": "Explain elements of Big Data, data types, and Big Data analytics in relation to ML."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M1", "q": "2b", "marks": 8, "topic": "Data Collection & Data Preprocessing", "text": "Explain data collection and data preprocessing."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M1", "q": "2c", "marks": 6, "topic": "Noise & Outlier Removal", "text": "Explain removal of noise or outlier data with suitable example."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M2", "q": "3a", "marks": 10, "topic": "Gaussian Elimination Numerical", "text": "Explain Gaussian Elimination and solve x+y+z=2, x+2y+3z=5, 2x+3y+4z=11."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M1", "q": "3b", "marks": 4, "topic": "Types of Machine Learning", "text": "Explain Types of ML (appeared in BCS602 M2; mapped to BIC703 M1)."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M2", "q": "3c", "marks": 6, "topic": "PCA Algorithm", "text": "Illustrate PCA, why it is important, and write the PCA algorithm."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M2", "q": "4a", "marks": 10, "topic": "Find-S Numerical (Elephant)", "text": "Solve 5-instance Elephant dataset using Find-S algorithm."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M2", "q": "4b", "marks": 4, "topic": "Discrete Probability Distributions", "text": "Short note on Binomial, Poisson, and Bernoulli distributions."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M2", "q": "4c", "marks": 6, "topic": "LU Decomposition Numerical", "text": "Explain LU Decomposition and solve A=[[2,3,1],[4,7,3],[6,18,5]]."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M3", "q": "5a", "marks": 10, "topic": "k-NN Numerical (KPSC)", "text": "KPSC exam k-NN classification for (7, 6, 4), K=3."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M3", "q": "5b", "marks": 10, "topic": "LWR, Logistic Regression & Nearest Centroid", "text": "Explain Locally Weighted Regression, Logistic Regression and Nearest Centroid Classifier."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M3", "q": "6a", "marks": 10, "topic": "Linear & Polynomial Regression Numerical", "text": "Explain Linear & Polynomial Regression and predict 7th week sales from {(1,1.2),(2,1.8),(3,2.6),(4,3.2),(5,3.8)}."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M3", "q": "6b", "marks": 10, "topic": "ID3 Numerical (Profit Up/Down)", "text": "Explain ID3 algorithm and solve 10-row (Age, Competition, Type -> Profit) dataset."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M4", "q": "7a", "marks": 8, "topic": "Bayes Theorem & Bayes Optimal Classifier", "text": "Explain Bayes Theorem and Bayes optimal classifier."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M4", "q": "7b", "marks": 12, "topic": "Naive Bayes Numerical (Fruit)", "text": "Explain Naive Bayes and classify fruit={yellow, sweet, long} from Orange/Banana/Others counts."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M4", "q": "8a", "marks": 8, "topic": "Perceptron & Types of ANN", "text": "Note on i) Perceptron ii) Different types of ANN with suitable diagram."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M4", "q": "8b", "marks": 12, "topic": "ANN Node Structure & Activation Functions", "text": "Explain ANN node structure and all its associated activation functions with mathematical notations."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M5", "q": "9a", "marks": 6, "topic": "Clustering vs Classification", "text": "Short note on clustering and classification with advantages and disadvantages."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M5", "q": "9b", "marks": 6, "topic": "Proximity Measures", "text": "Explain the proximity measures."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M5", "q": "9c", "marks": 8, "topic": "Mean Shift Clustering Numerical", "text": "Explain Mean Shift Clustering and solve P1(1,1)..P6(8,9), start P1(1,1), radius=4, stop<0.01."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M5", "q": "10a", "marks": 12, "topic": "K-Means Clustering Numerical", "text": "Explain K-Means and cluster 7 points A..G with K=2."},
    {"paper": "Dec.2025- Jan.2026 - BCS602.pdf", "code": "BCS602", "tier": 2, "exam": "Dec.2025/Jan.2026 (BCS602)", "module": "M5", "q": "10b", "marks": 8, "topic": "Monte Carlo, TD Learning, Q-Learning & SARSA", "text": "Short note on Monte Carlo, Temporal Difference learning, Q-learning and SARSA learning."},
]

def build_pyq_map():
    by_module = defaultdict(list)
    topic_stats = defaultdict(lambda: {"tier1_count": 0, "tier2_count": 0, "tier1_marks": 0, "tier2_marks": 0, "tags": []})

    for q in QUESTIONS:
        by_module[q["module"]].append(q)
        key = (q["module"], q["topic"])
        tag = f"[{q['code']} {q['exam']} Q.{q['q']} / {q['marks']}M]"
        if q["tier"] == 1:
            topic_stats[key]["tier1_count"] += 1
            topic_stats[key]["tier1_marks"] += q["marks"]
        else:
            topic_stats[key]["tier2_count"] += 1
            topic_stats[key]["tier2_marks"] += q["marks"]
        topic_stats[key]["tags"].append(tag)

    ranked = defaultdict(list)
    for (mod, topic), st in topic_stats.items():
        # Priority score strongly favors Tier 1 BIC703 papers
        score = st["tier1_count"] * 100 + st["tier1_marks"] * 3 + st["tier2_count"] * 15 + st["tier2_marks"]
        ranked[mod].append({
            "topic": topic,
            "priority_score": score,
            "tier1_count": st["tier1_count"],
            "tier1_marks": st["tier1_marks"],
            "tier2_count": st["tier2_count"],
            "tier2_marks": st["tier2_marks"],
            "pyq_tags": st["tags"],
        })

    for mod in ranked:
        ranked[mod].sort(key=lambda x: (-x["priority_score"], -x["tier1_marks"]))

    out = {
        "syllabus": SYLLABUS_MODULES,
        "papers": PYQ_PAPERS,
        "priority_ranked_topics": dict(ranked),
        "questions_by_module": dict(by_module),
    }
    with open("pyq_map.json", "w") as f:
        json.dump(out, f, indent=2)

    print("Generated pyq_map.json")
    for mod in sorted(ranked):
        print(f"\n=== {mod} Top Priority Topics ===")
        for item in ranked[mod][:6]:
            print(f"  [score={item['priority_score']:3d} | T1={item['tier1_count']}({item['tier1_marks']}M) T2={item['tier2_count']}({item['tier2_marks']}M)] {item['topic']}")

if __name__ == "__main__":
    build_pyq_map()
