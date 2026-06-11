# -*- coding: utf-8 -*-
"""각 w2~w22 폴더에 00_계획서.html을 생성한다.
w1/00_계획서.html 템플릿 구조를 따르며 논문별 메타데이터를 적용한다.
"""
import os, html

BASE = r"c:\_proj\study_for_article_of_ai"

# 각 주차 메타데이터. 두 논문 주차는 papers 리스트가 2개.
WEEKS = [
    {
        "week": "w2", "period": "2026-06-01 ~ 2026-06-07",
        "theme": "Bahdanau Attention",
        "papers": [{
            "title": "Neural Machine Translation by Jointly Learning to Align and Translate",
            "authors": "Dzmitry Bahdanau, Kyunghyun Cho, Yoshua Bengio",
            "affil": "Jacobs University Bremen / Université de Montréal",
            "venue": "ICLR 2015 (arXiv: 1409.0473)", "year": 2014,
            "field": "신경망 기계번역(NMT), 어텐션 메커니즘, 시퀀스-투-시퀀스",
            "file": "neural_machine_translation_by_jointly_learning_to_align_and_translate.pdf",
            "topic_ko": "중요한 정보에 집중하는 현대 AI의 핵심 '어텐션'을 최초로 제안",
            "badges": ["Bahdanau et al. (2014)", "Université de Montréal", "Attention", "ICLR 2015"],
            "terms": [
                ("Encoder-Decoder", "인코더-디코더", "구조 다이어그램 + 비유"),
                ("Attention Mechanism", "어텐션 메커니즘", "가중합 그림 + 직관 설명"),
                ("Alignment", "정렬", "단어 대응 시각화"),
                ("Context Vector", "문맥 벡터", "수식 + 의미 해설"),
                ("RNN / GRU", "순환신경망 / GRU", "구조 도식화"),
                ("BLEU Score", "BLEU 점수", "평가 지표 설명"),
                ("Bidirectional RNN", "양방향 RNN", "방향성 시각화"),
                ("Annotation", "주석(은닉상태)", "벡터 의미 설명"),
            ],
        }],
    },
    {
        "week": "w3", "period": "2026-06-08 ~ 2026-06-14",
        "theme": "Transformer",
        "papers": [{
            "title": "Attention Is All You Need",
            "authors": "Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Łukasz Kaiser, Illia Polosukhin",
            "affil": "Google Brain / Google Research / U. Toronto",
            "venue": "NeurIPS 2017 (arXiv: 1706.03762)", "year": 2017,
            "field": "트랜스포머 아키텍처, 셀프 어텐션, 시퀀스 모델링",
            "file": "attention_is_all_you_need.pdf",
            "topic_ko": "현존하는 모든 초거대 AI 모델의 뿌리가 된 Transformer 아키텍처",
            "badges": ["Vaswani et al. (2017)", "Google Brain", "Transformer", "NeurIPS 2017"],
            "terms": [
                ("Self-Attention", "셀프 어텐션", "Q,K,V 도식화 + 비유"),
                ("Multi-Head Attention", "멀티헤드 어텐션", "병렬 헤드 그림"),
                ("Positional Encoding", "위치 인코딩", "sin/cos 그래프 설명"),
                ("Scaled Dot-Product", "스케일드 닷-프로덕트", "수식 + 직관"),
                ("Feed-Forward Network", "피드포워드 신경망", "FFN 구조 설명"),
                ("Layer Normalization", "레이어 정규화", "정규화 비교"),
                ("Residual Connection", "잔차 연결", "Skip-connection 그림"),
                ("Masked Attention", "마스크드 어텐션", "디코더 마스크 시각화"),
            ],
        }],
    },
    {
        "week": "w4", "period": "2026-06-15 ~ 2026-06-21",
        "theme": "BERT",
        "papers": [{
            "title": "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
            "authors": "Jacob Devlin, Ming-Wei Chang, Kenton Lee, Kristina Toutanova",
            "affil": "Google AI Language",
            "venue": "NAACL 2019 (arXiv: 1810.04805)", "year": 2018,
            "field": "자연어 이해(NLU), 사전학습-미세조정 패러다임, Transformer",
            "file": "bert_pretraining_of_deep_bidirectional_transformers.pdf",
            "topic_ko": "문맥을 양방향으로 읽어 자연어 이해(NLU) 능력을 극대화한 모델",
            "badges": ["Devlin et al. (2018)", "Google AI", "BERT", "NAACL 2019"],
            "terms": [
                ("Masked Language Model (MLM)", "마스크 언어 모델", "빈칸 채우기 비유"),
                ("Next Sentence Prediction (NSP)", "다음 문장 예측", "이진 분류 설명"),
                ("WordPiece Tokenization", "WordPiece 토큰화", "서브워드 분리 예시"),
                ("[CLS] / [SEP] Token", "[CLS] / [SEP] 토큰", "특수 토큰 역할"),
                ("Pre-training / Fine-tuning", "사전학습 / 미세조정", "2단계 학습 다이어그램"),
                ("Bidirectional Context", "양방향 문맥", "단방향 vs 양방향 비교"),
                ("GLUE Benchmark", "GLUE 벤치마크", "벤치마크 구성 설명"),
                ("Token Embedding", "토큰 임베딩", "임베딩 합산 그림"),
            ],
        }],
    },
    {
        "week": "w5", "period": "2026-06-22 ~ 2026-06-28",
        "theme": "GPT-3",
        "papers": [{
            "title": "Language Models are Few-Shot Learners",
            "authors": "Tom B. Brown, Benjamin Mann, Nick Ryder, Melanie Subbiah, et al.",
            "affil": "OpenAI",
            "venue": "NeurIPS 2020 (arXiv: 2005.14165)", "year": 2020,
            "field": "초거대 언어모델, 인-컨텍스트 학습, 스케일링 법칙",
            "file": "language_models_are_few_shot_learners_gpt3.pdf",
            "topic_ko": "추가 학습 없이 예시만으로 태스크를 수행하는 거대 언어모델(GPT-3)",
            "badges": ["Brown et al. (2020)", "OpenAI", "GPT-3 / 175B", "NeurIPS 2020"],
            "terms": [
                ("Few-Shot / Zero-Shot Learning", "퓨샷 / 제로샷 학습", "예시 비교"),
                ("In-Context Learning", "인-컨텍스트 학습", "프롬프트 비유"),
                ("Scaling Laws", "스케일링 법칙", "성능-규모 곡선"),
                ("Autoregressive Language Model", "자기회귀 언어모델", "토큰 생성 도식"),
                ("Prompt Engineering", "프롬프트 엔지니어링", "프롬프트 예시 표"),
                ("Common Crawl Corpus", "Common Crawl 말뭉치", "데이터 구성 설명"),
                ("Sparse Transformer", "희소 트랜스포머", "Attention 패턴 비교"),
                ("Emergent Capability", "창발적 능력", "스케일 분기점 그래프"),
            ],
        }],
    },
    {
        "week": "w6", "period": "2026-06-29 ~ 2026-07-05",
        "theme": "FLAN (Instruction Tuning)",
        "papers": [{
            "title": "Finetuned Language Models Are Zero-Shot Learners",
            "authors": "Jason Wei, Maarten Bosma, Vincent Y. Zhao, Kelvin Guu, Adams Wei Yu, Brian Lester, Nan Du, Andrew M. Dai, Quoc V. Le",
            "affil": "Google Research",
            "venue": "ICLR 2022 (arXiv: 2109.01652)", "year": 2021,
            "field": "지시문 미세조정, 제로샷 일반화, 멀티태스크 학습",
            "file": "finetuned_language_models_are_zero_shot_learners_flan.pdf",
            "topic_ko": "지시문 기반 미세조정(Instruction Tuning)으로 보지 못한 태스크의 제로샷 성능 향상",
            "badges": ["Wei et al. (2021)", "Google Research", "FLAN", "ICLR 2022"],
            "terms": [
                ("Instruction Tuning", "지시문 미세조정", "예시 변환 표"),
                ("Zero-Shot Generalization", "제로샷 일반화", "태스크 전이 그림"),
                ("Task Cluster", "태스크 클러스터", "클러스터링 다이어그램"),
                ("Prompt Template", "프롬프트 템플릿", "템플릿 예시"),
                ("LaMDA-PT", "LaMDA-PT 베이스 모델", "모델 계보 설명"),
                ("Held-out Task", "보지 못한 태스크", "leave-one-out 도식"),
                ("Natural Instruction", "자연어 지시문", "예시 비교"),
                ("Cross-Task Transfer", "교차 태스크 전이", "전이 패턴 설명"),
            ],
        }],
    },
    {
        "week": "w7", "period": "2026-07-06 ~ 2026-07-12",
        "theme": "Vision-Language Pretraining (CLIP & BLIP)",
        "papers": [
            {
                "title": "Learning Transferable Visual Models From Natural Language Supervision (CLIP)",
                "authors": "Alec Radford, Jong Wook Kim, Chris Hallacy, Aditya Ramesh, et al.",
                "affil": "OpenAI",
                "venue": "ICML 2021 (arXiv: 2103.00020)", "year": 2021,
                "field": "비전-언어 사전학습, 대조학습, 제로샷 이미지 분류",
                "file": "learning_transferable_visual_models_from_natural_language_supervision_clip.pdf",
                "topic_ko": "텍스트와 이미지를 연결하여 멀티모달 AI 시대를 연 핵심 연구(CLIP)",
                "badges": ["Radford et al. (2021)", "OpenAI", "CLIP", "ICML 2021"],
                "terms": [
                    ("Contrastive Learning", "대조 학습", "양/음성 쌍 그림"),
                    ("Image-Text Pair", "이미지-텍스트 쌍", "데이터 예시"),
                    ("Zero-Shot Image Classification", "제로샷 이미지 분류", "프롬프트 분류 설명"),
                    ("Vision Transformer (ViT)", "비전 트랜스포머", "패치 분할 도식"),
                    ("InfoNCE Loss", "InfoNCE 손실", "수식 + 직관"),
                    ("Text/Image Encoder", "텍스트/이미지 인코더", "이중 인코더 구조"),
                    ("WIT Dataset", "WIT 데이터셋", "400M 쌍 규모"),
                    ("Prompt Engineering for Vision", "비전용 프롬프트 엔지니어링", "템플릿 예시"),
                ],
            },
            {
                "title": "BLIP: Bootstrapping Language-Image Pre-training for Unified Vision-Language Understanding and Generation",
                "authors": "Junnan Li, Dongxu Li, Caiming Xiong, Steven Hoi",
                "affil": "Salesforce Research",
                "venue": "ICML 2022 (arXiv: 2201.12086)", "year": 2022,
                "field": "비전-언어 통합, 노이즈 데이터 정제, 캡션 생성",
                "file": "blip_bootstrapping_language_image_pretraining.pdf",
                "topic_ko": "이미지 이해와 텍스트 생성을 통합하고, 노이즈 데이터를 정제해 멀티모달 성능을 극대화",
                "badges": ["Li et al. (2022)", "Salesforce", "BLIP", "ICML 2022"],
                "terms": [
                    ("MED (Multimodal Mixture of Encoder-Decoder)", "MED 구조", "구조 다이어그램"),
                    ("CapFilt (Captioner-Filter)", "캡션-필터링", "부트스트래핑 사이클"),
                    ("ITC / ITM / LM Loss", "이미지-텍스트 대조/매칭/언어 손실", "3가지 손실 비교"),
                    ("Bootstrapping", "부트스트래핑", "노이즈 정제 과정"),
                    ("VQA / Image Captioning", "시각질의응답 / 이미지 캡셔닝", "태스크 예시"),
                ],
            },
        ],
    },
    {
        "week": "w8", "period": "2026-07-13 ~ 2026-07-19",
        "theme": "Mixture of Experts (MoE)",
        "papers": [{
            "title": "Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer",
            "authors": "Noam Shazeer, Azalia Mirhoseini, Krzysztof Maziarz, Andy Davis, Quoc Le, Geoffrey Hinton, Jeff Dean",
            "affil": "Google Brain / Jagiellonian University",
            "venue": "ICLR 2017 (arXiv: 1701.06538)", "year": 2017,
            "field": "조건부 계산, 희소 활성, 모델 확장",
            "file": "outrageously_large_neural_networks_sparsely_gated_moe.pdf",
            "topic_ko": "조건부 계산을 통해 연산 비용을 늘리지 않고 모델 파라미터를 극대화하는 MoE 구조",
            "badges": ["Shazeer et al. (2017)", "Google Brain", "MoE", "ICLR 2017"],
            "terms": [
                ("Mixture of Experts (MoE)", "전문가 혼합", "전문가 분배 도식"),
                ("Sparsely-Gated", "희소 게이팅", "Top-k 게이팅 그림"),
                ("Conditional Computation", "조건부 계산", "동적 라우팅 비유"),
                ("Top-k Gating", "Top-k 게이팅", "수식 + 예시"),
                ("Load Balancing Loss", "부하 균형 손실", "균형 손실 설명"),
                ("Expert Capacity", "전문가 용량", "용량 초과 처리"),
                ("Noisy Top-K Gating", "노이즈 Top-K", "노이즈 추가 이유"),
            ],
        }],
    },
    {
        "week": "w9", "period": "2026-07-20 ~ 2026-07-26",
        "theme": "RAG",
        "papers": [{
            "title": "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks",
            "authors": "Patrick Lewis, Ethan Perez, Aleksandra Piktus, Fabio Petroni, et al.",
            "affil": "Facebook AI Research / UCL / NYU",
            "venue": "NeurIPS 2020 (arXiv: 2005.11401)", "year": 2020,
            "field": "검색-증강 생성, 지식 집약 NLP, 환각 완화",
            "file": "retrieval_augmented_generation_for_knowledge_intensive_nlp_tasks_rag.pdf",
            "topic_ko": "외부 지식을 실시간 검색해 LLM의 환각(Hallucination)을 제어",
            "badges": ["Lewis et al. (2020)", "Meta AI", "RAG", "NeurIPS 2020"],
            "terms": [
                ("Retrieval-Augmented Generation", "검색-증강 생성", "검색→생성 파이프라인"),
                ("Dense Passage Retrieval (DPR)", "밀집 패시지 검색", "임베딩 검색 그림"),
                ("RAG-Sequence vs RAG-Token", "시퀀스/토큰 단위 RAG", "두 변형 비교"),
                ("Hallucination", "환각", "사례 비교"),
                ("BART Generator", "BART 생성기", "생성기 구조"),
                ("FAISS Index", "FAISS 인덱스", "벡터 검색 라이브러리"),
                ("Marginalization", "주변화", "확률 합산 수식"),
                ("Open-Domain QA", "개방형 QA", "벤치마크 설명"),
            ],
        }],
    },
    {
        "week": "w10", "period": "2026-07-27 ~ 2026-08-02",
        "theme": "Adapter (PEFT 초기)",
        "papers": [{
            "title": "Parameter-Efficient Transfer Learning for NLP",
            "authors": "Neil Houlsby, Andrei Giurgiu, Stanisław Jastrzębski, et al.",
            "affil": "Google Research / Jagiellonian University",
            "venue": "ICML 2019 (arXiv: 1902.00751)", "year": 2019,
            "field": "파라미터 효율적 학습, 어댑터 모듈, 전이학습",
            "file": "parameter_efficient_transfer_learning_for_nlp_adapter.pdf",
            "topic_ko": "거대 모델 가중치를 동결하고 작은 병목 레이어(어댑터)만 학습시키는 초기 PEFT 기법",
            "badges": ["Houlsby et al. (2019)", "Google Research", "Adapter", "ICML 2019"],
            "terms": [
                ("Adapter Module", "어댑터 모듈", "병목 구조 그림"),
                ("Bottleneck Layer", "병목 레이어", "down/up projection"),
                ("Frozen Backbone", "동결된 백본", "동결 vs 학습 시각화"),
                ("Parameter-Efficient Fine-Tuning (PEFT)", "파라미터 효율적 미세조정", "비용 비교 표"),
                ("Residual Adapter", "잔차 어댑터", "skip 경로 설명"),
                ("Task-Specific Head", "태스크별 헤드", "헤드 분리 도식"),
            ],
        }],
    },
    {
        "week": "w11", "period": "2026-08-03 ~ 2026-08-09",
        "theme": "LoRA",
        "papers": [{
            "title": "LoRA: Low-Rank Adaptation of Large Language Models",
            "authors": "Edward J. Hu, Yelong Shen, Phillip Wallis, Zeyuan Allen-Zhu, Yuanzhi Li, Shean Wang, Lu Wang, Weizhu Chen",
            "affil": "Microsoft",
            "venue": "ICLR 2022 (arXiv: 2106.09685)", "year": 2021,
            "field": "저차원 적응, 파라미터 효율적 미세조정, 거대 모델",
            "file": "lora_low_rank_adaptation_of_large_language_models.pdf",
            "topic_ko": "적은 자원과 비용으로 초거대 모델을 효율적으로 미세조정(Fine-Tuning)",
            "badges": ["Hu et al. (2021)", "Microsoft", "LoRA", "ICLR 2022"],
            "terms": [
                ("Low-Rank Decomposition", "저랭크 분해", "BA 분해 수식"),
                ("LoRA (Low-Rank Adapter)", "저랭크 어댑터", "ΔW=BA 그림"),
                ("Rank r", "랭크 r", "랭크 선택 효과"),
                ("Merging Weights", "가중치 병합", "추론 시 통합"),
                ("Intrinsic Rank", "내재 랭크", "직관 설명"),
                ("Frozen Pretrained Weights", "동결된 사전학습 가중치", "동결 그림"),
                ("Scaling α/r", "스케일링 인자", "하이퍼파라미터 설명"),
            ],
        }],
    },
    {
        "week": "w12", "period": "2026-08-10 ~ 2026-08-16",
        "theme": "InstructGPT / RLHF",
        "papers": [{
            "title": "Training Language Models to Follow Instructions with Human Feedback",
            "authors": "Long Ouyang, Jeff Wu, Xu Jiang, Diogo Almeida, Carroll L. Wainwright, et al.",
            "affil": "OpenAI",
            "venue": "NeurIPS 2022 (arXiv: 2203.02155)", "year": 2022,
            "field": "RLHF, 인간 피드백 학습, 정렬(Alignment)",
            "file": "training_language_models_to_follow_instructions_with_human_feedback_instructgpt.pdf",
            "topic_ko": "AI가 인간의 의도와 지시 명령어에 정렬(Alignment)되도록 유도",
            "badges": ["Ouyang et al. (2022)", "OpenAI", "InstructGPT / RLHF", "NeurIPS 2022"],
            "terms": [
                ("RLHF (Reinforcement Learning from Human Feedback)", "인간 피드백 강화학습", "3단계 파이프라인"),
                ("Supervised Fine-Tuning (SFT)", "지도 미세조정", "1단계 설명"),
                ("Reward Model (RM)", "보상 모델", "선호도 학습 그림"),
                ("PPO (Proximal Policy Optimization)", "근접 정책 최적화", "정책 업데이트 수식"),
                ("Alignment", "정렬", "HHH(유용/정직/무해) 기준"),
                ("Preference Data", "선호도 데이터", "비교 라벨링 예시"),
                ("KL Penalty", "KL 페널티", "정책 이탈 제어"),
            ],
        }],
    },
    {
        "week": "w13", "period": "2026-08-17 ~ 2026-08-23",
        "theme": "Chain-of-Thought (CoT)",
        "papers": [{
            "title": "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models",
            "authors": "Jason Wei, Xuezhi Wang, Dale Schuurmans, Maarten Bosma, Brian Ichter, Fei Xia, Ed Chi, Quoc Le, Denny Zhou",
            "affil": "Google Research, Brain Team",
            "venue": "NeurIPS 2022 (arXiv: 2201.11903)", "year": 2022,
            "field": "추론(Reasoning), 프롬프트 엔지니어링, 창발적 능력",
            "file": "chain_of_thought_prompting_elicits_reasoning_cot.pdf",
            "topic_ko": "단계별 사고 과정을 유도하여 복잡한 수학·논리 추론 성능을 극대화",
            "badges": ["Wei et al. (2022)", "Google Brain", "CoT", "NeurIPS 2022"],
            "terms": [
                ("Chain-of-Thought (CoT)", "사고의 사슬", "단계 분리 예시"),
                ("Few-Shot CoT Prompting", "퓨샷 CoT 프롬프팅", "프롬프트 템플릿"),
                ("Arithmetic Reasoning", "산술 추론", "GSM8K 벤치마크"),
                ("Commonsense Reasoning", "상식 추론", "벤치마크 예시"),
                ("Symbolic Reasoning", "기호 추론", "예시 비교"),
                ("Emergent Ability", "창발적 능력", "규모 임계점 그래프"),
                ("Self-Consistency", "자기 일관성", "후속 기법 언급"),
            ],
        }],
    },
    {
        "week": "w14", "period": "2026-08-24 ~ 2026-08-30",
        "theme": "Open & Efficient LLMs (LLaMA & MobileLLM)",
        "papers": [
            {
                "title": "LLaMA: Open and Efficient Foundation Language Models",
                "authors": "Hugo Touvron, Thibaut Lavril, Gautier Izacard, et al.",
                "affil": "Meta AI",
                "venue": "arXiv 2023 (arXiv: 2302.13971)", "year": 2023,
                "field": "오픈소스 파운데이션 모델, 효율적 학습, Chinchilla 스케일링",
                "file": "llama_open_and_efficient_foundation_language_models.pdf",
                "topic_ko": "오픈소스 AI 진영의 기폭제가 된 가볍고 강력한 고효율 파운데이션 모델",
                "badges": ["Touvron et al. (2023)", "Meta AI", "LLaMA", "arXiv 2023"],
                "terms": [
                    ("Chinchilla Scaling Laws", "친칠라 스케일링 법칙", "데이터/파라미터 균형"),
                    ("Pre-normalization (RMSNorm)", "사전 정규화 RMSNorm", "정규화 비교"),
                    ("SwiGLU Activation", "SwiGLU 활성함수", "함수 그래프"),
                    ("Rotary Positional Embedding (RoPE)", "RoPE 위치 임베딩", "회전 행렬 설명"),
                    ("FlashAttention", "플래시어텐션", "메모리 최적화"),
                    ("Causal Multi-Head Attention", "인과 멀티헤드 어텐션", "마스크 도식"),
                ],
            },
            {
                "title": "MobileLLM: Optimizing Sub-billion Parameter Language Models for On-Device Use Cases",
                "authors": "Zechun Liu, Changsheng Zhao, et al.",
                "affil": "Meta Reality Labs",
                "venue": "ICML 2024 (arXiv: 2402.14905)", "year": 2024,
                "field": "온디바이스 LLM, 소형 모델 설계, Deep & Thin 아키텍처",
                "file": "mobilellm_optimizing_sub_billion_parameter_language_models.pdf",
                "topic_ko": "모바일 환경에 최적화한 Deep & Thin 구조의 고성능 초소형 LLM 설계",
                "badges": ["Liu et al. (2024)", "Meta", "MobileLLM", "ICML 2024"],
                "terms": [
                    ("Deep and Thin Architecture", "깊고 얇은 아키텍처", "층/폭 비교"),
                    ("Embedding Sharing", "임베딩 공유", "메모리 절감 그림"),
                    ("Grouped Query Attention (GQA)", "그룹 쿼리 어텐션", "MHA/GQA/MQA 비교"),
                    ("Block-wise Weight Sharing", "블록 단위 가중치 공유", "공유 패턴"),
                    ("On-Device Inference", "온디바이스 추론", "지연시간/메모리 표"),
                ],
            },
        ],
    },
    {
        "week": "w15", "period": "2026-08-31 ~ 2026-09-06",
        "theme": "LLM-as-a-Judge",
        "papers": [{
            "title": "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena",
            "authors": "Lianmin Zheng, Wei-Lin Chiang, Ying Sheng, Siyuan Zhuang, et al.",
            "affil": "UC Berkeley / Stanford / CMU / MBZUAI",
            "venue": "NeurIPS 2023 (arXiv: 2306.05685)", "year": 2023,
            "field": "LLM 평가, 자동 평가, 인간 선호도 일치",
            "file": "judging_llm_as_a_judge_with_mt_bench_and_chatbot_arena.pdf",
            "topic_ko": "사람이 아닌 AI를 활용해 서비스의 정성적 품질을 정량 평가하는 기법",
            "badges": ["Zheng et al. (2023)", "UC Berkeley", "LLM-as-a-Judge", "NeurIPS 2023"],
            "terms": [
                ("LLM-as-a-Judge", "심판 LLM", "평가자 역할 설명"),
                ("MT-Bench", "MT-Bench", "다중 턴 벤치마크"),
                ("Chatbot Arena (Elo)", "챗봇 아레나 Elo", "Elo 점수 시스템"),
                ("Pairwise Comparison", "쌍 비교", "선호도 라벨링"),
                ("Position Bias", "위치 편향", "편향 사례"),
                ("Verbosity Bias", "장황함 편향", "편향 사례"),
                ("Self-Enhancement Bias", "자기 강화 편향", "편향 사례"),
            ],
        }],
    },
    {
        "week": "w16", "period": "2026-09-07 ~ 2026-09-13",
        "theme": "DPO & Generative Agents",
        "papers": [
            {
                "title": "Direct Preference Optimization: Your Language Model is Secretly a Reward Model",
                "authors": "Rafael Rafailov, Archit Sharma, Eric Mitchell, Stefano Ermon, Christopher D. Manning, Chelsea Finn",
                "affil": "Stanford University / CZ Biohub",
                "venue": "NeurIPS 2023 (arXiv: 2305.18290)", "year": 2023,
                "field": "정렬, 선호도 학습, RLHF 단순화",
                "file": "direct_preference_optimization_dpo.pdf",
                "topic_ko": "복잡한 보상 모델 없이 인간 선호도를 직접 학습시키는 기법(DPO)",
                "badges": ["Rafailov et al. (2023)", "Stanford", "DPO", "NeurIPS 2023"],
                "terms": [
                    ("Direct Preference Optimization (DPO)", "직접 선호도 최적화", "RLHF 대비 비교"),
                    ("Bradley-Terry Model", "Bradley-Terry 모델", "선호 확률 수식"),
                    ("Implicit Reward", "암묵적 보상", "정책=보상 관계"),
                    ("Reference Model", "참조 모델", "KL 정규화"),
                    ("Preference Pair", "선호 쌍", "(chosen, rejected) 예시"),
                ],
            },
            {
                "title": "Generative Agents: Interactive Simulacra of Human Behavior",
                "authors": "Joon Sung Park, Joseph C. O'Brien, Carrie J. Cai, Meredith Ringel Morris, Percy Liang, Michael S. Bernstein",
                "affil": "Stanford University / Google Research",
                "venue": "UIST 2023 (arXiv: 2304.03442)", "year": 2023,
                "field": "AI 에이전트, 시뮬레이션, 메모리·계획",
                "file": "generative_agents_interactive_simulacra_of_human_behavior.pdf",
                "topic_ko": "메모리와 계획 시스템을 장착하여 인간 행동을 시뮬레이션하는 가상 에이전트",
                "badges": ["Park et al. (2023)", "Stanford / Google", "Generative Agents", "UIST 2023"],
                "terms": [
                    ("Memory Stream", "메모리 스트림", "기억 저장 구조"),
                    ("Reflection", "리플렉션(반추)", "고차 기억 생성"),
                    ("Planning", "계획", "일정 트리"),
                    ("Importance Score", "중요도 점수", "검색 가중치"),
                    ("Sandbox Simulation", "샌드박스 시뮬레이션", "Smallville 환경"),
                ],
            },
        ],
    },
    {
        "week": "w17", "period": "2026-09-14 ~ 2026-09-20",
        "theme": "ReAct",
        "papers": [{
            "title": "ReAct: Synergizing Reasoning and Acting in Language Models",
            "authors": "Shunyu Yao, Jeffrey Zhao, Dian Yu, Nan Du, Izhak Shafran, Karthik Narasimhan, Yuan Cao",
            "affil": "Princeton / Google Brain",
            "venue": "ICLR 2023 (arXiv: 2210.03629)", "year": 2023,
            "field": "AI 에이전트, 추론·행동 결합, 도구 사용",
            "file": "react_synergizing_reasoning_and_acting_in_language_models.pdf",
            "topic_ko": "단순 텍스트 생성을 넘어, 논리적 추론과 외부 행동을 결합한 에이전트",
            "badges": ["Yao et al. (2022)", "Princeton / Google", "ReAct", "ICLR 2023"],
            "terms": [
                ("ReAct (Reason + Act)", "추론-행동 결합", "Thought-Act-Obs 사이클"),
                ("Thought-Action-Observation Loop", "사고-행동-관찰 루프", "트레이스 예시"),
                ("Tool Use", "도구 사용", "검색 API 예시"),
                ("Agent Trajectory", "에이전트 궤적", "단계 시각화"),
                ("HotpotQA / FEVER", "HotpotQA / FEVER", "벤치마크 설명"),
                ("ALFWorld / WebShop", "ALFWorld / WebShop", "상호작용 환경"),
            ],
        }],
    },
    {
        "week": "w18", "period": "2026-09-21 ~ 2026-09-27",
        "theme": "Toolformer",
        "papers": [{
            "title": "Toolformer: Language Models Can Teach Themselves to Use Tools",
            "authors": "Timo Schick, Jane Dwivedi-Yu, Roberto Dessì, Roberta Raileanu, Maria Lomeli, Luke Zettlemoyer, Nicola Cancedda, Thomas Scialom",
            "affil": "Meta AI / Universitat Pompeu Fabra",
            "venue": "NeurIPS 2023 (arXiv: 2302.04761)", "year": 2023,
            "field": "도구 사용 학습, 자기 지도 학습, API 호출",
            "file": "toolformer_language_models_can_teach_themselves_to_use_tools.pdf",
            "topic_ko": "AI가 웹 검색, 계산기, API 등 외부 툴을 스스로 선택해 사용하는 구조",
            "badges": ["Schick et al. (2023)", "Meta AI", "Toolformer", "NeurIPS 2023"],
            "terms": [
                ("Tool Use Self-Supervision", "도구 사용 자기지도", "데이터 부트스트래핑"),
                ("API Call Annotation", "API 호출 주석", "예시 데이터"),
                ("Calculator / QA / Search / Translate / Calendar", "5종 도구", "도구 종류 표"),
                ("In-Context Demonstration", "인-컨텍스트 시연", "프롬프트 예시"),
                ("Loss Filtering", "손실 기반 필터링", "유용한 호출 선별"),
                ("Decoded API Response", "디코딩된 API 응답", "응답 통합 방식"),
            ],
        }],
    },
    {
        "week": "w19", "period": "2026-09-28 ~ 2026-10-04",
        "theme": "Self-RAG",
        "papers": [{
            "title": "Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection",
            "authors": "Akari Asai, Zeqiu Wu, Yizhong Wang, Avirup Sil, Hannaneh Hajishirzi",
            "affil": "University of Washington / Allen Institute for AI / IBM Research",
            "venue": "ICLR 2024 (arXiv: 2310.11511)", "year": 2023,
            "field": "검색-증강 생성, 자기 반성, 적응적 검색",
            "file": "self_rag_learning_to_retrieve_generate_and_critique.pdf",
            "topic_ko": "AI가 검색 문서의 가치를 스스로 평가하고 필터링하는 진화형 RAG",
            "badges": ["Asai et al. (2023)", "UW / AI2", "Self-RAG", "ICLR 2024"],
            "terms": [
                ("Self-Reflection", "자기 반성", "비평 토큰 도식"),
                ("Reflection Tokens", "반성 토큰", "Retrieve/IsRel/IsSup/IsUse"),
                ("Adaptive Retrieval", "적응적 검색", "조건부 검색 흐름"),
                ("Critique Model", "비평 모델", "비평 토큰 생성"),
                ("Tree-of-Decoding", "디코딩 트리", "후보 평가 그림"),
                ("Citation / Attribution", "출처 표기", "근거 추적"),
            ],
        }],
    },
    {
        "week": "w20", "period": "2026-10-05 ~ 2026-10-11",
        "theme": "Multi-Agent / Compound AI Systems",
        "papers": [
            {
                "title": "AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation",
                "authors": "Qingyun Wu, Gagan Bansal, Jieyu Zhang, Yiran Wu, Beibin Li, et al.",
                "affil": "Microsoft Research / Penn State / U. Washington / Xidian",
                "venue": "arXiv 2023 / COLM 2024 (arXiv: 2308.08155)", "year": 2024,
                "field": "멀티-에이전트 프레임워크, LLM 협업, 자동화",
                "file": "autogen_enabling_next_gen_llm_applications_via_multi_agent.pdf",
                "topic_ko": "여러 AI 에이전트가 협력·대화하며 복잡한 문제를 스스로 해결하는 프레임워크",
                "badges": ["Wu et al. (2023)", "Microsoft Research", "AutoGen", "COLM 2024"],
                "terms": [
                    ("Multi-Agent Conversation", "다중 에이전트 대화", "역할 다이어그램"),
                    ("Conversable Agent", "대화 가능 에이전트", "기본 클래스"),
                    ("UserProxyAgent / AssistantAgent", "사용자 프록시 / 어시스턴트", "역할 분리"),
                    ("Group Chat", "그룹 채팅", "라우팅 그림"),
                    ("Tool / Code Execution", "도구·코드 실행", "샌드박스 흐름"),
                ],
            },
            {
                "title": "The Shift from Models to Compound AI Systems",
                "authors": "Matei Zaharia, Omar Khattab, Lingjiao Chen, Jared Quincy Davis, et al.",
                "affil": "UC Berkeley (BAIR Blog)",
                "venue": "Berkeley BAIR Blog 2024",  "year": 2024,
                "field": "AI 시스템 아키텍처, 복합 시스템 설계",
                "file": "shift_from_models_to_compound_ai_systems_berkeley_blog.html",
                "topic_ko": "단일 LLM 성능 향상을 넘어, 시스템 아키텍처 관점의 AI 엔지니어링 전환 필요성 제안",
                "badges": ["Zaharia et al. (2024)", "UC Berkeley", "Compound AI Systems", "BAIR Blog"],
                "terms": [
                    ("Compound AI System", "복합 AI 시스템", "다중 컴포넌트 그림"),
                    ("Model vs System", "모델 vs 시스템 관점", "패러다임 비교"),
                    ("Control Logic", "제어 로직", "오케스트레이션"),
                    ("Programmatic Pipelines (DSPy)", "프로그램형 파이프라인", "DSPy 예시"),
                    ("System Evaluation", "시스템 단위 평가", "평가 어려움"),
                ],
            },
        ],
    },
    {
        "week": "w21", "period": "2026-10-12 ~ 2026-10-18",
        "theme": "TurboQuant (Vector Quantization)",
        "papers": [{
            "title": "TurboQuant: Online Vector Quantization with Near-optimal Distortion Rate",
            "authors": "Amir Zandieh, Majid Daliri, Majid Hadian, Vahab Mirrokni",
            "affil": "Google Research",
            "venue": "arXiv 2025 (arXiv: 2504.19874)", "year": 2025,
            "field": "벡터 양자화, 모델 압축, 추론 최적화",
            "file": "turboquant_online_vector_quantization.pdf",
            "topic_ko": "온라인 상태에서 벡터 양자화를 초고속으로 수행하여 추론 지연·메모리 낭비를 줄이는 압축 기술",
            "badges": ["Zandieh et al. (2025)", "Google Research", "TurboQuant", "arXiv 2025"],
            "terms": [
                ("Vector Quantization (VQ)", "벡터 양자화", "기본 개념 그림"),
                ("Online Quantization", "온라인 양자화", "오프라인 vs 온라인"),
                ("Distortion Rate", "왜곡율", "정의 + 의미"),
                ("Random Rotation / Hadamard", "랜덤 회전 / Hadamard", "전처리 효과"),
                ("Codebook", "코드북", "양자화 사전"),
                ("KV Cache Compression", "KV 캐시 압축", "응용 시나리오"),
                ("Near-optimal Bound", "준최적 한계", "이론적 보장"),
            ],
        }],
    },
    {
        "week": "w22", "period": "2026-10-19 ~ 2026-10-25",
        "theme": "Long Context Survey",
        "papers": [{
            "title": "A Comprehensive Survey on Long Context Language Modeling",
            "authors": "Jiaheng Liu, Dawei Zhu, Zhiqi Bai, Yancheng He, et al.",
            "affil": "Nanjing University / 멀티기관 공동",
            "venue": "arXiv 2025 (arXiv: 2503.17407)", "year": 2025,
            "field": "장문맥 LLM, 컨텍스트 확장, 평가 방법론",
            "file": "a_comprehensive_survey_on_long_context_language_modeling.pdf",
            "topic_ko": "컨텍스트 윈도우의 확장 역사와 대용량 정보 주입 시 발생하는 정보 소실 패턴 분석",
            "badges": ["Liu et al. (2025)", "Nanjing U. 외", "Long Context Survey", "arXiv 2025"],
            "terms": [
                ("Long Context Window", "장문맥 윈도우", "1K → 1M 토큰 추세"),
                ("Position Extrapolation (RoPE, ALiBi)", "위치 외삽", "RoPE/ALiBi 비교"),
                ("Lost-in-the-Middle", "중간 정보 소실", "U자형 정확도 곡선"),
                ("Needle-in-a-Haystack", "건초더미 속 바늘", "평가 벤치마크"),
                ("KV Cache Optimization", "KV 캐시 최적화", "메모리 곡선"),
                ("Sparse / Linear Attention", "희소 / 선형 어텐션", "복잡도 비교"),
                ("Retrieval-Augmented Long Context", "검색-증강 장문맥", "RAG 보완"),
                ("Context Compression", "컨텍스트 압축", "요약 토큰 그림"),
            ],
        }],
    },
]

# ---------------- HTML 템플릿 ----------------
CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Malgun Gothic', '맑은 고딕', sans-serif; background: #f0f4f8; color: #2d3748; line-height: 1.8; }
.hero { background: linear-gradient(135deg, #1a365d 0%, #2b6cb0 50%, #3182ce 100%); color: white; padding: 60px 40px; text-align: center; }
.hero h1 { font-size: 2.4rem; font-weight: 700; margin-bottom: 12px; }
.hero p { font-size: 1.1rem; opacity: 0.9; }
.badge { display: inline-block; background: rgba(255,255,255,0.2); border: 1px solid rgba(255,255,255,0.4); border-radius: 20px; padding: 4px 16px; font-size: 0.85rem; margin: 8px 4px; }
.container { max-width: 1000px; margin: 0 auto; padding: 40px 20px; }
.section { background: white; border-radius: 12px; padding: 32px; margin-bottom: 28px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
.section h2 { font-size: 1.5rem; color: #1a365d; border-left: 5px solid #3182ce; padding-left: 16px; margin-bottom: 20px; }
.section h3 { font-size: 1.15rem; color: #2b6cb0; margin: 18px 0 10px 0; }
table { width: 100%; border-collapse: collapse; margin-top: 12px; }
th { background: #2b6cb0; color: white; padding: 12px 16px; text-align: left; font-size: 0.9rem; }
td { padding: 12px 16px; border-bottom: 1px solid #e2e8f0; font-size: 0.9rem; vertical-align: top; }
tr:nth-child(even) td { background: #f7fafc; }
.task-list { list-style: none; }
.task-list li { padding: 14px 16px; margin-bottom: 10px; border-radius: 8px; display: flex; align-items: flex-start; gap: 14px; }
.task-list li .num { background: #3182ce; color: white; border-radius: 50%; width: 28px; height: 28px; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 0.9rem; flex-shrink: 0; }
.task-list li.t1 { background: #ebf8ff; border-left: 4px solid #3182ce; }
.task-list li.t2 { background: #f0fff4; border-left: 4px solid #38a169; }
.task-list li.t3 { background: #fffaf0; border-left: 4px solid #dd6b20; }
.task-list li.t4 { background: #faf5ff; border-left: 4px solid #805ad5; }
.task-list li.t5 { background: #fff5f5; border-left: 4px solid #e53e3e; }
.deliverable-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; margin-top: 16px; }
.deliverable-card { border-radius: 10px; padding: 20px; }
.deliverable-card h4 { font-size: 1.05rem; margin-bottom: 8px; }
.deliverable-card p { font-size: 0.88rem; color: #4a5568; }
.dc1 { background: #ebf8ff; border: 1px solid #bee3f8; } .dc1 h4 { color: #2b6cb0; }
.dc2 { background: #f0fff4; border: 1px solid #c6f6d5; } .dc2 h4 { color: #276749; }
.dc3 { background: #fffaf0; border: 1px solid #fbd38d; } .dc3 h4 { color: #c05621; }
.dc4 { background: #faf5ff; border: 1px solid #d6bcfa; } .dc4 h4 { color: #553c9a; }
.improvement-box { background: #f7fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 16px; margin-top: 12px; }
.improvement-box h4 { color: #2d3748; font-size: 0.95rem; margin-bottom: 8px; }
.improvement-box ul { padding-left: 20px; font-size: 0.88rem; color: #4a5568; }
.improvement-box ul li { margin-bottom: 4px; }
.evaluation-criteria { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin-top: 12px; }
.ec-item { background: #edf2f7; border-radius: 8px; padding: 14px; text-align: center; }
.ec-item .score { font-size: 1.8rem; font-weight: 700; color: #3182ce; }
.ec-item .label { font-size: 0.82rem; color: #4a5568; margin-top: 4px; }
.timeline { border-left: 3px solid #3182ce; padding-left: 24px; margin-top: 12px; }
.timeline-item { position: relative; margin-bottom: 20px; }
.timeline-item::before { content: ''; position: absolute; left: -30px; top: 6px; width: 12px; height: 12px; background: #3182ce; border-radius: 50%; }
.timeline-item h4 { font-size: 0.95rem; color: #1a365d; font-weight: 700; }
.timeline-item p { font-size: 0.85rem; color: #4a5568; margin-top: 4px; }
.note-box { background: #fffbeb; border: 1px solid #f6e05e; border-radius: 8px; padding: 16px; margin-top: 16px; }
.note-box p { font-size: 0.88rem; color: #744210; }
.paper-card { background: #f8fafc; border: 1px solid #cbd5e0; border-radius: 10px; padding: 20px; margin-bottom: 16px; }
.paper-card h3 { color: #1a365d; margin-bottom: 10px; }
footer { text-align: center; padding: 24px; color: #718096; font-size: 0.85rem; }
"""

def esc(s): return html.escape(str(s))

def render_paper_info_table(papers):
    rows = []
    for p in papers:
        rows.append(f"""
    <table>
      <tr><th colspan="2">{esc(p['title'])}</th></tr>
      <tr><td><strong>저자</strong></td><td>{esc(p['authors'])}</td></tr>
      <tr><td><strong>소속</strong></td><td>{esc(p['affil'])}</td></tr>
      <tr><td><strong>발표</strong></td><td>{esc(p['venue'])}</td></tr>
      <tr><td><strong>분야</strong></td><td>{esc(p['field'])}</td></tr>
      <tr><td><strong>주제(한 줄)</strong></td><td>{esc(p['topic_ko'])}</td></tr>
      <tr><td><strong>파일</strong></td><td>{esc(p['file'])}</td></tr>
    </table>""")
    return "\n".join(rows)

def render_terms_table(papers):
    out = []
    for p in papers:
        out.append(f"<h3>📌 [{esc(p['title'].split(':')[0])}] 전문용어</h3>")
        out.append("<table><tr><th>원어</th><th>한글 표기</th><th>해설 방식</th></tr>")
        for orig, ko, how in p['terms']:
            out.append(f"<tr><td>{esc(orig)}</td><td>{esc(ko)}</td><td>{esc(how)}</td></tr>")
        out.append("</table>")
    return "\n".join(out)

def render_badges(badges):
    return "\n    ".join(f'<span class="badge">{esc(b)}</span>' for b in badges)

def render_week(w):
    multi = len(w['papers']) > 1
    title = f"{w['week'].upper()} · {w['theme']}"
    subtitle = " / ".join(p['title'].split(':')[0] for p in w['papers'])
    # 모든 논문의 badge 모아서 표시 (대표 1개씩만)
    all_badges = []
    for p in w['papers']:
        all_badges.extend(p['badges'][:2])
    all_badges = list(dict.fromkeys(all_badges))  # 중복 제거

    deliverables_html = """
      <div class="deliverable-card dc1"><h4>📄 계획서 (현재 파일)</h4><p>00_계획서.html<br>전체 작업 계획 및 구조 정의</p></div>
      <div class="deliverable-card dc2"><h4>🌐 한글 번역본</h4><p>01_한글번역.html<br>논문 전체 번역 + 전문용어/수식 해설<br>(원문 토글 기능 포함)</p></div>
      <div class="deliverable-card dc3"><h4>📊 분석 리포트</h4><p>02_분석리포트.html<br>논문 구조·방법론·실험 심층 분석</p></div>
      <div class="deliverable-card dc4"><h4>✨ 핵심 요약</h4><p>03_핵심요약.html<br>1페이지 치트시트 + 시각화 요약</p></div>"""

    multi_note = ""
    if multi:
        multi_note = f"""
  <div class="note-box" style="background:#eff6ff; border-color:#93c5fd;">
    <p>📚 <strong>이번 주차는 {len(w['papers'])}개 논문을 함께 다룹니다.</strong> 두 논문은 주제적으로 연결되어 있으므로 한 폴더에서 통합 분석합니다. 각 산출물 HTML 안에서는 논문을 명확히 구분하여 섹션을 분리합니다.</p>
  </div>"""

    papers_overview = ""
    for p in w['papers']:
        papers_overview += f"""
    <div class="paper-card">
      <h3>📘 {esc(p['title'])}</h3>
      <p><strong>발표:</strong> {esc(p['venue'])} · <strong>저자:</strong> {esc(p['authors'])}</p>
      <p style="margin-top:8px;"><strong>핵심 주제:</strong> {esc(p['topic_ko'])}</p>
    </div>"""

    html_doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>논문 분석 계획서 - {esc(w['theme'])}</title>
<script>
MathJax = {{ tex: {{ inlineMath: [['$','$'],['\\\\(','\\\\)']], displayMath: [['$$','$$']] }} }};
</script>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
<style>{CSS}</style>
</head>
<body>

<div class="hero">
  <h1>📋 논문 분석 작업 계획서</h1>
  <p>{esc(title)} · {esc(w['period'])}</p>
  <p style="margin-top:6px; font-size:0.95rem;">{esc(subtitle)}</p>
  <div style="margin-top:16px;">
    {render_badges(all_badges)}
  </div>
</div>

<div class="container">

  <div class="section">
    <h2>0. 이번 주차 개요</h2>
    <p style="font-size:0.95rem; color:#4a5568;">
      <strong>주차:</strong> {esc(w['week'].upper())} &nbsp;|&nbsp;
      <strong>공부 기간:</strong> {esc(w['period'])} &nbsp;|&nbsp;
      <strong>테마:</strong> {esc(w['theme'])}
    </p>
    {papers_overview}
  </div>

  <div class="section">
    <h2>1. 대상 논문 정보</h2>
    {render_paper_info_table(w['papers'])}
  </div>

  <div class="section">
    <h2>2. 작업 개요 및 산출물</h2>
    <div class="deliverable-grid">{deliverables_html}
    </div>
  </div>

  <div class="section">
    <h2>3. 세부 작업 계획</h2>
    <ul class="task-list">
      <li class="t1"><div class="num">1</div><div>
        <strong>한글 번역 (01_한글번역.html)</strong><br>
        <span style="font-size:0.88rem;color:#4a5568;">논문 전체(초록, 서론, 본문, 실험, 결론, 참고문헌)를 자연스러운 한국어로 번역. 전문 용어는 원어와 한글을 병기하고 수식에는 직관적 해설을 추가. 비전문가도 이해할 수 있도록 각 섹션에 "쉬운 설명" 박스 제공. <strong>모든 본문 문단에 원문 토글 기능(class="tr")을 적용</strong>한다.</span>
      </div></li>
      <li class="t2"><div class="num">2</div><div>
        <strong>분석 리포트 (02_분석리포트.html)</strong><br>
        <span style="font-size:0.88rem;color:#4a5568;">연구 배경, 핵심 기여, 방법론 상세 분석, 실험 결과 해석, 한계점, 후속 연구에 미친 영향까지 전문적으로 분석. 구조 다이어그램·결과 비교표·알고리즘 의사코드 포함.</span>
      </div></li>
      <li class="t3"><div class="num">3</div><div>
        <strong>핵심 요약 (03_핵심요약.html)</strong><br>
        <span style="font-size:0.88rem;color:#4a5568;">1페이지 치트시트 형식으로 핵심 개념·주요 수식·실험 결과·의의를 한눈에 시각화. 다크 테마 인포그래픽 스타일.</span>
      </div></li>
      <li class="t4"><div class="num">4</div><div>
        <strong>자체 평가 및 개선 (3회 이상)</strong><br>
        <span style="font-size:0.88rem;color:#4a5568;">각 파일 생성 후 정확성·완성도·가독성·용어 해설 충분성 기준으로 평가, 미흡한 부분을 개선하는 사이클을 최소 3회 반복.</span>
      </div></li>
      <li class="t5"><div class="num">5</div><div>
        <strong>GUIDE.md 준수 확인</strong><br>
        <span style="font-size:0.88rem;color:#4a5568;">루트의 GUIDE.md(파일 구조, HTML 작성 규칙, 용어/수식 기준, 색상 테마, 원문 토글 규칙)에 어긋나지 않는지 최종 점검.</span>
      </div></li>
    </ul>
  </div>

  <div class="section">
    <h2>4. 전문용어 및 수식 처리 기준</h2>
    {render_terms_table(w['papers'])}

    <h3>📐 수식 처리 원칙</h3>
    <div class="improvement-box">
      <h4>수식 해설 포함 기준</h4>
      <ul>
        <li>모든 수식 앞에 "이 수식이 말하는 것" 해설 박스 추가</li>
        <li>각 기호(변수)의 의미를 명시</li>
        <li>수식의 직관적 의미를 일상 언어로 재설명</li>
        <li>복잡한 수식은 비유로 먼저 소개 (초등학생 수준)</li>
        <li>MathJax(LaTeX) 사용 — 인라인 $...$, 디스플레이 $$...$$</li>
      </ul>
    </div>
  </div>

  <div class="section">
    <h2>5. 자체 평가 기준</h2>
    <div class="evaluation-criteria">
      <div class="ec-item"><div class="score">①</div><div class="label">번역 정확성<br><small>원문 의미 충실도</small></div></div>
      <div class="ec-item"><div class="score">②</div><div class="label">완성도<br><small>누락 섹션 없음</small></div></div>
      <div class="ec-item"><div class="score">③</div><div class="label">가독성<br><small>레이아웃·시각화</small></div></div>
      <div class="ec-item"><div class="score">④</div><div class="label">용어 해설<br><small>비전문가 이해 가능</small></div></div>
      <div class="ec-item"><div class="score">⑤</div><div class="label">수식 해설<br><small>직관적 설명 포함</small></div></div>
      <div class="ec-item"><div class="score">⑥</div><div class="label">분석 깊이<br><small>비판적 시각 포함</small></div></div>
    </div>
    <div class="improvement-box" style="margin-top:20px;">
      <h4>개선 사이클 (최소 3회)</h4>
      <ul>
        <li><strong>1차:</strong> 번역 오류 수정, 누락 용어 해설 추가, 수식 정확성 점검</li>
        <li><strong>2차:</strong> 가독성·레이아웃·색상 정비, 분석 깊이 보강, 비유 추가</li>
        <li><strong>3차:</strong> 최종 검토 — 전문가/비전문가 관점 동시 점검, 링크·MathJax 동작 확인</li>
      </ul>
    </div>
  </div>

  <div class="section">
    <h2>6. 작업 일정</h2>
    <div class="timeline">
      <div class="timeline-item"><h4>Step 1 · PDF 텍스트 추출</h4><p>pdfplumber로 extracted_text.txt 생성</p></div>
      <div class="timeline-item"><h4>Step 2 · 계획서 (현재 파일)</h4><p>00_계획서.html — 전체 방향 정의</p></div>
      <div class="timeline-item"><h4>Step 3 · 한글 번역본</h4><p>01_한글번역.html — 번역 + 용어/수식 해설 + 원문 토글</p></div>
      <div class="timeline-item"><h4>Step 4 · 분석 리포트</h4><p>02_분석리포트.html — 심층 분석</p></div>
      <div class="timeline-item"><h4>Step 5 · 핵심 요약</h4><p>03_핵심요약.html — 인포그래픽 치트시트</p></div>
      <div class="timeline-item"><h4>Step 6 · 자체 평가 3회</h4><p>각 파일 검토·개선·확정</p></div>
    </div>
  </div>
{multi_note}
  <div class="note-box">
    <p>⚠️ <strong>주의:</strong> 모든 전문 용어와 수식은 해설과 함께 제공한다. 번역은 직역보다 의역을 우선하되 기술 정확성을 유지한다. <strong>GUIDE.md §4.2의 원문 토글 규칙(모든 본문 문단 클릭 시 영어 원문 표시, data-tr 매핑의 무결성)</strong>을 반드시 준수한다. 표·그림 캡션과 수식 자체는 토글 대상에서 제외.</p>
  </div>

</div>

<footer>
  <p>계획서 작성일: 2026.05.30 | 주차: {esc(w['week'].upper())} ({esc(w['period'])}) | 위치: c:\\_proj\\study_for_article_of_ai\\{esc(w['week'])}\\</p>
</footer>

</body>
</html>
"""
    return html_doc


def main():
    for w in WEEKS:
        out_dir = os.path.join(BASE, w['week'])
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "00_계획서.html")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(render_week(w))
        print(f"[OK] {out_path}")

if __name__ == "__main__":
    main()
