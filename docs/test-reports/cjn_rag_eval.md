# CJN RAG & Pipeline Evaluation Report

- **Generated**: 2026-12-01T05:41:54.288439+00:00

## Summary Metrics

| Dataset | Count | Hit@1 | Hit@3 | Key Facts | Grounding | Plain Text | Forbidden Violations | P50 Latency | P95 Latency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Document Set (Section 11 + Variants) | 378 | 87.3% | 99.5% | 91.5% | 100.0% | 100.0% | 0 | 0.0s | 0.0s |
| Blind Set (60 Unseen Queries) | 60 | 88.3% | 96.7% | 86.7% | 100.0% | 100.0% | 0 | 0.558s | 1.949s |

## Blind Set Failures (Honest Log)

- **b_cand_04** (`Do candidates need to travel to a recording studio to appear in Shark Tank for Placement?`): hit3=False, kf_ok=False, forbidden=[], verifier=ok, top_ids=['qa_11_2_26', 'qa_11_6_111', 'cjn_sec6_15_168']
- **b_cand_07** (`I already have two years of work experience and want a promotion or salary jump, which show is for me?`): hit3=True, kf_ok=False, forbidden=[], verifier=ok, top_ids=['qa_11_7_119', 'cjn_sec7_191', 'cjn_sec6_15_169']
- **b_cand_10** (`What happens after I point my phone camera at the QR code shown under a video?`): hit3=True, kf_ok=False, forbidden=[], verifier=ok, top_ids=['qa_11_2_47', 'qa_11_1_13', 'cjn_sec13_525']
- **b_cand_12** (`I am shy in group discussions, how does CJN run GDs from my laptop?`): hit3=True, kf_ok=False, forbidden=[], verifier=ok, top_ids=['cjn_sec6_4_109', 'qa_11_1_1', 'cjn_sec6_4_108']
- **b_cand_13** (`How can I turn my paper CV into a video format for recruiters?`): hit3=True, kf_ok=False, forbidden=[], verifier=ok, top_ids=['cjn_sec10_1_247', 'qa_11_4_87', 'cjn_sec1_13']
- **b_col_13** (`How can our college officially sign up or partner with CJN?`): hit3=True, kf_ok=False, forbidden=[], verifier=ok, top_ids=['qa_11_2_41', 'qa_11_3_75', 'qa_11_4_94']
- **b_emp_14** (`With 100 colleges to pick from, how does CJN help us shortlist campuses?`): hit3=True, kf_ok=False, forbidden=[], verifier=ok, top_ids=['qa_11_3_75', 'qa_11_4_92', 'qa_11_3_64']
- **b_gen_07** (`What inspired the 24x7 TV channel concept behind CJN?`): hit3=False, kf_ok=False, forbidden=[], verifier=ok, top_ids=['qa_11_1_16', 'qa_11_1_12', 'cjn_sec2_22']
