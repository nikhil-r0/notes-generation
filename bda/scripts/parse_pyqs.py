"""
Parse and map all PYQ papers in pyqs/ to the BCS714D (Big Data Analytics) syllabus.
Prioritizes Tier 1 (BCS714D) papers, keeps Tier 2 (BAD601/BIS701) papers filtered
strictly to BCS714D syllabus scope, emits pyq_map.json, and generates
sections/m{M}_index.tex cross-reference tables.
"""

import json
import os
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SECTIONS_DIR = BASE_DIR / "sections"

SYLLABUS_MODULES = {
    "M1": {
        "title": "Big Data & Big Data Analytics",
        "chapters": "TB1: Ch 1 (1.1), Ch 2 (2.1--2.5, 2.7, 2.9--2.11), Ch 3 (3.2, 3.5, 3.8, 3.12--3.14), Ch 4 (4.1--4.2)",
    },
    "M2": {
        "title": "Introduction to Hadoop & MapReduce Programming",
        "chapters": "TB1: Ch 5 (5.1--5.8, 5.10--5.12), Ch 8 (8.1--8.8)",
    },
    "M3": {
        "title": "Introduction to MongoDB",
        "chapters": "TB1: Ch 6 (6.1--6.5)",
    },
    "M4": {
        "title": "Introduction to Hive & Pig",
        "chapters": "TB1: Ch 9 (9.1--9.6, 9.8), Ch 10 (10.1--10.15, 10.22)",
    },
    "M5": {
        "title": "Spark, Text Mining, Web Content & Link Analytics",
        "chapters": "TB2: Ch 5 (5.2, 5.3), Ch 9 (9.1--9.4 ONLY)",
    },
}

PYQ_PAPERS = [
    {"file": "bda3.pdf", "subject_code": "BCS714D", "exam": "Dec.2025/Jan.2026", "tier": 1, "status": "primary"},
    {"file": "bda1.pdf", "subject_code": "BCS714D", "exam": "June/July 2026", "tier": 1, "status": "primary"},
    {"file": "bda2.pdf", "subject_code": "BCS714D", "exam": "June/July 2026 Makeup", "tier": 1, "status": "primary"},
    {"file": "BDA601-model-set-1-paper (1).pdf", "subject_code": "BAD601", "exam": "Model QP", "tier": 2, "status": "supplementary"},
    {"file": "BDA601-model-set-1-paper (2).pdf", "subject_code": "BAD601/BDS601", "exam": "June/July 2025", "tier": 2, "status": "supplementary"},
    {"file": "BIS701-dec-2025-jan-2026-solution.pdf", "subject_code": "BIS701", "exam": "Dec.2025/Jan.2026 (Scheme)", "tier": 2, "status": "supplementary_with_scheme"},
]

CANONICAL_QUESTIONS = {
    "M1": [
        ("m1_q01", "Classification of Digital Data (Structured, Semi-Structured, Unstructured)", "TB1 1.1", 10),
        ("m1_q02", "Characteristics of Data & Techniques for Dealing with Unstructured Data", "TB1 2.1, 1.1.3", 10),
        ("m1_q03", "Evolution, Definition & Characteristics of Big Data (3Vs / 5Vs)", "TB1 2.2--2.4", 10),
        ("m1_q04", "Why Big Data & Challenges with Big Data", "TB1 2.5, 2.7", 10),
        ("m1_q05", "Traditional BI vs. Big Data, Typical Data Warehouse & Hadoop Environments", "TB1 2.9--2.11", 10),
        ("m1_q06", "Big Data Analytics: Definition, Classification (4 Types + First School) & Growth (1.0--3.0)", "TB1 3.2, 3.5, 3.5.1", 10),
        ("m1_q07", "Importance of BDA (4-Quadrant) & Big Data Environment Terminologies (SMP, MPP, Shared-Nothing)", "TB1 3.8, 3.12", 10),
        ("m1_q08", "CAP Theorem (Brewer's Theorem) & BASE Properties", "TB1 3.12, 3.13", 10),
        ("m1_q09", "NoSQL (Features, Advantages, 4 Types) & NewSQL", "TB1 4.1, 3.12", 10),
        ("m1_q10", "Hadoop Overview, Ecosystem Components & Top Analytical Tools", "TB1 4.2, 3.14", 10),
    ],
    "M2": [
        ("m2_q01", "Introducing Hadoop, Why Hadoop, Why Not RDBMS & RDBMS vs. Hadoop", "TB1 5.1--5.4", 10),
        ("m2_q02", "History of Hadoop, Hadoop Overview, Components & Why Popular", "TB1 5.5--5.7", 10),
        ("m2_q03", "Use Case of Hadoop: ClickStream Data Analysis", "TB1 5.8", 8),
        ("m2_q04", "HDFS Architecture, Daemons, Blocks, Rack Awareness & Limitations/Solutions", "TB1 5.10.1", 10),
        ("m2_q05", "Anatomy of HDFS File Read and File Write Operations", "TB1 5.10.2--5.10.4", 10),
        ("m2_q06", "HDFS Shell Commands & File Management Operations", "TB1 5.10.5", 10),
        ("m2_q07", "Processing Data with Hadoop & YARN Architecture (Daemons & Execution Model)", "TB1 5.11--5.12", 10),
        ("m2_q08", "Introduction to MapReduce Programming, Daemons & Execution Pipeline", "TB1 8.1", 10),
        ("m2_q09", "Roles of Mapper, Reducer, Combiner & Partitioner", "TB1 8.2--8.5", 10),
        ("m2_q10", "MapReduce WordCount, Searching & Sorting (Student Name Sort)", "TB1 8.1--8.7", 10),
        ("m2_q11", "Compression in Hadoop MapReduce", "TB1 8.8", 8),
    ],
    "M3": [
        ("m3_q01", "What is MongoDB, Why MongoDB & Characteristics", "TB1 6.1--6.2", 10),
        ("m3_q02", "RDBMS vs. MongoDB Terminologies & Generating a Unique Key (ObjectId)", "TB1 6.3, 6.5", 10),
        ("m3_q03", "Data Types in MongoDB & Database/Collection Creation and Dropping", "TB1 6.4--6.5", 10),
        ("m3_q04", "MongoDB CRUD Operations: Insert, Save, Update, Remove, Arrays & NULL", "TB1 6.5", 10),
        ("m3_q05", "MongoDB Query Language: find(), pretty(), Operators, Regex & Projections", "TB1 6.5", 10),
        ("m3_q06", "Query Modifiers (count, sort, limit, skip), Cursors & Indexes", "TB1 6.5", 10),
        ("m3_q07", "Aggregation Framework (aggregate()) & MapReduce in MongoDB", "TB1 6.5", 10),
        ("m3_q08", "Replication, Sharding & mongoimport / mongoexport Commands", "TB1 6.5", 10),
    ],
    "M4": [
        ("m4_q01", "What is Hive, Features, Main Tasks & Hive Data Units", "TB1 9.1--9.2", 10),
        ("m4_q02", "Hive Architecture & Metastore Configurations (Embedded, Local, Remote)", "TB1 9.3", 10),
        ("m4_q03", "Hive Data Types, File Formats (TextFile, SequenceFile, RCFile) & RCFile Implementation", "TB1 9.4, 9.6", 10),
        ("m4_q04", "Hive Query Language (HQL): DDL, DML, Partitioning & Bucketing", "TB1 9.5.1--9.5.7", 10),
        ("m4_q05", "Hive Views, Subqueries & User-Defined Functions (UDFs)", "TB1 9.5.8--9.5.9, 9.8", 8),
        ("m4_q06", "What is Pig, Key Features, Anatomy of Pig & Pig on Hadoop (ETL)", "TB1 10.1--10.3", 10),
        ("m4_q07", "Pig Philosophy & Use Case for Pig", "TB1 10.4--10.5", 8),
        ("m4_q08", "Pig Latin Overview, Data Types (Scalar + Tuple/Bag/Map) & Execution Modes", "TB1 10.6--10.9, 10.13", 10),
        ("m4_q09", "Pig HDFS Commands & Relational Operators (FILTER, FOREACH, GROUP, JOIN, ORDER)", "TB1 10.10--10.11", 10),
        ("m4_q10", "Pig Eval Functions, PiggyBank, Pig UDFs & Pig vs. Hive", "TB1 10.12, 10.14--10.15, 10.22", 10),
    ],
    "M5": [
        ("m5_q01", "Apache Spark: Main Features, Architecture & 5-Layer Spark Software Stack", "TB2 5.2", 10),
        ("m5_q02", "Data Analysis with Spark: Spark SQL, DataFrames, Python/Pandas & WordCount", "TB2 5.3", 10),
        ("m5_q03", "Text Mining: Definition, Process Phases & Text Mining Challenges", "TB2 9.1--9.2.1", 10),
        ("m5_q04", "Text Classification: Naive Bayes Classifier & Support Vector Machines (SVM)", "TB2 9.2.2--9.2.3", 10),
        ("m5_q05", "Web Data Features, Web Mining Taxonomy & Web Content Mining", "TB2 9.3.1--9.3.2", 10),
        ("m5_q06", "Web Usage Mining: Three Phases, Preprocessing & Mining Tasks", "TB2 9.3.3", 10),
        ("m5_q07", "PageRank Algorithm: Authority Formulation & Iterative Computation", "TB2 9.4.1, 9.4.3", 10),
        ("m5_q08", "Structure of Web (Bow-Tie Graph), Topic-Sensitive PageRank & Link Spam", "TB2 9.4.2, 9.4.4", 10),
        ("m5_q09", "Hubs and Authorities (HITS), Web Communities & Limitations of Link Analysis", "TB2 9.4.5--9.4.7", 10),
    ],
}

# Verified catalog extracted from OCR/text of all 6 papers in pyqs/
QUESTIONS = [
    # ==================== TIER 1: BCS714D Dec.2025/Jan.2026 (bda3.pdf) ====================
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M1", "q": "1a", "marks": 10, "target": "m1_q06", "text": "Define Big Data Analytics. Explain classification of analytics."},
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M1", "q": "1b", "marks": 10, "target": "m1_q07", "text": "List and explain the terminologies used in Big Data Environments."},
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M1", "q": "2a", "marks": 10, "target": "m1_q10", "text": "Explain Hadoop ecosystem with a neat diagram."},
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M1", "q": "2b", "marks": 10, "target": "m1_q09", "text": "What is NoSQL? Explain the different types of NoSQL databases with an example."},

    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M2", "q": "3a", "marks": 10, "target": "m2_q04", "text": "With a neat diagram explain Hadoop Distributed File System architecture."},
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M2", "q": "3b", "marks": 10, "target": "m2_q06", "text": "Give the HDFS commands for: root ls, mkdir sample, copyToLocal, cat."},
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M2", "q": "4a", "marks": 10, "target": "m2_q05", "text": "Explain anatomy of HDFS file read and write."},
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M2", "q": "4b", "marks": 10, "target": "m2_q07", "text": "With a neat diagram, demonstrate YARN architecture."},

    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M3", "q": "5a", "marks": 10, "target": "m3_q03", "text": "What is MongoDB? Explain creation of database, dropping of database and datatypes of MongoDB."},
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M3", "q": "5b", "marks": 10, "target": "m3_q06", "text": "Write MongoDB commands: count students, first 3 grade VII, sort asc, skip 2, sort desc."},
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M3", "q": "6a", "marks": 10, "target": "m3_q07", "text": "Demonstrate i) Aggregate function with examples ii) MapReduce function in MongoDB with examples."},
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M3", "q": "6b", "marks": 10, "target": "m3_q04", "text": "Demonstrate Save(), Find(), Update(), Insert() methods with an example for each."},

    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M4", "q": "7a", "marks": 10, "target": "m4_q02", "text": "What is Hive? Explain Hive architecture with a neat diagram."},
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M4", "q": "7b", "marks": 5, "target": "m4_q04", "text": "Explain bucketing with an example."},
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M4", "q": "7c", "marks": 5, "target": "m4_q06", "text": "What is Pig? Explain the key features of Pig."},
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M4", "q": "8a", "marks": 10, "target": "m4_q07", "text": "Explain the anatomy of Pig, Pig philosophy and execution modes of Pig."},
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M4", "q": "8b", "marks": 10, "target": "m4_q09", "text": "Explain any five relational operators of Pig with an example."},

    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M5", "q": "9a", "marks": 10, "target": "m5_q01", "text": "Explain the five layer architecture for running applications using Spark stack."},
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M5", "q": "9b", "marks": 10, "target": "m5_q01", "text": "Explain the main features of Spark with a neat diagram."},
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M5", "q": "10a", "marks": 10, "target": "m5_q03", "text": "Define text mining. With a neat diagram explain the text mining process."},
    {"paper": "bda3.pdf", "code": "BCS714D", "tier": 1, "exam": "Dec.2025/Jan.2026", "module": "M5", "q": "10b", "marks": 10, "target": "m5_q06", "text": "With a neat diagram, explain the three phases of web usage mining."},

    # ==================== TIER 1: BCS714D June/July 2026 (bda1.pdf) ====================
    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M1", "q": "1a", "marks": 10, "target": "m1_q03", "text": "What are the characteristics of data? Define big data and explain evolution of big data."},
    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M1", "q": "1b", "marks": 10, "target": "m1_q02", "text": "Explain the techniques for dealing with unstructured data."},
    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M1", "q": "2a", "marks": 10, "target": "m1_q08", "text": "Explain CAP Theorem. List the advantages of NoSQL."},
    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M1", "q": "2b", "marks": 10, "target": "m1_q06", "text": "Examine the growth of analytics and compare Analytics 1.0, 2.0, 3.0."},

    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M2", "q": "3a", "marks": 10, "target": "m2_q02", "text": "Explain Hadoop Components. Why Hadoop is a popular technology."},
    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M2", "q": "3b", "marks": 10, "target": "m2_q06", "text": "Give HDFS commands: root ls, mkdir sample, put local->HDFS, cat, rm directory."},
    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M2", "q": "4a", "marks": 10, "target": "m2_q07", "text": "Describe the daemons that are part of YARN architecture."},
    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M2", "q": "4b", "marks": 10, "target": "m2_q05", "text": "Discuss the anatomy of file write operations in HDFS with a diagram."},

    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M3", "q": "5a", "marks": 10, "target": "m3_q02", "text": "What is MongoDB. Explain creating/generating a unique key for i) Database ii) Collection iii) Document."},
    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M3", "q": "5b", "marks": 10, "target": "m3_q08", "text": "Examine mongoimport and mongoexport commands."},
    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M3", "q": "6a", "marks": 10, "target": "m3_q08", "text": "Explain the process of replication and sharding in MongoDB."},
    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M3", "q": "6b", "marks": 10, "target": "m3_q04", "text": "Compare how insert, delete and update statements are written in RDBMS and MongoDB."},

    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M4", "q": "7a", "marks": 10, "target": "m4_q03", "text": "Explain different Hive file formats."},
    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M4", "q": "7b", "marks": 10, "target": "m4_q01", "text": "Identify and explain Hive features and Hive Data Units."},
    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M4", "q": "8a", "marks": 10, "target": "m4_q07", "text": "What is Pig? What are its features? Explain Pig Philosophy."},
    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M4", "q": "8b", "marks": 10, "target": "m4_q09", "text": "Demonstrate relational operators in Pig with example: Filter, ForEach, GroupBy."},

    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M5", "q": "9a", "marks": 10, "target": "m5_q01", "text": "Explain the features of Spark."},
    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M5", "q": "9b", "marks": 10, "target": "m5_q01", "text": "Discuss Spark Software Stack."},
    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M5", "q": "10a", "marks": 10, "target": "m5_q05", "text": "Define Web Data. What are the features of Web Data."},
    {"paper": "bda1.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026", "module": "M5", "q": "10b", "marks": 10, "target": "m5_q03", "text": "Discuss text mining challenges."},

    # ==================== TIER 1: BCS714D June/July 2026 Makeup (bda2.pdf) ====================
    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M1", "q": "1a", "marks": 10, "target": "m1_q01", "text": "Explain the classification of digital data with appropriate examples."},
    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M1", "q": "1b", "marks": 10, "target": "m1_q04", "text": "Define Big Data. Explain the challenges of Big Data."},
    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M1", "q": "2a", "marks": 10, "target": "m1_q06", "text": "Explain the classification of analytics."},
    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M1", "q": "2b", "marks": 10, "target": "m1_q09", "text": "Explain the types of NoSQL databases."},

    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M2", "q": "3a", "marks": 10, "target": "m2_q05", "text": "Explain Hadoop anatomy of file read and anatomy of file write with appropriate figures."},
    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M2", "q": "3b", "marks": 10, "target": "m2_q06", "text": "Write HDFS commands: mkdir /projects, /projects/sales-data, ls, create report.txt, upload to HDFS."},
    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M2", "q": "4a", "marks": 10, "target": "m2_q09", "text": "Explain the chores of Mapper, Combiner, Partitioner and Reducer with an appropriate example."},
    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M2", "q": "4b", "marks": 10, "target": "m2_q10", "text": "Implement a MapReduce program to sort data by student name."},

    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M3", "q": "5a", "marks": 10, "target": "m3_q01", "text": "Define MongoDB. Explain the need of MongoDB."},
    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M3", "q": "5b", "marks": 10, "target": "m3_q03", "text": "Write MongoDB commands with syntax: create DB, drop DB, create collection, insert doc, drop collection."},
    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M3", "q": "6a", "marks": 10, "target": "m3_q08", "text": "Explain with respect to MongoDB: i) Replication ii) Sharding."},
    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M3", "q": "6b", "marks": 10, "target": "m3_q05", "text": "Implement MongoDB commands on student collection: StudName='Aryan David', projection, grade=='VII', Hobbies in ['chess','skating'], grade!='VII'."},

    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M4", "q": "7a", "marks": 10, "target": "m4_q02", "text": "Explain Hive architecture with a neat figure."},
    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M4", "q": "7b", "marks": 10, "target": "m4_q04", "text": "Explain any five Hive commands with syntax and example."},
    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M4", "q": "8a", "marks": 10, "target": "m4_q06", "text": "Explain Pig ETL processing with a neat diagram."},
    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M4", "q": "8b", "marks": 10, "target": "m4_q06", "text": "Explain the anatomy of Pig."},

    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M5", "q": "9a", "marks": 10, "target": "m5_q03", "text": "Explain phases in Text Mining process."},
    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M5", "q": "9b", "marks": 10, "target": "m5_q04", "text": "Explain the Naive Bayes classifier with an example."},
    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M5", "q": "10a", "marks": 10, "target": "m5_q05", "text": "Explain the Web Mining Taxonomy."},
    {"paper": "bda2.pdf", "code": "BCS714D", "tier": 1, "exam": "June/July 2026 Makeup", "module": "M5", "q": "10b", "marks": 10, "target": "m5_q06", "text": "Explain different phases of web usage mining."},

    # ==================== TIER 2: BAD601 Model QP (BDA601-model-set-1-paper (1).pdf) ====================
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M1", "q": "1a", "marks": 10, "target": "m1_q04", "text": "What is Big Data? Explain the challenges with Big Data."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M1", "q": "1b", "marks": 10, "target": "m1_q06", "text": "What is big data analytics? Explain classification of analytics."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M1", "q": "2a", "marks": 5, "target": "m1_q08", "text": "Explain CAP Theorem."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M1", "q": "2b", "marks": 7, "target": "m1_q09", "text": "What is NewSQL? Explain the Characteristics of NewSQL."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M1", "q": "2c", "marks": 8, "target": "m1_q10", "text": "Explain the Hadoop Ecosystem Components for Data Processing and Data Analysis."},

    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M2", "q": "3a", "marks": 8, "target": "m2_q04", "text": "With a neat diagram explain HDFS architecture."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M2", "q": "3b", "marks": 8, "target": "m2_q04", "text": "Explain HDFS Daemons."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M2", "q": "3c", "marks": 4, "target": "m2_q06", "text": "Give HDFS Commands: ls root, mkdir sample, copyFromLocal, cat."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M2", "q": "4a", "marks": 10, "target": "m2_q05", "text": "Explain anatomy of HDFS file read and write."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M2", "q": "4b", "marks": 10, "target": "m2_q10", "text": "Implement a word count program in Hadoop."},

    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M3", "q": "5a", "marks": 10, "target": "m3_q02", "text": "What is MongoDB? Why MongoDB? Illustrate Creating or Generating a Unique Key."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M3", "q": "5b", "marks": 10, "target": "m3_q07", "text": "Implement Functions: Count -- Sort -- Limit -- Skip -- Aggregate using MongoDB."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M3", "q": "6a", "marks": 10, "target": "m3_q05", "text": "Explain Save(), Find(), Pretty(), Count(), Skip() with an example for each."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M3", "q": "6b", "marks": 10, "target": "m3_q05", "text": "Students collection CRUD queries: insert, rollno 101, update Rahul Cricket->Football, delete V grade, regex /^B/."},

    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M4", "q": "7a", "marks": 4, "target": "m4_q01", "text": "What is Hive? List the features of Hive."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M4", "q": "7b", "marks": 8, "target": "m4_q03", "text": "Explain Hive File Formats."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M4", "q": "7c", "marks": 8, "target": "m4_q04", "text": "Explain bucketing with an example."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M4", "q": "8a", "marks": 4, "target": "m4_q06", "text": "What is Pig? Explain the key features of Pig."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M4", "q": "8b", "marks": 8, "target": "m4_q06", "text": "With a neat diagram explain the anatomy of Pig."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M4", "q": "8c", "marks": 8, "target": "m4_q09", "text": "Explain any five relational operators of Pig with an example for each."},

    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M5", "q": "9a", "marks": 10, "target": "m5_q01", "text": "With a neat diagram explain the main features of Spark."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M5", "q": "9b", "marks": 10, "target": "m5_q01", "text": "Explain the five layer architecture for running applications using Spark stack."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M5", "q": "10a", "marks": 10, "target": "m5_q03", "text": "With a neat diagram explain text mining process."},
    {"paper": "BDA601-model-set-1-paper (1).pdf", "code": "BAD601", "tier": 2, "exam": "Model QP", "module": "M5", "q": "10b", "marks": 10, "target": "m5_q07", "text": "Explain the PageRank algorithm using the relative authority of the parents over linked children."},

    # ==================== TIER 2: BAD601/BDS601 June/July 2025 (BDA601-model-set-1-paper (2).pdf) ====================
    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M1", "q": "1a", "marks": 10, "target": "m1_q01", "text": "Explain classification of Big Data / digital data with a diagram."},
    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M1", "q": "1b", "marks": 10, "target": "m1_q03", "text": "Define Big Data, explain its characteristics and challenges."},
    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M1", "q": "2a", "marks": 10, "target": "m1_q09", "text": "What is NoSQL? Explain different types of NoSQL database with an example."},
    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M1", "q": "2b", "marks": 10, "target": "m1_q08", "text": "Explain shared nothing architecture, CAP theorem and list its advantages."},

    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M2", "q": "3a", "marks": 10, "target": "m2_q01", "text": "Differentiate between i) RDBMS and Hadoop ii) Mapper and Reducer."},
    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M2", "q": "3b", "marks": 10, "target": "m2_q02", "text": "Identify and explain key aspects and components of Hadoop."},
    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M2", "q": "4a", "marks": 10, "target": "m2_q04", "text": "Explain Hadoop Distributed File System (HDFS) with a diagram."},
    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M2", "q": "4b", "marks": 10, "target": "m2_q10", "text": "Identify and explain different phases of map task and reduce task for the word count problem."},

    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M3", "q": "5a", "marks": 10, "target": "m3_q04", "text": "What is CRUD operation in MongoDB? Explain insert method, update on array, save method."},
    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M3", "q": "5b", "marks": 10, "target": "m3_q01", "text": "Determine and explain the characteristics of MongoDB."},
    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M3", "q": "6a", "marks": 10, "target": "m3_q07", "text": "Write short notes on i) Aggregate function ii) MapReduce function in MongoDB."},
    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M3", "q": "6b", "marks": 10, "target": "m3_q03", "text": "Determine and explain creation of database, dropping of database and datatypes of MongoDB."},

    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M4", "q": "7a", "marks": 10, "target": "m4_q01", "text": "Define Hive. Explain its main task and features."},
    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M4", "q": "7b", "marks": 10, "target": "m4_q02", "text": "Analyze Hive architecture with its diagram."},
    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M4", "q": "8a", "marks": 10, "target": "m4_q06", "text": "Define Pig. Explain its features, anatomy and philosophy."},
    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M4", "q": "8b", "marks": 10, "target": "m4_q08", "text": "Examine identifiers, keywords, data types and operators of Pig with an example."},

    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M5", "q": "9a", "marks": 10, "target": "m5_q02", "text": "Analyze Spark SQL and Pandas for data analysis."},
    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M5", "q": "9b", "marks": 10, "target": "m5_q01", "text": "Determine and explain components, features of Spark architecture."},
    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M5", "q": "10a", "marks": 10, "target": "m5_q03", "text": "Analyze different phases of text mining process with a diagram."},
    {"paper": "BDA601-model-set-1-paper (2).pdf", "code": "BAD601/BDS601", "tier": 2, "exam": "June/July 2025", "module": "M5", "q": "10b", "marks": 10, "target": "m5_q05", "text": "Identify and explain preprocessing steps, mining task for web content."},

    # ==================== TIER 2: BIS701 Dec.2025/Jan.2026 Official Scheme (filtered to BCS714D) ====================
    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M1", "q": "1a", "marks": 10, "target": "m1_q03", "scheme": "3Vs (5M) + Challenges (5M)", "text": "Describe the 3 V's of Big Data and discuss the challenges faced with Big Data."},
    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M1", "q": "1b", "marks": 10, "target": "m1_q01", "scheme": "List (2M) + Explanation (8M)", "text": "Explain the classification of digital data."},
    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M1", "q": "2a", "marks": 10, "target": "m1_q08", "scheme": "Def (2M) + SMP (4M) + CAP (4M)", "text": "Discuss Big Data Analytics and explain SMP and CAP Theorem."},
    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M1", "q": "2b", "marks": 10, "target": "m1_q09", "scheme": "Features/Adv (4M) + Types (6M)", "text": "Explain the features and advantages of NoSQL. Discuss the types of NoSQL databases."},

    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M2", "q": "3a", "marks": 10, "target": "m2_q02", "scheme": "Def (2M) + Expl (6M) + Arch (2M)", "text": "Discuss the need for Hadoop and its high-level architecture."},
    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M2", "q": "3b", "marks": 10, "target": "m2_q10", "scheme": "Def (2M) + Expl (3M) + Ex (5M)", "text": "Illustrate the MapReduce process with a word count example."},
    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M2", "q": "4a", "marks": 10, "target": "m2_q04", "scheme": "Limits (2M) + Expl (3M) + YARN (5M)", "text": "Discuss the limitations of HDFS and its solution. Explain the YARN architecture."},
    # Note: BIS701 Q4b (Matrix Multiplication in MapReduce) belongs to TB2 Ch 4, NOT BCS714D TB1 Ch 8 -> excluded from primary targets.

    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M3", "q": "5a", "marks": 10, "target": "m3_q08", "scheme": "Def (2M) + Expl (6M) + Diag (2M)", "text": "Discuss replication and sharding in MongoDB."},
    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M3", "q": "5b", "marks": 10, "target": "m3_q04", "scheme": "Def (2M) + CRUD (5M) + Ex (3M)", "text": "Illustrate the CRUD operations using MongoDB query language with examples."},
    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M3", "q": "6a", "marks": 10, "target": "m3_q06", "scheme": "2.5M each", "text": "Demonstrate Count, Limit, Sort, Skip in MongoDB query language."},
    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M3", "q": "6b", "marks": 10, "target": "m3_q06", "scheme": "2.5M each", "text": "Explain application of Cursors, Indexes, Mongo Export, Aggregate function in MongoDB."},

    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M4", "q": "7a", "marks": 10, "target": "m4_q02", "scheme": "Def (2M) + Diag/Expl (8M)", "text": "Discuss the features of Hive. Explain the Hive architecture."},
    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M4", "q": "7b", "marks": 10, "target": "m4_q04", "scheme": "5M + 5M", "text": "Explain the DDL and DML commands in Hive."},
    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M4", "q": "8a", "marks": 10, "target": "m4_q07", "scheme": "5M + 5M", "text": "Express the features and philosophy of Pig. Discuss ETL processing."},
    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M4", "q": "8b", "marks": 10, "target": "m4_q09", "scheme": "5M + 5M", "text": "Discuss Pig relational operators (FOREACH, LIMIT) and complex data types (Tuple, Map)."},

    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M5", "q": "9a", "marks": 10, "target": "m5_q01", "scheme": "5M + 5M", "text": "Discuss the features of Spark. Explain the Spark software stack."},
    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M5", "q": "10a", "marks": 10, "target": "m5_q03", "scheme": "5M + 5M", "text": "Discuss text mining and its applications. Explain the process of text mining."},
    {"paper": "BIS701-dec-2025-jan-2026-solution.pdf", "code": "BIS701", "tier": 2, "exam": "Dec.2025/Jan.2026", "module": "M5", "q": "10b", "marks": 10, "target": "m5_q02", "scheme": "Def (2M) + Program (8M)", "text": "Implement a word count program in Hadoop and Spark."},
]


def tex_escape(s: str) -> str:
    return (
        s.replace("&", r"\&")
        .replace("%", r"\%")
        .replace("_", r"\_")
        .replace("#", r"\#")
    )


def build_pyq_map():
    by_module = defaultdict(list)
    by_target = defaultdict(list)

    for q in QUESTIONS:
        by_module[q["module"]].append(q)
        by_target[q["target"]].append(q)

    target_summary = {}
    for mod, items in CANONICAL_QUESTIONS.items():
        for qid, title, ref, default_marks in items:
            matched = by_target.get(qid, [])
            t1 = [m for m in matched if m["tier"] == 1]
            t2 = [m for m in matched if m["tier"] == 2]
            tags = [f"{m['code']} {m['exam']} Q.{m['q']} ({m['marks']}M)" for m in matched]
            schemes = [m["scheme"] for m in matched if "scheme" in m]
            target_summary[qid] = {
                "module": mod,
                "title": title,
                "syllabus_ref": ref,
                "marks": default_marks,
                "tier1_count": len(t1),
                "tier2_count": len(t2),
                "priority_score": len(t1) * 100 + sum(m["marks"] for m in t1) * 3 + len(t2) * 15,
                "pyq_tags": tags,
                "schemes": schemes,
            }

    out = {
        "syllabus": SYLLABUS_MODULES,
        "papers": PYQ_PAPERS,
        "canonical_questions": target_summary,
        "questions_by_module": dict(by_module),
    }

    pyq_map_path = BASE_DIR / "pyq_map.json"
    pyq_map_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Generated {pyq_map_path}")

    SECTIONS_DIR.mkdir(parents=True, exist_ok=True)
    for mod, items in CANONICAL_QUESTIONS.items():
        mnum = mod[1:]
        lines = [
            r"\vspace{4pt}",
            r"\section*{PYQ \& Syllabus Master Index --- Module " + mnum + "}",
            r"\addcontentsline{toc}{section}{PYQ \& Syllabus Master Index}",
            r"{\small\textbf{Scope:} " + tex_escape(SYLLABUS_MODULES[mod]["chapters"]) + r". \textbf{Tier 1:} \texttt{BCS714D} (Dec-25/Jan-26, Jun/Jul-26, Jun/Jul-26 Makeup). \textbf{Tier 2:} \texttt{BAD601} \& \texttt{BIS701} (Syllabus-filtered).}",
            r"\vspace{4pt}",
            r"\begin{center}",
            r"\small",
            r"\begin{tabular}{@{}p{1.2cm}p{5.5cm}p{2.3cm}p{5.6cm}@{}}",
            r"\toprule",
            r"\textbf{Q.\ No.} & \textbf{Topic / Question Title} & \textbf{TB Ref} & \textbf{PYQ Appearances \& Priority} \\",
            r"\midrule",
        ]
        for idx, (qid, title, ref, marks) in enumerate(items, 1):
            info = target_summary[qid]
            t1c, t2c = info["tier1_count"], info["tier2_count"]
            if t1c >= 2:
                prio = r"\textbf{[HIGH]}"
            elif t1c == 1 or t2c >= 1:
                prio = r"\textbf{[MED]}"
            else:
                prio = r"[SYLLABUS]"
            pyq_str = "; ".join(info["pyq_tags"]) if info["pyq_tags"] else "Core Syllabus Coverage (Audit Fix)"
            q_label = f"Q{idx:02d} ({marks}M)"
            lines.append(
                f"{tex_escape(q_label)} & {tex_escape(title)} & {tex_escape(ref)} & {prio} {tex_escape(pyq_str)} \\\\"
            )
        lines.extend([
            r"\bottomrule",
            r"\end{tabular}",
            r"\end{center}",
            r"\vspace{6pt}",
            r"\hrule",
            "",
        ])
        idx_path = SECTIONS_DIR / f"m{mnum}_index.tex"
        idx_path.write_text("\n".join(lines), encoding="utf-8")
        print(f"Generated {idx_path} ({len(items)} canonical questions)")


if __name__ == "__main__":
    build_pyq_map()
