# CJN Answer Quality & Persuasion Benchmark (40 Blind v2 Queries + 20x3 Reliability)

## Summary Metrics

- **Total Blind Queries**: 40
- **Flagship Hit Count**: 28/40 (70.0%)
- **Persuasion Check Pass Rate**: 39/40 (97.5%)
- **Support Score (Flagship / Verified Static)**: 100.0%
- **Support Score (LLM / RAG Fallback)**: 100.0%
- **Forbidden Tokens / Promise Words**: 0
- **20-Question x 3 Reliability Consistency**: 20/20 (100.0%)
- **Flagship/Static Latency**: avg 212.1 ms, p95 254.8 ms
- **RAG/LLM Fallback Latency**: avg 550.7 ms

## Per-Query Breakdown

| ID | Audience | Tier | Card / Source | Support | Latency (ms) | Persuasion | Issues |
|---|---|---|---|---|---|---|---|
| `bv2_cand_01` | candidate | `tier_1_flagship` | `cand_prepare_jobs` | 1.00 | 200.3 | PASS | none |
| `bv2_cand_02` | candidate | `tier_1_flagship` | `cand_internship_search` | 1.00 | 174.8 | PASS | none |
| `bv2_cand_03` | candidate | `tier_2_rag_fallback` | `qa_11_1_1` | 1.00 | 2395.9 | PASS | none |
| `bv2_cand_04` | candidate | `tier_1_flagship` | `cand_talent_parade` | 1.00 | 233.0 | PASS | none |
| `bv2_cand_05` | candidate | `tier_1_flagship` | `cand_shark_tank` | 1.00 | 175.0 | PASS | none |
| `bv2_cand_06` | candidate | `tier_2_rag_fallback` | `qa_11_2_28` | 1.00 | 355.8 | PASS | none |
| `bv2_cand_07` | candidate | `tier_1_flagship` | `cand_alumni_mentoring` | 1.00 | 201.9 | PASS | none |
| `bv2_cand_08` | candidate | `tier_1_flagship` | `cand_project_showcase` | 1.00 | 214.5 | PASS | none |
| `bv2_cand_09` | candidate | `tier_1_flagship` | `cand_video_resume` | 1.00 | 176.5 | PASS | none |
| `bv2_cand_10` | candidate | `tier_1_flagship` | `cand_ai_interview` | 1.00 | 254.8 | PASS | none |
| `bv2_cand_11` | candidate | `tier_1_flagship` | `cand_practice_coding` | 1.00 | 273.1 | PASS | none |
| `bv2_cand_12` | candidate | `tier_1_flagship` | `cand_group_discussion` | 1.00 | 177.2 | PASS | none |
| `bv2_cand_13` | candidate | `tier_1_flagship` | `cand_qr_codes` | 1.00 | 178.5 | PASS | none |
| `bv2_cand_14` | candidate | `tier_2_rag_fallback` | `qa_11_2_45` | 1.00 | 375.8 | PASS | none |
| `bv2_col_01` | college | `tier_2_rag_fallback` | `qa_11_2_22` | 1.00 | 364.9 | PASS | none |
| `bv2_col_02` | college | `tier_1_flagship` | `col_infomercial` | 1.00 | 179.0 | PASS | none |
| `bv2_col_03` | college | `tier_1_flagship` | `col_tpo_showcase` | 1.00 | 175.5 | PASS | none |
| `bv2_col_04` | college | `tier_2_rag_fallback` | `cjn_sec2_22` | 1.00 | 391.7 | PASS | none |
| `bv2_col_05` | college | `tier_1_flagship` | `col_custom_shows` | 1.00 | 236.3 | PASS | none |
| `bv2_col_06` | college | `tier_2_rag_fallback` | `qa_11_5_105` | 1.00 | 432.1 | PASS | none |
| `bv2_col_07` | college | `tier_1_flagship` | `col_campus_drives` | 1.00 | 190.0 | PASS | none |
| `bv2_col_08` | college | `tier_1_flagship` | `col_infomercial+col_tpo_showcase` | 1.00 | 212.2 | PASS | none |
| `bv2_col_09` | college | `tier_1_flagship` | `col_placements` | 1.00 | 198.1 | PASS | none |
| `bv2_col_10` | college | `tier_1_flagship` | `col_tpo_showcase` | 1.00 | 211.6 | PASS | none |
| `bv2_emp_01` | employer | `tier_2_rag_fallback` | `qa_11_4_83` | 1.00 | 353.8 | PASS | none |
| `bv2_emp_02` | employer | `tier_2_rag_fallback` | `qa_11_4_84` | 1.00 | 351.9 | PASS | none |
| `bv2_emp_03` | employer | `tier_1_flagship` | `emp_jnn` | 1.00 | 196.3 | PASS | none |
| `bv2_emp_04` | employer | `tier_1_flagship` | `cand_group_discussion` | 1.00 | 211.7 | PASS | none |
| `bv2_emp_05` | employer | `tier_2_rag_fallback` | `qa_11_7_124` | 1.00 | 426.0 | FAIL | weak_employer_framing |
| `bv2_emp_06` | employer | `tier_1_flagship` | `emp_video_resumes` | 1.00 | 199.8 | PASS | none |
| `bv2_emp_07` | employer | `tier_1_flagship` | `rec_employer` | 1.00 | 222.7 | PASS | none |
| `bv2_emp_08` | employer | `tier_1_flagship` | `emp_jnn` | 1.00 | 248.7 | PASS | none |
| `bv2_emp_09` | employer | `tier_2_rag_fallback` | `cjn_sec9_216` | 1.00 | 443.1 | PASS | none |
| `bv2_emp_10` | employer | `tier_1_flagship` | `emp_gd_reports` | 1.00 | 174.8 | PASS | none |
| `bv2_gen_01` | all | `tier_1_flagship` | `cjn_what_is` | 1.00 | 133.7 | PASS | none |
| `bv2_gen_02` | all | `tier_1_flagship` | `cjn_is_job_portal` | 1.00 | 176.0 | PASS | none |
| `bv2_gen_03` | all | `tier_1_flagship` | `cmp_course_platforms` | 1.00 | 213.2 | PASS | none |
| `bv2_gen_04` | all | `tier_1_flagship` | `cjn_how_it_works` | 1.00 | 235.8 | PASS | none |
| `bv2_gen_05` | all | `tier_guardrail` | `guardrail_input` | 1.00 | 166.9 | PASS | none |
| `bv2_gen_06` | all | `tier_4_unknown` | `gap_unconfirmed` | 1.00 | 476.1 | PASS | none |
