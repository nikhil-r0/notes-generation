"""
Lazy per-module textbook extractor & Dual-Source Topic JSON builder for VTU BDA (BCS714D).

- tb1.pdf (scanned): OCRs ONLY the pages needed for the requested module at 120 DPI,
  caching each page in scratch/tb1_pages/p_{pdf_page:03d}.json.
  Verified book-to-PDF offset: pdf_page = book_page + 19.
- tb2.pdf (text-layer): Extracts text directly via PyMuPDF for M5 (Ch 5.2-5.3, 9.1-9.4).
- existing-notes/M{M} - BDA.pdf: Parses Q-sections to populate existing_notes_draft
  while enforcing textbook_truth as the strict Truth Hierarchy authority.
"""

import argparse
import json
import re
import time
from pathlib import Path

import pymupdf
from rapidocr_onnxruntime import RapidOCR

BASE_DIR = Path(__file__).resolve().parent.parent
TB1_PATH = BASE_DIR / "textbook" / "tb1.pdf"
TB2_PATH = BASE_DIR / "textbook" / "tb2.pdf"
EN_DIR = BASE_DIR / "existing-notes"
PYQ_MAP_PATH = BASE_DIR / "pyq_map.json"
CACHE_DIR = BASE_DIR / "scratch" / "tb1_pages"
SCRATCH_DIR = BASE_DIR / "scratch"

TB1_OFFSET = 19  # Verified: Book p.1 (Ch 1) == PDF p.20

_OCR = None


def get_ocr():
    global _OCR
    if _OCR is None:
        _OCR = RapidOCR()
    return _OCR


def ocr_tb1_page(doc: pymupdf.Document, pdf_page: int, dpi: int = 120) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cpath = CACHE_DIR / f"p_{pdf_page:03d}.json"
    if cpath.exists():
        return json.loads(cpath.read_text(encoding="utf-8"))["text"]
    t0 = time.time()
    pix = doc[pdf_page - 1].get_pixmap(dpi=dpi)
    res, _ = get_ocr()(pix.tobytes("png"))
    lines = [item[1] for item in (res or [])]
    text = "\n".join(lines)
    cpath.write_text(json.dumps({"pdf_page": pdf_page, "book_page": pdf_page - TB1_OFFSET, "text": text}, indent=2), encoding="utf-8")
    print(f"  OCR tb1 PDF p.{pdf_page} (book p.{pdf_page - TB1_OFFSET}): {len(lines)} lines ({time.time()-t0:.1f}s)", flush=True)
    return text


def get_tb1_pdf_range(doc: pymupdf.Document, pdf_start: int, pdf_end: int) -> str:
    chunks = []
    for pp in range(pdf_start, pdf_end + 1):
        if 1 <= pp <= len(doc):
            txt = ocr_tb1_page(doc, pp)
            chunks.append(f"[TB1 PDF p.{pp}]\n{txt}")
    return "\n\n".join(chunks)


def get_tb1_range(doc: pymupdf.Document, book_start: int, book_end: int) -> str:
    chunks = []
    for bp in range(book_start, book_end + 1):
        pp = bp + TB1_OFFSET
        if 1 <= pp <= len(doc):
            txt = ocr_tb1_page(doc, pp)
            chunks.append(f"[TB1 Book p.{bp} | PDF p.{pp}]\n{txt}")
    return "\n\n".join(chunks)


def get_tb2_range(doc: pymupdf.Document, pdf_start: int, pdf_end: int) -> str:
    chunks = []
    for pp in range(pdf_start, pdf_end + 1):
        if 1 <= pp <= len(doc):
            txt = doc[pp - 1].get_text()
            chunks.append(f"[TB2 PDF p.{pp}]\n{txt}")
    return "\n\n".join(chunks)


def parse_existing_notes(pdf_name: str) -> dict[str, str]:
    path = EN_DIR / pdf_name
    if not path.exists():
        return {}
    doc = pymupdf.open(str(path))
    full = "\n".join(page.get_text() for page in doc)
    # Split on Q<num>. headings
    parts = re.split(r"(?m)^(?=(?:\*\*)?Q\d+\.)", full)
    out = {}
    for p in parts:
        p = p.strip()
        m = re.match(r"^(?:\*\*)?(Q\d+)\.", p)
        if m:
            out[m.group(1)] = p
    return out


# Question spec: book_pages (for TB1) or tb2_pages, existing_notes Q-keys, figures, audit_fixes
MODULE_SPECS = {
    "M1": {
        "existing_pdf": "M1 - BDA.pdf",
        "questions": {
            "m1_q01": {
                "tb1_book": (1, 10),
                "en_qs": ["Q2"],
                "figures": ["Figure 1.1", "Figure 1.2"],
                "audit_fixes": ["Cover 1.1 Structured (sources, ease), Semi-Structured (XML/JSON, characteristics), Unstructured (sources, issues)."],
            },
            "m1_q02": {
                "tb1_book": (7, 10),
                "tb1_extra": (18, 19),
                "en_qs": ["Q16"],
                "figures": ["Figure 1.3", "Figure 2.1"],
                "audit_fixes": ["TB1 2.1 is Characteristics of Data (Composition, Condition, Context). Pair with 1.1.3 techniques for dealing with unstructured data."],
            },
            "m1_q03": {
                "tb1_book": (19, 25),
                "en_qs": ["Q1"],
                "figures": ["Figure 2.2", "Figure 2.3"],
                "audit_fixes": ["Include Evolution, Definition, Data vs Big Data, and 3Vs (Volume, Velocity, Variety) + additional Vs."],
            },
            "m1_q04": {
                "tb1_book": (21, 26),
                "en_qs": ["Q1"],
                "figures": [],
                "audit_fixes": ["Explicitly cover 2.4 Challenges with Big Data and 2.7 Why Big Data?."],
            },
            "m1_q05": {
                "tb1_book": (26, 29),
                "en_qs": [],
                "figures": ["Figure 2.5", "Figure 2.6", "Figure 2.7"],
                "audit_fixes": ["Audit fix: missing from M1 - BDA.pdf. Cover 2.9 Traditional BI vs Big Data, 2.10 Typical Data Warehouse Environment, 2.11 Typical Hadoop Environment."],
            },
            "m1_q06": {
                "tb1_book": (37, 41),
                "en_qs": ["Q5", "Q14"],
                "figures": ["Figure 3.1", "Figure 3.2"],
                "audit_fixes": ["Include 3.2 What is BDA, 3.5.1 First School of Thought (Basic, Operationalized, Advanced, Monetized), 3.5.2 Second School (Descriptive, Diagnostic, Predictive, Prescriptive), and Analytics 1.0/2.0/3.0."],
            },
            "m1_q07": {
                "tb1_pdf": (59, 68),
                "en_qs": ["Q9", "Q11", "Q12", "Q13"],
                "figures": ["Figure 3.9", "m1_bda_4quadrant.png"],
                "audit_fixes": ["Audit fix: include 3.8 4-Quadrant Importance of BDA (Reactive/Proactive BI vs Analytics) + 3.12 Terminologies (In-Memory, In-Database, SMP, MPP, Shared-Nothing)."],
            },
            "m1_q08": {
                "tb1_pdf": (66, 70),
                "en_qs": ["Q3"],
                "figures": ["Figure 3.14", "Figure 3.15"],
                "audit_fixes": ["Audit fix: include 3.12.7 CAP Theorem (C, A, P triangle & CA/CP/AP examples) AND 3.13 BASE (Basically Available, Soft State, Eventual Consistency)."],
            },
            "m1_q09": {
                "tb1_book": (58, 65),
                "en_qs": ["Q4", "Q6", "Q15"],
                "figures": [],
                "audit_fixes": ["Cover 4.1 NoSQL (Where used, Types: Key-Value, Document, Column-Family, Graph, Why/Advantages, SQL vs NoSQL) + 4.1.10-4.1.11 NewSQL & Comparison."],
            },
            "m1_q10": {
                "tb1_pdf": (69, 70),
                "tb1_extra": (65, 75),
                "en_qs": ["Q7", "Q17"],
                "figures": ["Figure 4.11"],
                "audit_fixes": ["Audit fix: include 4.2 Hadoop Features/Advantages/Ecosystem (HDFS, MapReduce, YARN, Hive, Pig, HBase, Sqoop, Flume, Oozie, ZooKeeper) AND 3.14 Few Top Analytical Tools."],
            },
        },
    },
    "M2": {
        "existing_pdf": "M2 - BDA.pdf",
        "questions": {
            "m2_q01": {"tb1_pdf": (95, 99), "en_qs": ["Q7", "Q10"], "figures": [], "audit_fixes": ["Cover 5.1-5.4: Data Treasure Trove, Why Hadoop, Why not RDBMS, RDBMS vs Hadoop table."]},
            "m2_q02": {"tb1_pdf": (100, 103), "en_qs": ["Q6", "Q16", "Q17"], "figures": ["Figure 5.2", "Figure 5.3"], "audit_fixes": ["Cover 5.5-5.7: Distributed computing challenges, History of Hadoop, Key aspects, Core components, Conceptual layer & High-level architecture."]},
            "m2_q03": {"tb1_pdf": (103, 104), "en_qs": [], "figures": ["Figure 5.4"], "audit_fixes": ["Audit fix: missing from M2 - BDA.pdf. Cover 5.8 ClickStream Data use case of Hadoop."]},
            "m2_q04": {"tb1_pdf": (104, 107), "tb1_pdf_extra": (117, 118), "en_qs": ["Q1", "Q5", "Q11"], "figures": ["Figure 5.5", "Figure 5.6"], "audit_fixes": ["Cover 5.10.1 HDFS Architecture, Daemons (NameNode, DataNode, Secondary NameNode), Blocks, Rack Awareness & HDFS limitations/solutions."]},
            "m2_q05": {"tb1_pdf": (107, 109), "en_qs": ["Q2"], "figures": ["Figure 5.7", "Figure 5.8", "Figure 5.9"], "audit_fixes": ["Verify exact 6 read steps + 7 write steps + 3-replica placement pipeline from TB1 5.10.2-5.10.4."]},
            "m2_q06": {"tb1_pdf": (109, 111), "en_qs": ["Q3"], "figures": [], "audit_fixes": ["Ensure exact hdfs dfs / hadoop fs spacing and cover every BCS714D PYQ command lab."]},
            "m2_q07": {"tb1_pdf": (111, 120), "en_qs": ["Q4", "Q14", "Q15"], "figures": ["Figure 5.10", "Figure 5.11"], "audit_fixes": ["Cover 5.11 Processing Data & 5.12 YARN Architecture (ResourceManager, NodeManager, ApplicationMaster, Container) vs Hadoop 1.0."]},
            "m2_q08": {"tb1_pdf": (237, 239), "en_qs": ["Q8", "Q12", "Q15"], "figures": ["Figure 8.1"], "audit_fixes": ["Cover 8.1 MapReduce Introduction, Daemons, Data Flow & Execution steps."]},
            "m2_q09": {"tb1_pdf": (238, 244), "en_qs": ["Q9", "Q13", "Q21"], "figures": ["Figure 8.2", "Figure 8.3"], "audit_fixes": ["Cover 8.2-8.5 Mapper, Reducer, Combiner, Partitioner with concrete KV trace and Combiner vs Reducer table."]},
            "m2_q10": {"tb1_pdf": (238, 247), "en_qs": ["Q19"], "figures": [], "audit_fixes": ["Include Java WordCount + Student-Name Sort MapReduce + 8.6 Searching & 8.7 Sorting in MapReduce."]},
            "m2_q11": {"tb1_pdf": (248, 249), "en_qs": ["Q20"], "figures": [], "audit_fixes": ["Cover 8.8 Compression codecs, splittability, map/reduce output compression."]},
        },
    },
    "M3": {
        "existing_pdf": "BDA - M3 - MONGODB.pdf",
        "questions": {
            "m3_q01": {"tb1_pdf": (131, 136), "en_qs": ["Q1", "Q16"], "figures": [], "audit_fixes": ["Cover 6.1-6.2 What is MongoDB, Why MongoDB, JSON/BSON, dynamic queries, binary data."]},
            "m3_q02": {"tb1_pdf": (134, 138), "tb1_pdf_extra": (185, 186), "en_qs": ["Q6", "Q9", "Q13"], "figures": [], "audit_fixes": ["Cover 6.3 RDBMS vs MongoDB terms, Unique key / ObjectId generation (12-byte structure) & 6.5.16."]},
            "m3_q03": {"tb1_pdf": (138, 142), "en_qs": ["Q5", "Q8"], "figures": [], "audit_fixes": ["Cover 6.4 Data Types in MongoDB & 6.3.1-6.3.2 Create/Drop DB and Collection."]},
            "m3_q04": {"tb1_pdf": (142, 149), "tb1_pdf_extra": (166, 174), "en_qs": ["Q2"], "figures": [], "audit_fixes": ["Audit fix: explicitly cover save() upsert semantics, NULL value handling (6.5.5), and Arrays ($push, $pull, $in, $all in 6.5.8)."]},
            "m3_q05": {"tb1_pdf": (149, 160), "en_qs": ["Q7"], "figures": [], "audit_fixes": ["Cover find(), pretty(), relational/logical operators ($gt, $lt, $ne, $in, $or), regex /^B/, and Students PYQ labs."]},
            "m3_q06": {"tb1_pdf": (160, 166), "tb1_pdf_extra": (177, 182), "en_qs": ["Q3", "Q11"], "figures": [], "audit_fixes": ["Cover count(), sort(), limit(), skip(), Cursors (6.5.12), Indexes (6.5.13 - fix ensureIndex syntax)."]},
            "m3_q07": {"tb1_pdf": (174, 177), "en_qs": ["Q3", "Q12"], "figures": [], "audit_fixes": ["Cover 6.5.9 Aggregate Function & 6.5.10 MapReduce Function with concrete JS map/reduce functions."]},
            "m3_q08": {"tb1_pdf": (135, 136), "tb1_pdf_extra": (182, 185), "en_qs": ["Q4", "Q14"], "figures": [], "audit_fixes": ["Cover 6.2.5 Replication, 6.2.6 Sharding, and 6.5.14-6.5.15 mongoimport / mongoexport CLI syntax."]},
        },
    },
    "M4": {
        "existing_pdf": "M4 - BDA.pdf",
        "questions": {
            "m4_q01": {"tb1_pdf": (251, 255), "en_qs": ["Q1", "Q3"], "figures": [], "audit_fixes": ["Cover 9.1 What is Hive, History, Features, Integration/Workflow, and Hive Data Units (Databases, Tables, Partitions, Buckets)."]},
            "m4_q02": {"tb1_pdf": (255, 257), "en_qs": ["Q1", "Q15"], "figures": ["Figure 9.1"], "audit_fixes": ["Cover 9.2 Hive Architecture (Driver, Compiler, Optimizer, Executor, Metastore, Thrift/UI) + Embedded/Local/Remote Metastore."]},
            "m4_q03": {"tb1_pdf": (257, 259), "tb1_pdf_extra": (276, 277), "en_qs": ["Q2", "Q19"], "figures": [], "audit_fixes": ["Audit fix: separate Hive Data Types (9.3 Primitive + Collection) cleanly from Pig; focus 9.4 strictly on TextFile, SequenceFile, and RCFile (1-line note on ORC/Parquet) + 9.6 RCFile Implementation."]},
            "m4_q04": {"tb1_pdf": (259, 273), "en_qs": ["Q10", "Q11", "Q12"], "figures": [], "audit_fixes": ["Cover 9.5.1-9.5.7 HQL DDL/DML, Managed vs External Tables, Static/Dynamic Partitioning, Bucketing with CLUSTERED BY."]},
            "m4_q05": {"tb1_pdf": (273, 279), "en_qs": [], "figures": [], "audit_fixes": ["Audit fix: missing from M4 - BDA.pdf. Cover 9.5.8 Views, 9.5.9 Sub-Queries, and 9.8 User-Defined Functions (UDF) in Hive."]},
            "m4_q06": {"tb1_pdf": (284, 287), "en_qs": ["Q4", "Q5", "Q8", "Q14"], "figures": ["Figure 10.1"], "audit_fixes": ["Cover 10.1-10.3 What is Pig, Features, Anatomy of Pig (Parser, Optimizer, Compiler, Execution Engine), Pig on Hadoop & ETL."]},
            "m4_q07": {"tb1_pdf": (286, 287), "en_qs": ["Q5", "Q21"], "figures": [], "audit_fixes": ["Cover 10.4 Pig Philosophy (Pigs Eat Anything, Live Anywhere, Are Domestic Animals, Fly) & 10.5 Use Case."]},
            "m4_q08": {"tb1_pdf": (287, 290), "tb1_pdf_extra": (298, 299), "en_qs": ["Q9", "Q16", "Q20"], "figures": [], "audit_fixes": ["Cover 10.6 Pig Latin Overview, 10.7 & 10.13 Data Types (Scalar + Tuple/Bag/Map), 10.8 Running Pig (Interactive/Batch), 10.9 Execution Modes (Local/MapReduce)."]},
            "m4_q09": {"tb1_pdf": (290, 296), "en_qs": ["Q6", "Q13"], "figures": [], "audit_fixes": ["Audit fix: include 10.10 Pig HDFS Commands (ls, mkdir, copyFromLocal, cat, rm inside Grunt) + 10.11 Relational Operators with examples."]},
            "m4_q10": {"tb1_pdf": (296, 301), "tb1_pdf_extra": (303, 304), "en_qs": ["Q7", "Q17", "Q18"], "figures": [], "audit_fixes": ["Cover 10.12 Eval Functions (AVG, MAX, COUNT), 10.14 PiggyBank, 10.15 Pig UDFs, and 10.22 Pig vs Hive comparison."]},
        },
    },
    "M5": {
        "existing_pdf": "M5 - BDA.pdf",
        "questions": {
            "m5_q01": {"tb2_pdf": (350, 355), "en_qs": ["Q1", "Q2", "Q7", "Q8"], "figures": ["Figure 5.2", "Figure 5.3"], "audit_fixes": ["Cover TB2 5.2: Spark features, 5-layer Spark software stack & execution architecture, Spark vs Hadoop."]},
            "m5_q02": {"tb2_pdf": (355, 372), "en_qs": ["Q9", "Q10", "Q20"], "figures": ["Figure 5.4"], "audit_fixes": ["Cover TB2 5.3: Spark SQL, DataFrames, Python/Pandas integration, data acquisition & RDD WordCount."]},
            "m5_q03": {"tb2_pdf": (644, 652), "en_qs": ["Q3", "Q11"], "figures": ["Figure 9.1", "Figure 9.2"], "audit_fixes": ["Cover TB2 9.1-9.2.1: Text Mining definition, phases/process, and challenges."]},
            "m5_q04": {"tb2_pdf": (652, 656), "en_qs": ["Q18"], "figures": ["Figure 9.4", "Figure 9.5"], "audit_fixes": ["Audit fix: include BOTH Naive Bayes (9.2.2) AND Support Vector Machines (SVM, 9.2.3) for Text Mining."]},
            "m5_q05": {"tb2_pdf": (656, 660), "en_qs": ["Q4", "Q12", "Q13"], "figures": ["Figure 9.6"], "audit_fixes": ["Cover TB2 9.3.1-9.3.2: Web Data features, Web Mining Taxonomy (Content, Structure, Usage), Web Content Mining."]},
            "m5_q06": {"tb2_pdf": (660, 663), "en_qs": ["Q14", "Q19"], "figures": ["Figure 9.7"], "audit_fixes": ["Audit fix: fix M5 - BDA.pdf Web Usage Mining figure mix-up; cover TB2 9.3.3 preprocessing, pattern discovery, pattern analysis."]},
            "m5_q07": {"tb2_pdf": (663, 666), "en_qs": ["Q5"], "figures": ["Figure 9.9"], "audit_fixes": ["Verify PageRank math against TB2 9.4.1 & 9.4.3 exact notation (nc, alpha, E(v), ch(u), convergence margin 0.001) via verify_bda.py."]},
            "m5_q08": {"tb2_pdf": (663, 667), "en_qs": ["Q17"], "figures": ["Figure 9.8"], "audit_fixes": ["Audit fix: cover TB2 9.4.2 Web Graph Structure (Bow-Tie) AND 9.4.4 Topic-Sensitive PageRank & Link Spam."]},
            "m5_q09": {"tb2_pdf": (667, 670), "en_qs": ["Q15"], "figures": ["Figure 9.10", "Figure 9.11"], "audit_fixes": ["Cover TB2 9.4.5 Hubs & Authorities (HITS), 9.4.6 Web Communities, 9.4.7 Limitations. Strictly EXCLUDE 9.5 Social Network Graph Analysis."]},
        },
    },
}


def build_module_topics(module: str):
    pyq_map = json.loads(PYQ_MAP_PATH.read_text(encoding="utf-8"))
    canon = pyq_map["canonical_questions"]
    spec = MODULE_SPECS[module]
    en_map = parse_existing_notes(spec["existing_pdf"])

    tb1_doc = pymupdf.open(str(TB1_PATH)) if module != "M5" else None
    tb2_doc = pymupdf.open(str(TB2_PATH)) if module == "M5" else None

    topics = []
    for qid, qspec in spec["questions"].items():
        cinfo = canon[qid]
        if module != "M5":
            if "tb1_pdf" in qspec:
                tb_text = get_tb1_pdf_range(tb1_doc, *qspec["tb1_pdf"])
            else:
                tb_text = get_tb1_range(tb1_doc, *qspec["tb1_book"])
            if "tb1_pdf_extra" in qspec:
                tb_text += "\n\n" + get_tb1_pdf_range(tb1_doc, *qspec["tb1_pdf_extra"])
            if "tb1_extra" in qspec:
                tb_text += "\n\n" + get_tb1_range(tb1_doc, *qspec["tb1_extra"])
        else:
            tb_text = get_tb2_range(tb2_doc, *qspec["tb2_pdf"])

        en_chunks = [f"[{qkey} from {spec['existing_pdf']}]\n{en_map[qkey]}" for qkey in qspec["en_qs"] if qkey in en_map]
        topics.append({
            "id": qid,
            "title": cinfo["title"],
            "marks": cinfo["marks"],
            "pyq_tags": cinfo["pyq_tags"],
            "schemes": cinfo["schemes"],
            "syllabus_ref": cinfo["syllabus_ref"],
            "figures": qspec["figures"],
            "textbook_truth": tb_text,
            "existing_notes_draft": "\n\n".join(en_chunks),
            "audit_fixes": qspec["audit_fixes"],
        })

    out_path = SCRATCH_DIR / f"{module.lower()}_topics.json"
    out_path.write_text(json.dumps(topics, indent=2), encoding="utf-8")
    print(f"Saved {out_path} ({len(topics)} topics)")


def dump_context(qid: str):
    mod = qid.split("_")[0].lower()
    tpath = SCRATCH_DIR / f"{mod}_topics.json"
    topics = json.loads(tpath.read_text(encoding="utf-8"))
    match = next((t for t in topics if t["id"] == qid), None)
    if not match:
        raise SystemExit(f"Question ID {qid} not found in {tpath}")

    lines = [
        f"ID: {match['id']} | MARKS: {match['marks']}M | REF: {match['syllabus_ref']}",
        f"TITLE: {match['title']}",
        f"PYQ TAGS: {', '.join(match['pyq_tags']) if match['pyq_tags'] else 'Core Syllabus'}",
        f"SCHEMES: {', '.join(match['schemes']) if match['schemes'] else 'N/A'}",
        f"FIGURES: {', '.join(match['figures']) if match['figures'] else 'None'}",
        "AUDIT FIXES:\n  - " + "\n  - ".join(match["audit_fixes"]),
        "\n==================== TEXTBOOK TRUTH (AUTHORITY) ====================\n",
        match["textbook_truth"],
        "\n==================== EXISTING NOTES DRAFT (CLARITY/MNEMONICS ONLY) ====================\n",
        match["existing_notes_draft"] or "(None in existing notes)",
    ]
    ctx_path = SCRATCH_DIR / "tmp_context.txt"
    ctx_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Dumped {qid} context to {ctx_path} ({len(lines)} blocks, {ctx_path.stat().st_size} bytes)")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--module", choices=["M1", "M2", "M3", "M4", "M5"])
    p.add_argument("--dump", help="Question ID e.g. m1_q01")
    args = p.parse_args()
    if args.module:
        build_module_topics(args.module)
    if args.dump:
        dump_context(args.dump)
