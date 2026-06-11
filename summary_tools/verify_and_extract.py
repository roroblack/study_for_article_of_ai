# -*- coding: utf-8 -*-
"""PDF 검증 + 텍스트 추출 통합 스크립트.
각 주차 폴더의 PDF 첫 페이지를 읽어 예상 제목과의 매칭을 확인하고,
extracted_text.txt 를 각 폴더에 저장한다.
"""
import os, re, sys
import pdfplumber

BASE = r"c:\_proj\study_for_article_of_ai"

EXPECTED = [
    ("w2",  "neural_machine_translation_by_jointly_learning_to_align_and_translate.pdf",      ["neural machine translation", "jointly learning", "align"]),
    ("w3",  "attention_is_all_you_need.pdf",                                                   ["attention is all you need"]),
    ("w4",  "bert_pretraining_of_deep_bidirectional_transformers.pdf",                         ["bert", "bidirectional"]),
    ("w5",  "language_models_are_few_shot_learners_gpt3.pdf",                                  ["language models are few-shot"]),
    ("w6",  "finetuned_language_models_are_zero_shot_learners_flan.pdf",                       ["finetuned language models", "zero-shot"]),
    ("w7",  "learning_transferable_visual_models_from_natural_language_supervision_clip.pdf",  ["learning transferable visual models"]),
    ("w7",  "blip_bootstrapping_language_image_pretraining.pdf",                               ["blip", "bootstrapping language-image"]),
    ("w8",  "outrageously_large_neural_networks_sparsely_gated_moe.pdf",                       ["outrageously large", "mixture-of-experts"]),
    ("w9",  "retrieval_augmented_generation_for_knowledge_intensive_nlp_tasks_rag.pdf",        ["retrieval-augmented generation", "knowledge-intensive"]),
    ("w10", "parameter_efficient_transfer_learning_for_nlp_adapter.pdf",                       ["parameter-efficient transfer learning"]),
    ("w11", "lora_low_rank_adaptation_of_large_language_models.pdf",                           ["lora", "low-rank adaptation"]),
    ("w12", "training_language_models_to_follow_instructions_with_human_feedback_instructgpt.pdf",["training language models to follow instructions"]),
    ("w13", "chain_of_thought_prompting_elicits_reasoning_cot.pdf",                            ["chain-of-thought prompting", "reasoning"]),
    ("w14", "llama_open_and_efficient_foundation_language_models.pdf",                         ["llama", "foundation language models"]),
    ("w14", "mobilellm_optimizing_sub_billion_parameter_language_models.pdf",                  ["mobilellm", "sub-billion"]),
    ("w15", "judging_llm_as_a_judge_with_mt_bench_and_chatbot_arena.pdf",                      ["llm-as-a-judge", "mt-bench"]),
    ("w16", "direct_preference_optimization_dpo.pdf",                                          ["direct preference optimization"]),
    ("w16", "generative_agents_interactive_simulacra_of_human_behavior.pdf",                   ["generative agents", "simulacra"]),
    ("w17", "react_synergizing_reasoning_and_acting_in_language_models.pdf",                   ["react", "synergizing reasoning"]),
    ("w18", "toolformer_language_models_can_teach_themselves_to_use_tools.pdf",                ["toolformer", "teach themselves to use tools"]),
    ("w19", "self_rag_learning_to_retrieve_generate_and_critique.pdf",                         ["self-rag", "retrieve, generate"]),
    ("w20", "autogen_enabling_next_gen_llm_applications_via_multi_agent.pdf",                  ["autogen", "multi-agent"]),
    ("w21", "turboquant_online_vector_quantization.pdf",                                       ["turboquant", "online vector quantization"]),
    ("w22", "a_comprehensive_survey_on_long_context_language_modeling.pdf",                    ["long context", "survey"]),
]

def check_and_extract():
    results = []
    for wk, fname, keywords in EXPECTED:
        path = os.path.join(BASE, wk, fname)
        out_txt = os.path.join(BASE, wk, fname.replace(".pdf", ".extracted.txt"))
        if not os.path.exists(path):
            results.append((wk, fname, "MISSING", 0, []))
            continue
        try:
            with pdfplumber.open(path) as pdf:
                npages = len(pdf.pages)
                first = pdf.pages[0].extract_text() or ""
                # 전체 텍스트 추출
                full = []
                for i, p in enumerate(pdf.pages):
                    t = p.extract_text()
                    if t:
                        full.append(f"[PAGE {i+1}]\n{t}")
                with open(out_txt, "w", encoding="utf-8") as f:
                    f.write("\n\n".join(full))
            low = first.lower()
            hits = [k for k in keywords if k in low]
            status = "OK" if hits else "MISMATCH"
            results.append((wk, fname, status, npages, hits))
        except Exception as e:
            results.append((wk, fname, f"ERR:{e}", 0, []))
    return results

if __name__ == "__main__":
    print(f"{'주차':<5}{'상태':<10}{'페이지':<8}{'매칭':<40}파일")
    print("-"*120)
    for wk, fname, status, npages, hits in check_and_extract():
        print(f"{wk:<5}{status:<10}{npages:<8}{','.join(hits):<40}{fname}")
