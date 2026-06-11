# -*- coding: utf-8 -*-
"""w2/01_한글번역.html 생성기 (Bahdanau et al., 2014)
서브에이전트 반복 실패로 직접 작성.
"""
import json, os

OUT = r"c:\_proj\study_for_article_of_ai\w2\01_한글번역.html"

# (id, 한글번역, 영문원문) — 본문 순서대로 (초록→결론)
# 영문 원문은 PDF extracted.txt 기반. 표/그림 캡션/수식은 제외(토글 대상 아님, GUIDE.md §4.2).
PARAS = [
    # 초록
    ("abs1",
     "신경망 기계번역(NMT)은 최근 제안된 기계번역 접근 방식이다. 전통적 통계 기반 기계번역과 달리, "
     "NMT는 단일 신경망 하나를 학습시켜 번역 성능을 직접 최대화한다.",
     "Neural machine translation is a recently proposed approach to machine translation. Unlike the traditional "
     "statistical machine translation, the neural machine translation aims at building a single neural network "
     "that can be jointly tuned to maximize the translation performance."),
    ("abs2",
     "최근 제안된 NMT 모델 대부분은 인코더–디코더 계열에 속하며, 원문 문장을 고정 길이 벡터로 압축한 뒤 "
     "디코더가 그 벡터로부터 번역을 생성한다. 본 논문은 이 고정 길이 벡터가 기본 인코더–디코더 구조 성능 향상의 "
     "병목이라고 추측하고, 모델이 타깃 단어 예측에 필요한 원문 부분을 자동으로 (소프트) 탐색할 수 있도록 "
     "구조를 확장하는 방안을 제안한다 — 명시적 하드 분할 없이 말이다.",
     "The models proposed recently for neural machine translation often belong to a family of encoder–decoders "
     "and encode a source sentence into a fixed-length vector from which a decoder generates a translation. "
     "In this paper, we conjecture that the use of a fixed-length vector is a bottleneck in improving the "
     "performance of this basic encoder–decoder architecture, and propose to extend this by allowing a model "
     "to automatically (soft-)search for parts of a source sentence that are relevant to predicting a target "
     "word, without having to form these parts as a hard segment explicitly."),
    ("abs3",
     "이 새 접근법으로 영어–프랑스어 번역 과제에서 기존 최고 수준의 구문 기반 시스템에 필적하는 번역 성능을 "
     "달성했다. 또한 정성적 분석 결과, 모델이 찾아낸 (소프트) 정렬은 우리의 직관과 잘 부합함을 보였다.",
     "With this new approach, we achieve a translation performance comparable to the existing state-of-the-art "
     "phrase-based system on the task of English-to-French translation. Furthermore, qualitative analysis "
     "reveals that the (soft-)alignments found by the model agree well with our intuition."),

    # 1. 서론
    ("intro1",
     "신경망 기계번역은 새롭게 등장한 접근법으로, Kalchbrenner & Blunsom(2013), Sutskever et al.(2014), "
     "Cho et al.(2014b)에 의해 최근 제안되었다. 여러 작은 하위 구성요소를 별도로 튜닝하는 전통적 구문 기반 시스템과 달리, "
     "NMT는 문장을 읽고 정확한 번역을 출력하는 하나의 큰 신경망을 구축·학습한다.",
     "Neural machine translation is a newly emerging approach to machine translation, recently proposed by "
     "Kalchbrenner and Blunsom (2013), Sutskever et al. (2014) and Cho et al. (2014b). Unlike the traditional "
     "phrase-based translation system (see, e.g., Koehn et al., 2003) which consists of many small sub-components "
     "that are tuned separately, neural machine translation attempts to build and train a single, large neural "
     "network that reads a sentence and outputs a correct translation."),
    ("intro2",
     "제안된 대부분의 NMT 모델은 인코더–디코더 계열에 속하며, 각 언어마다 인코더와 디코더를 둔다. "
     "인코더 신경망이 원문 문장을 읽어 고정 길이 벡터로 인코딩하고, 디코더는 그 벡터로부터 번역을 출력한다. "
     "인코더–디코더 시스템 전체는 주어진 원문에 대한 정답 번역의 확률을 최대화하도록 공동 학습된다.",
     "Most of the proposed neural machine translation models belong to a family of encoder–decoders, with an "
     "encoder and a decoder for each language. An encoder neural network reads and encodes a source sentence "
     "into a fixed-length vector. A decoder then outputs a translation from the encoded vector. The whole "
     "encoder–decoder system, which consists of the encoder and the decoder for a language pair, is jointly "
     "trained to maximize the probability of a correct translation given a source sentence."),
    ("intro3",
     "이 접근의 잠재적 문제는 신경망이 원문의 모든 필요한 정보를 고정 길이 벡터로 압축해야 한다는 점이다. "
     "이로 인해 긴 문장 — 특히 학습 코퍼스보다 긴 문장 — 을 다루기 어렵다. Cho et al.(2014b)은 실제로 "
     "기본 인코더–디코더의 성능이 입력 문장 길이가 늘어남에 따라 급격히 저하됨을 보였다.",
     "A potential issue with this encoder–decoder approach is that a neural network needs to be able to "
     "compress all the necessary information of a source sentence into a fixed-length vector. This may make "
     "it difficult for the neural network to cope with long sentences, especially those that are longer than "
     "the sentences in the training corpus. Cho et al. (2014b) showed that indeed the performance of a basic "
     "encoder–decoder deteriorates rapidly as the length of an input sentence increases."),
    ("intro4",
     "이 문제를 해결하기 위해, 우리는 정렬과 번역을 함께 학습하는 인코더–디코더 확장 모델을 도입한다. "
     "제안 모델은 번역에서 한 단어를 생성할 때마다 원문에서 가장 관련 있는 정보가 모인 위치 집합을 (소프트) 탐색한다. "
     "그런 다음 이 원문 위치들과 연관된 컨텍스트 벡터와 이전에 생성한 타깃 단어들을 바탕으로 다음 타깃 단어를 예측한다.",
     "In order to address this issue, we introduce an extension to the encoder–decoder model which learns to "
     "align and translate jointly. Each time the proposed model generates a word in a translation, it "
     "(soft-)searches for a set of positions in a source sentence where the most relevant information is "
     "concentrated. The model then predicts a target word based on the context vectors associated with these "
     "source positions and all the previous generated target words."),
    ("intro5",
     "이 접근의 기본 인코더–디코더와 가장 중요한 차이는 입력 문장 전체를 단일 고정 길이 벡터로 인코딩하려 하지 않는다는 점이다. "
     "대신 입력 문장을 벡터의 시퀀스로 인코딩하고, 번역을 디코딩하면서 그 벡터들의 부분집합을 적응적으로 선택한다. "
     "이 덕분에 NMT 모델은 문장 길이에 상관없이 모든 정보를 고정 길이 벡터로 짜낼 필요에서 해방되어 긴 문장을 더 잘 처리할 수 있다.",
     "The most important distinguishing feature of this approach from the basic encoder–decoder is that it "
     "does not attempt to encode a whole input sentence into a single fixed-length vector. Instead, it encodes "
     "the input sentence into a sequence of vectors and chooses a subset of these vectors adaptively while "
     "decoding the translation. This frees a neural translation model from having to squash all the information "
     "of a source sentence, regardless of its length, into a fixed-length vector. We show this allows a model "
     "to cope better with long sentences."),
    ("intro6",
     "본 논문에서 우리는 정렬과 번역을 함께 학습하는 제안 방식이 기본 인코더–디코더보다 번역 성능을 유의미하게 향상시킴을 보인다. "
     "개선 효과는 긴 문장에서 더 뚜렷하지만, 모든 길이에서 관찰된다. 영어–프랑스어 번역에서 단일 모델로 전통적 구문 기반 시스템에 "
     "필적하는 성능을 달성했으며, 정성 분석은 제안 모델이 원문–타깃 문장 간에 언어학적으로 타당한 (소프트) 정렬을 찾아냄을 보였다.",
     "In this paper, we show that the proposed approach of jointly learning to align and translate achieves "
     "significantly improved translation performance over the basic encoder–decoder approach. The improvement "
     "is more apparent with longer sentences, but can be observed with sentences of any length. On the task "
     "of English-to-French translation, the proposed approach achieves, with a single model, a translation "
     "performance comparable, or close, to the conventional phrase-based system. Furthermore, qualitative "
     "analysis reveals that the proposed model finds a linguistically plausible (soft-)alignment between a "
     "source sentence and the corresponding target sentence."),

    # 2. 배경
    ("bg1",
     "확률적 관점에서 번역은 원문 x가 주어졌을 때 조건부 확률 p(y|x)를 최대화하는 타깃 문장 y를 찾는 것과 동등하다. "
     "NMT에서는 병렬 학습 코퍼스로 문장 쌍의 조건부 확률을 최대화하도록 매개변수화된 모델을 적합시킨다. "
     "조건부 분포가 학습되면, 원문에 대응하는 번역은 그 확률을 최대화하는 문장을 탐색하여 생성된다.",
     "From a probabilistic perspective, translation is equivalent to finding a target sentence y that maximizes "
     "the conditional probability of y given a source sentence x, i.e., argmax_y p(y | x). In neural machine "
     "translation, we fit a parameterized model to maximize the conditional probability of sentence pairs using "
     "a parallel corpus. Once the conditional distribution is learned by a translation model, given a source "
     "sentence a corresponding translation can be generated by searching for the sentence that maximizes the "
     "conditional probability."),
    ("bg2",
     "최근 여러 논문이 신경망으로 이 조건부 분포를 직접 학습하자고 제안했다. 이 NMT 접근은 보통 두 구성요소로 이뤄진다: "
     "첫째는 원문 x를 인코딩하고, 둘째는 타깃 문장 y로 디코딩한다. 예컨대 Cho et al.(2014a)과 Sutskever et al.(2014)는 "
     "두 RNN을 써서 가변 길이 원문을 고정 길이 벡터로 인코딩하고 그 벡터를 가변 길이 타깃 문장으로 디코딩했다.",
     "Recently, a number of papers have proposed the use of neural networks to directly learn this conditional "
     "distribution. This neural machine translation approach typically consists of two components, the first "
     "of which encodes a source sentence x and the second decodes to a target sentence y. For instance, two "
     "recurrent neural networks (RNN) were used by (Cho et al., 2014a) and (Sutskever et al., 2014) to encode "
     "a variable-length source sentence into a fixed-length vector and to decode the vector into a "
     "variable-length target sentence."),
    ("bg3",
     "꽤 새로운 접근법임에도 NMT는 이미 유망한 결과를 보였다. Sutskever et al.(2014)은 LSTM 기반 RNN으로 영어–프랑스어 "
     "번역에서 기존 구문 기반 시스템에 근접한 성능을 보고했다. 기존 번역 시스템에 신경망 구성요소를 추가하는 — 가령 구문 표의 "
     "구문 쌍 점수화나 후보 번역 재정렬 — 방식으로는 기존 SOTA를 능가하기도 했다.",
     "Despite being a quite new approach, neural machine translation has already shown promising results. "
     "Sutskever et al. (2014) reported that the neural machine translation based on RNNs with long short-term "
     "memory (LSTM) units achieves close to the state-of-the-art performance of the conventional phrase-based "
     "machine translation system on an English-to-French translation task. Adding neural components to existing "
     "translation systems, for instance, to score the phrase pairs in the phrase table (Cho et al., 2014a) or "
     "to re-rank candidate translations (Sutskever et al., 2014), has allowed to surpass the previous "
     "state-of-the-art performance level."),
    ("bg4",
     "여기서는 Cho et al.(2014a)과 Sutskever et al.(2014)이 제안한 RNN 인코더–디코더 프레임워크를 간단히 설명한다. "
     "이 프레임워크 위에 우리는 정렬과 번역을 동시에 학습하는 새로운 구조를 쌓는다. "
     "인코더–디코더에서 인코더는 입력 문장 — 벡터 시퀀스 x=(x₁,…,x_Tx) — 을 읽어 벡터 c로 변환한다. "
     "가장 흔한 방식은 RNN으로 h_t = f(x_t, h_{t-1}) 및 c = q({h_1,…,h_Tx}) 를 계산하는 것이다. "
     "예로 Sutskever et al.(2014)은 f로 LSTM을, q로는 마지막 hidden state를 그대로 쓴다.",
     "Here, we describe briefly the underlying framework, called RNN Encoder–Decoder, proposed by Cho et al. "
     "(2014a) and Sutskever et al. (2014) upon which we build a novel architecture that learns to align and "
     "translate simultaneously. In the Encoder–Decoder framework, an encoder reads the input sentence, a "
     "sequence of vectors x=(x_1,...,x_Tx), into a vector c. The most common approach is to use an RNN such "
     "that h_t = f(x_t, h_{t-1}) and c = q({h_1,...,h_Tx}), where h_t is a hidden state at time t, and c is "
     "a vector generated from the sequence of the hidden states. f and q are some nonlinear functions. "
     "Sutskever et al. (2014) used an LSTM as f and q({h_1,...,h_T}) = h_T, for instance."),
    ("bg5",
     "디코더는 컨텍스트 벡터 c와 이전에 예측된 단어들 {y_1,…,y_{t'-1}}이 주어졌을 때 다음 단어 y_{t'}을 예측하도록 학습된다. "
     "즉, 디코더는 결합 확률을 순서대로 분해해 번역 y의 확률을 정의한다: p(y) = ∏_t p(y_t | {y_1,…,y_{t-1}}, c). "
     "RNN을 쓰면 각 조건부 확률은 p(y_t | {y_1,…,y_{t-1}}, c) = g(y_{t-1}, s_t, c) 로 모델링된다.",
     "The decoder is often trained to predict the next word y_{t'} given the context vector c and all the "
     "previously predicted words {y_1,...,y_{t'-1}}. In other words, the decoder defines a probability over "
     "the translation y by decomposing the joint probability into the ordered conditionals: "
     "p(y) = prod_{t=1}^T p(y_t | {y_1,...,y_{t-1}}, c). With an RNN, each conditional probability is modeled "
     "as p(y_t | {y_1,...,y_{t-1}}, c) = g(y_{t-1}, s_t, c), where g is a nonlinear, potentially multi-layered, "
     "function that outputs the probability of y_t, and s_t is the hidden state of the RNN."),

    # 3. 학습 정렬·번역 모델
    ("model1",
     "이 절에서는 NMT를 위한 새 구조를 제안한다. 새 구조는 인코더로 양방향 RNN을 사용하고, 번역을 디코딩하는 동안 "
     "원문 문장을 탐색하는 듯한 디코더를 사용한다 (절 3.1).",
     "In this section, we propose a novel architecture for neural machine translation. The new architecture "
     "consists of a bidirectional RNN as an encoder (Sec. 3.2) and a decoder that emulates searching through "
     "a source sentence during decoding a translation (Sec. 3.1)."),
    ("model2",
     "새 모델 구조에서, 각 조건부 확률을 다음과 같이 정의한다: p(y_i | y_1,…,y_{i-1}, x) = g(y_{i-1}, s_i, c_i), "
     "여기서 s_i는 시간 i의 RNN hidden state로 s_i = f(s_{i-1}, y_{i-1}, c_i) 로 계산된다. "
     "기존 인코더–디코더 접근과 달리, 여기서는 확률이 각 타깃 단어 y_i마다 별개의 컨텍스트 벡터 c_i에 조건부임에 주목하라.",
     "In a new model architecture, we define each conditional probability as: p(y_i | y_1,...,y_{i-1}, x) = "
     "g(y_{i-1}, s_i, c_i), where s_i is an RNN hidden state for time i, computed by s_i = f(s_{i-1}, y_{i-1}, c_i). "
     "It should be noted that unlike the existing encoder–decoder approach, here the probability is conditioned "
     "on a distinct context vector c_i for each target word y_i."),
    ("model3",
     "컨텍스트 벡터 c_i는 인코더가 입력 문장을 매핑한 annotation 시퀀스 (h_1,…,h_Tx) 에 의존한다. "
     "각 annotation h_i는 입력 시퀀스 전체의 정보를 — 특히 i번째 단어 주변에 강한 초점을 두고 — 담는다. "
     "다음 절에서 annotation 계산법을 상세히 설명한다.",
     "The context vector c_i depends on a sequence of annotations (h_1,...,h_Tx) to which an encoder maps the "
     "input sentence. Each annotation h_i contains information about the whole input sequence with a strong "
     "focus on the parts surrounding the i-th word of the input sequence. We explain in detail how the "
     "annotations are computed in the next section."),
    ("model4",
     "컨텍스트 벡터 c_i는 annotation들의 가중합으로 계산된다. 각 annotation h_j의 가중치 α_{ij}는 "
     "정렬 모델 a(s_{i-1}, h_j)가 매긴 점수를 소프트맥스 정규화한 값이다. 정렬 모델은 "
     "위치 j 주변의 입력과 위치 i의 출력이 얼마나 잘 매칭되는지 점수화하며, 디코더의 직전 hidden state s_{i-1}과 "
     "입력의 j번째 annotation h_j를 기반으로 한다.",
     "The context vector c_i is, then, computed as a weighted sum of these annotations h_j. The weight alpha_{ij} "
     "of each annotation h_j is computed by alpha_{ij} = exp(e_{ij}) / sum_k exp(e_{ik}), where e_{ij} = "
     "a(s_{i-1}, h_j) is an alignment model which scores how well the inputs around position j and the output "
     "at position i match. The score is based on the RNN hidden state s_{i-1} (just before emitting y_i) and "
     "the j-th annotation h_j of the input sentence."),
    ("model5",
     "정렬 모델 a는 시스템의 모든 다른 구성요소와 함께 공동 학습되는 피드포워드 신경망으로 매개변수화한다. "
     "전통적 기계번역과 달리 정렬은 잠재 변수로 간주되지 않는다. 정렬 모델이 소프트 정렬을 직접 계산하므로, "
     "비용 함수의 그래디언트가 역전파될 수 있다. 이 그래디언트로 정렬 모델과 전체 번역 모델을 함께 학습한다.",
     "We parametrize the alignment model a as a feedforward neural network which is jointly trained with all "
     "the other components of the proposed system. Note that unlike in traditional machine translation, the "
     "alignment is not considered to be a latent variable. Instead, the alignment model directly computes a "
     "soft alignment, which allows the gradient of the cost function to be backpropagated through. This "
     "gradient can be used to train the alignment model as well as the whole translation model jointly."),
    ("model6",
     "모든 annotation의 가중합을 취하는 접근은 가능한 정렬에 대한 기대 annotation을 계산하는 것으로 이해할 수 있다. "
     "α_{ij}를 타깃 단어 y_i가 원문 단어 x_j에 정렬(번역)될 확률이라 하면, i번째 컨텍스트 벡터 c_i는 확률 α_{ij}에 대한 "
     "모든 annotation의 기대값이다. 확률 α_{ij}(혹은 연관 에너지 e_{ij})는 다음 상태 s_i 결정과 y_i 생성에서 "
     "직전 hidden state s_{i-1}에 대한 annotation h_j의 중요도를 반영한다. 직관적으로 이는 디코더 내 "
     "attention(어텐션) 메커니즘을 구현한다.",
     "We can understand the approach of taking a weighted sum of all the annotations as computing an expected "
     "annotation, where the expectation is over possible alignments. Let alpha_{ij} be a probability that the "
     "target word y_i is aligned to, or translated from, a source word x_j. Then, the i-th context vector c_i "
     "is the expected annotation over all the annotations with probabilities alpha_{ij}. The probability "
     "alpha_{ij}, or its associated energy e_{ij}, reflects the importance of the annotation h_j with respect "
     "to the previous hidden state s_{i-1} in deciding the next state s_i and generating y_i. Intuitively, "
     "this implements a mechanism of attention in the decoder."),
    ("model7",
     "디코더가 어텐션 메커니즘을 갖게 함으로써, 우리는 인코더가 원문의 모든 정보를 고정 길이 벡터로 인코딩해야 하는 부담에서 해방시킨다. "
     "이 새 접근에서 정보는 annotation 시퀀스 전체에 분산되며, 디코더가 그에 따라 선택적으로 가져갈 수 있다.",
     "By letting the decoder have an attention mechanism, we relieve the encoder from the burden of having to "
     "encode all information in the source sentence into a fixed-length vector. With this new approach the "
     "information can be spread throughout the sequence of annotations, which can be selectively retrieved by "
     "the decoder accordingly."),
    ("model8",
     "일반적 RNN은 입력 시퀀스 x를 첫 심볼 x_1부터 마지막 x_Tx까지 순서대로 읽는다. 그러나 제안 방식에서는 각 단어의 annotation이 "
     "선행 단어뿐 아니라 후속 단어까지 요약하길 원한다. 따라서 양방향 RNN(BiRNN)을 사용한다. "
     "BiRNN은 정방향 RNN과 역방향 RNN으로 구성된다. 정방향 RNN은 입력을 순서대로 읽어 순방향 hidden state 시퀀스를 계산하고, "
     "역방향 RNN은 역순으로 읽어 역방향 hidden state 시퀀스를 만든다.",
     "The usual RNN reads an input sequence x in order starting from the first symbol x_1 to the last one x_Tx. "
     "However, in the proposed scheme, we would like the annotation of each word to summarize not only the "
     "preceding words, but also the following words. Hence, we propose to use a bidirectional RNN (BiRNN, "
     "Schuster and Paliwal, 1997), which has been successfully used recently in speech recognition. A BiRNN "
     "consists of forward and backward RNNs. The forward RNN reads the input sequence as it is ordered (from "
     "x_1 to x_Tx) and calculates a sequence of forward hidden states. The backward RNN reads the sequence in "
     "the reverse order (from x_Tx to x_1), resulting in a sequence of backward hidden states."),
    ("model9",
     "각 단어 x_j의 annotation은 정방향 hidden state와 역방향 hidden state를 연결(concat)하여 얻는다. "
     "이렇게 하면 annotation h_j는 선행 단어와 후속 단어의 요약을 모두 담는다. RNN이 최근 입력을 더 잘 표현하는 경향 덕분에, "
     "annotation h_j는 x_j 주변 단어들에 초점을 둔다. 이 annotation 시퀀스는 이후 디코더와 정렬 모델이 컨텍스트 벡터를 계산하는 데 사용된다.",
     "We obtain an annotation for each word x_j by concatenating the forward hidden state and the backward one, "
     "i.e., h_j = [forward_h_j; backward_h_j]. In this way, the annotation h_j contains the summaries of both "
     "the preceding words and the following words. Due to the tendency of RNNs to better represent recent inputs, "
     "the annotation h_j will be focused on the words around x_j. This sequence of annotations is used by the "
     "decoder and the alignment model later to compute the context vector."),

    # 4. 실험
    ("exp1",
     "영어–프랑스어 번역 과제로 제안 접근을 평가한다. ACL WMT'14의 이중언어 병렬 코퍼스를 사용한다. "
     "비교를 위해 Cho et al.(2014a)이 최근 제안한 RNN 인코더–디코더의 성능도 함께 보고한다. "
     "두 모델 모두 동일한 학습 절차와 데이터셋을 사용한다.",
     "We evaluate the proposed approach on the task of English-to-French translation. We use the bilingual, "
     "parallel corpora provided by ACL WMT '14. As a comparison, we also report the performance of an RNN "
     "Encoder–Decoder which was proposed recently by Cho et al. (2014a). We use the same training procedures "
     "and the same dataset for both models."),
    ("exp2",
     "WMT'14에는 다음의 영–불 병렬 코퍼스가 포함된다: Europarl(61M 단어), news commentary(5.5M), UN(421M), "
     "그리고 90M·272.5M 단어의 크롤 코퍼스 두 개로 총 850M 단어다. Cho et al.(2014a) 절차에 따라 "
     "Axelrod et al.(2011)의 데이터 선택법으로 결합 코퍼스를 348M 단어로 줄였다. 언급된 병렬 코퍼스 외 "
     "단일언어 데이터는 사용하지 않았다.",
     "WMT '14 contains the following English-French parallel corpora: Europarl (61M words), news commentary "
     "(5.5M), UN (421M) and two crawled corpora of 90M and 272.5M words respectively, totaling 850M words. "
     "Following the procedure described in Cho et al. (2014a), we reduce the size of the combined corpus to "
     "have 348M words using the data selection method by Axelrod et al. (2011). We do not use any monolingual "
     "data other than the mentioned parallel corpora, although it may be possible to use a much larger "
     "monolingual corpus to pretrain an encoder."),
    ("exp3",
     "두 종류 모델을 학습한다. 첫째는 RNN 인코더–디코더(RNNencdec, Cho et al. 2014a)이고, 둘째는 우리가 제안한 모델로 "
     "RNNsearch라 부른다. 각 모델을 두 번 학습한다: 먼저 최대 30단어 문장으로(RNNencdec-30, RNNsearch-30), "
     "다음으로 최대 50단어 문장으로(RNNencdec-50, RNNsearch-50). RNNencdec의 인코더와 디코더는 각각 1000개 hidden unit을 갖는다. "
     "RNNsearch의 인코더는 1000 hidden unit의 정방향·역방향 RNN으로 구성되며, 디코더는 1000 hidden unit을 갖는다.",
     "We train two types of models. The first one is an RNN Encoder–Decoder (RNNencdec, Cho et al., 2014a), "
     "and the other is the proposed model, to which we refer as RNNsearch. We train each model twice: first "
     "with the sentences of length up to 30 words (RNNencdec-30, RNNsearch-30) and then with the sentences of "
     "length up to 50 words (RNNencdec-50, RNNsearch-50). The encoder and decoder of the RNNencdec have 1000 "
     "hidden units each. The encoder of the RNNsearch consists of forward and backward recurrent neural "
     "networks (RNN) each having 1000 hidden units. Its decoder has 1000 hidden units."),

    # 5. 결과
    ("res1",
     "표 1은 BLEU 점수로 측정한 번역 성능을 나열한다. 제안한 RNNsearch가 모든 경우에서 기존 RNNencdec을 능가함이 명확하다. "
     "더 중요한 것은 RNNsearch의 성능이 알려진 단어로만 구성된 문장만 고려할 때 기존 구문 기반 번역 시스템(Moses)에 "
     "필적할 만큼 높다는 점이다 — Moses는 RNNsearch와 RNNencdec 학습에 쓴 병렬 코퍼스 외에도 별도의 단일언어 코퍼스(418M 단어)를 사용했음에도.",
     "In Table 1, we list the translation performances measured in BLEU score. It is clear from the table "
     "that in all the cases, the proposed RNNsearch outperforms the conventional RNNencdec. More importantly, "
     "the performance of the RNNsearch is as high as that of the conventional phrase-based translation system "
     "(Moses), when only the sentences consisting of known words are considered. This is a significant "
     "achievement, considering that Moses uses a separate monolingual corpus (418M words) in addition to the "
     "parallel corpora we used to train the RNNsearch and RNNencdec."),
    ("res2",
     "제안 접근의 동기 중 하나는 기본 인코더–디코더 방식에서 고정 길이 컨텍스트 벡터의 사용이었다. 우리는 이 한계가 "
     "기본 인코더–디코더가 긴 문장에서 성능이 떨어지는 원인이라고 추측했다. 그림 2에서 RNNencdec의 성능은 문장 길이가 "
     "커질수록 급격히 떨어진다. 반면 RNNsearch-30과 RNNsearch-50은 모두 문장 길이에 더 robust하다. 특히 RNNsearch-50은 "
     "길이 50 이상의 문장에서도 성능 저하가 없다. 이로써 제안 모델이 기본 인코더–디코더보다 우수함, 그리고 "
     "긴 문장에 강건함이 입증되었다.",
     "One of the motivations behind the proposed approach was the use of a fixed-length context vector in the "
     "basic encoder–decoder approach. We conjectured that this limitation may make the basic encoder–decoder "
     "approach to underperform with long sentences. In Fig. 2, we see that the performance of RNNencdec "
     "dramatically drops as the length of the sentences increases. On the other hand, both RNNsearch-30 and "
     "RNNsearch-50 are more robust to the length of the sentences. RNNsearch-50, especially, shows no "
     "performance deterioration even with sentences of length 50 or more. This superiority of the proposed "
     "model over the basic encoder–decoder is further confirmed by the fact that the RNNsearch-30 even "
     "outperforms RNNencdec-50."),
    ("res3",
     "제안 접근은 생성된 번역의 각 단어와 원문 단어 간 (소프트) 정렬을 직관적으로 들여다볼 수 있게 해준다. "
     "이는 식 (6)의 annotation 가중치 α_{ij}를 시각화함으로써 가능하다(그림 3). 각 그림에서 행렬의 각 행은 "
     "annotation에 결부된 가중치를 나타낸다. 이로부터 우리는 타깃 단어를 생성할 때 원문 어느 위치가 더 중요한지 본다.",
     "The proposed approach provides an intuitive way to inspect the (soft-)alignment between the words in a "
     "generated translation and those in a source sentence. This is done by visualizing the annotation weights "
     "alpha_{ij} from Eq. (6), as in Fig. 3. Each row of a matrix in each plot indicates the weights associated "
     "with the annotations. From this we see which positions in the source sentence were considered more "
     "important when generating the target word."),
    ("res4",
     "그림 3의 정렬에서 영어와 프랑스어 단어 간 정렬은 대체로 단조 증가함을 볼 수 있다. 행렬의 대각선을 따라 강한 가중치를 본다. "
     "그러나 사소하지 않은 비단조 정렬도 다수 관찰된다. 형용사와 명사는 보통 프랑스어와 영어 사이에서 순서가 다르며, "
     "그림 3(a)에서 한 예를 본다 — 모델은 ['European Economic Area']를 ['zone économique européen']으로 올바르게 정렬했다.",
     "Looking at the alignments presented in Fig. 3, it is clear that the alignment of words between English "
     "and French is largely monotonic. We see strong weights along the diagonal of each matrix. However, we "
     "also observe a number of non-trivial, non-monotonic alignments. Adjectives and nouns are typically "
     "ordered differently between French and English, and we see an example in Fig. 3 (a). From this figure, "
     "we see that the model correctly translates a phrase [European Economic Area] into [zone économique "
     "européen]."),

    # 6. 관련 연구
    ("rel1",
     "Graves(2013)는 손글씨 합성 맥락에서 출력 문자 시퀀스를 입력 문자 시퀀스와 정렬하는 유사한 접근을 제안했다. "
     "그러나 정렬은 한 방향으로만 이동하도록 제한되었다. 본 모델은 단순한 가중합으로 모든 annotation에 대한 기대값을 "
     "계산하며, 정렬에 단조성 제약이 없다. 이는 번역에서 형용사·명사 순서 차이 같은 비단조 정렬을 자연스럽게 처리한다.",
     "Graves (2013) proposed a similar alignment approach in the context of handwriting synthesis, where the "
     "alignment was restricted to predict only positions that move in one direction. In contrast, our model "
     "computes a weighted sum over all annotations without any monotonicity constraint, which naturally handles "
     "non-monotonic alignments such as those between adjectives and nouns in different word-order languages."),

    # 7. 결론
    ("conc1",
     "관행적인 NMT 접근법(인코더–디코더)은 원문 전체를 고정 길이 벡터로 인코딩한 뒤 디코딩한다. 우리는 고정 길이 컨텍스트 벡터의 사용이 "
     "긴 문장 번역에 문제가 된다고 추측했다. Cho et al.(2014b)와 Pouget-Abadie et al.(2014)의 실험적 관찰을 바탕으로 본 논문은 "
     "이 문제를 해결하는 새 구조를 제안했다.",
     "The conventional approach to neural machine translation, called an encoder–decoder approach, encodes a "
     "whole input sentence into a fixed-length vector from which a translation will be decoded. We conjectured "
     "that the use of a fixed-length context vector is problematic for translating long sentences, based on a "
     "recent empirical study reported by Cho et al. (2014b) and Pouget-Abadie et al. (2014). In this paper, we "
     "proposed a novel architecture that addresses this issue."),
    ("conc2",
     "우리는 기본 인코더–디코더를 확장하여 모델이 — 명시적으로든 소프트하게든 — 타깃 단어를 생성할 때 입력 단어 집합, "
     "혹은 인코더가 계산한 annotation을 (소프트) 탐색하게 했다. 이로써 모델은 원문 전체를 고정 길이 벡터로 인코딩해야 하는 부담에서 벗어났고, "
     "다음 타깃 단어 생성에 관련된 정보에만 초점을 둘 수 있게 되었다. 이는 NMT 시스템이 더 긴 문장에서도 좋은 결과를 낼 수 있다는 큰 긍정적 효과를 가져온다.",
     "We extended the basic encoder–decoder by letting a model (soft-)search for a set of input words, or their "
     "annotations computed by an encoder, when generating each target word. This frees the model from having "
     "to encode a whole source sentence into a fixed-length vector, and also lets the model focus only on "
     "information relevant to the generation of the next target word. This has a major positive impact on the "
     "ability of the neural machine translation system to yield good results on longer sentences."),
    ("conc3",
     "기존 기계번역 시스템과 달리 정렬 메커니즘을 포함한 번역 시스템의 모든 부품 — 정렬 모델까지 — 이 더 나은 번역을 만들 로그확률을 향해 공동 학습된다. "
     "RNNsearch라 부른 제안 모델을 영어–프랑스어 번역 과제에 검증했다. 실험에서 RNNsearch는 기존 인코더–디코더 모델(RNNencdec)을 문장 길이와 무관하게 "
     "유의하게 능가했고, 원문 문장 길이에 훨씬 강건했다. 정성 분석에서 RNNsearch가 생성한 (소프트) 정렬을 조사한 결과, 모델이 "
     "각 타깃 단어를 원문의 관련 단어·annotation과 올바르게 정렬할 수 있음을 결론지었다.",
     "Unlike existing machine translation systems, all of the pieces of the translation system, including the "
     "alignment mechanism, are jointly trained towards a better log-probability of producing correct translations. "
     "We tested the proposed model, called RNNsearch, on the task of English-to-French translation. The "
     "experiment revealed that the proposed RNNsearch outperforms the conventional encoder–decoder model "
     "(RNNencdec) significantly, regardless of the sentence length and that it is much more robust to the "
     "length of a source sentence. From the qualitative analysis where we investigated the (soft-)alignment "
     "generated by the RNNsearch, we were able to conclude that the model can correctly align each target word "
     "with the relevant words, or their annotations, in the source sentence as it generated a correct translation."),
    ("conc4",
     "아마도 더 중요한 것은 제안 접근이 기존 구문 기반 통계 기계번역에 필적하는 번역 성능을 달성했다는 점이다. 이는 놀라운 결과인데, "
     "제안 구조 — 혹은 NMT 계열 전체 — 가 올해에야 본격 제안되었기 때문이다. 우리는 여기 제안한 구조가 더 나은 기계번역과 자연어 일반의 "
     "더 나은 이해를 향한 유망한 단계라 믿는다.",
     "Perhaps more importantly, the proposed approach achieves a translation performance comparable to the "
     "existing phrase-based statistical machine translation. It is a striking result, considering that the "
     "proposed architecture, or the whole family of neural machine translation, has only been proposed as "
     "recently as this year. We believe the architecture proposed here is a promising step toward better "
     "machine translation and a better understanding of natural languages in general."),
    ("conc5",
     "향후 과제 중 하나는 알 수 없거나 희귀한 단어를 더 잘 다루는 것이다. NMT가 더 널리 쓰이고 모든 맥락에서 기존 SOTA를 대체하려면 필요하다.",
     "One of challenges left for the future is to better handle unknown, or rare words. This will be required "
     "for the model to be more widely used and to match the performance of current state-of-the-art machine "
     "translation systems in all contexts."),
]

TERMS = [
    ("Encoder–Decoder", "인코더가 원문을 벡터로 압축하고 디코더가 그 벡터에서 번역을 생성하는 신경망 구조."),
    ("BiRNN (양방향 RNN)", "정방향·역방향 RNN을 함께 써 단어 양옆 문맥을 모두 담는 RNN."),
    ("Alignment", "타깃 단어가 원문의 어느 위치 단어와 대응되는지 나타내는 정렬."),
    ("Attention", "디코더가 매 단어 생성 시 원문 어디에 주목할지 가중치로 결정하는 메커니즘."),
    ("Context vector $c_i$", "annotation들의 가중합 — 디코더 i번째 단어 생성에 쓰일 원문 요약."),
    ("Soft alignment", "이산 결정이 아닌 확률 가중치로 표현되어 미분 가능한 정렬."),
    ("Annotation $h_j$", "BiRNN이 단어 x_j 위치에서 계산한 양방향 hidden state — 단어 주변 문맥 요약."),
    ("BLEU", "후보 번역의 n-gram이 참조 번역과 얼마나 일치하는지 측정하는 자동 평가 지표(0~100)."),
]

FORMULAS = [
    ("컨텍스트 벡터 (Context Vector)",
     r"$$c_i = \sum_{j=1}^{T_x} \alpha_{ij} h_j$$",
     [("$c_i$", "디코더 i번째 시점의 컨텍스트 벡터"),
      ("$\\alpha_{ij}$", "타깃 i와 원문 j 사이 정렬 가중치(확률)"),
      ("$h_j$", "원문 j번째 단어의 BiRNN annotation"),
      ("$T_x$", "원문 길이")],
     "원문 전체를 한 벡터로 짜내지 않고, 매 타깃 단어마다 필요한 부분만 가중평균으로 가져옴."),
    ("정렬 가중치 (Alignment Weight)",
     r"$$\alpha_{ij} = \frac{\exp(e_{ij})}{\sum_{k=1}^{T_x} \exp(e_{ik})}$$",
     [("$\\alpha_{ij}$", "0~1 사이의 정렬 확률(합 = 1)"),
      ("$e_{ij}$", "정렬 에너지 점수"),
      ("softmax", "에너지를 확률로 정규화")],
     "정렬 점수에 softmax를 적용해 확률처럼 정규화 — 어디에 얼마나 주목할지를 부드럽게 표현."),
    ("정렬 에너지 (Alignment Energy)",
     r"$$e_{ij} = a(s_{i-1}, h_j) = v_a^\top \tanh(W_a s_{i-1} + U_a h_j)$$",
     [("$s_{i-1}$", "디코더 직전 hidden state"),
      ("$h_j$", "원문 j번째 annotation"),
      ("$v_a, W_a, U_a$", "정렬 모델의 학습 파라미터"),
      ("$\\tanh$", "비선형 활성화 함수")],
     "디코더 상태와 원문 annotation의 매칭 정도를 작은 피드포워드 망으로 점수화 — 함께 학습됨."),
    ("디코더 출력 확률 (Decoder Output)",
     r"$$p(y_i \mid y_1, \ldots, y_{i-1}, \mathbf{x}) = g(y_{i-1}, s_i, c_i)$$",
     [("$y_i$", "타깃 i번째 단어"),
      ("$s_i$", "디코더 i번째 hidden state"),
      ("$c_i$", "i번째 컨텍스트 벡터(원문 주목 결과)"),
      ("$g$", "비선형 출력 함수(보통 softmax 분류기)")],
     "기존 모델과 달리 각 타깃 단어마다 별개의 $c_i$를 사용 — 매번 원문 어디를 볼지 새로 결정."),
]

# 영문 원문은 JS originals-data JSON
ORIGINALS = {pid: orig for pid, _, orig in PARAS}

CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Malgun Gothic','맑은 고딕',sans-serif; background: #f7f9fc; color: #2d3748; line-height: 1.9; font-size: 15px; }
.hero { background: linear-gradient(135deg,#134e4a 0%,#0d9488 60%,#14b8a6 100%); color: white; padding: 60px 40px; text-align: center; }
.hero h1 { font-size: 2rem; font-weight: 700; margin-bottom: 8px; }
.hero .subtitle { font-size: 1.1rem; opacity: 0.85; margin-bottom: 16px; }
.badge { display: inline-block; background: rgba(255,255,255,0.2); border: 1px solid rgba(255,255,255,0.35); border-radius: 20px; padding: 4px 14px; font-size: 0.82rem; margin: 4px; }
nav { background: #0d9488; position: sticky; top: 0; z-index: 100; padding: 10px 40px; display: flex; gap: 18px; overflow-x: auto; }
nav a { color: rgba(255,255,255,0.85); text-decoration: none; font-size: 0.85rem; white-space: nowrap; padding: 4px 8px; border-radius: 4px; }
nav a:hover { background: rgba(255,255,255,0.15); color: white; }
.container { max-width: 960px; margin: 0 auto; padding: 40px 20px; }
.paper-section { background: white; border-radius: 12px; padding: 36px; margin-bottom: 28px; box-shadow: 0 2px 10px rgba(0,0,0,0.07); border-top: 5px solid #0d9488; }
.paper-section h2 { font-size: 1.5rem; color: #134e4a; margin-bottom: 18px; display: flex; align-items: center; gap: 10px; }
.paper-section h3 { font-size: 1.15rem; color: #0d9488; margin: 24px 0 12px 0; border-left: 4px solid #0d9488; padding-left: 12px; }
p { margin-bottom: 14px; }
.usage-banner { background: linear-gradient(90deg,#fef3c7,#fde68a); border: 1px solid #f59e0b; border-radius: 10px; padding: 14px 20px; margin: 20px 0 8px; font-size: 0.92rem; color: #78350f; }
.term-box { background: #f0fdfa; border: 1px solid #a7f3d0; border-radius: 8px; padding: 12px 16px; margin: 10px 0; }
.term-box .term-header { font-weight: 700; color: #065f46; font-size: 0.9rem; margin-bottom: 6px; }
.term-box .term-body { font-size: 0.88rem; color: #1f2937; }
.term-badge { display: inline-block; background: #0d9488; color: white; border-radius: 4px; padding: 1px 7px; font-size: 0.78rem; margin-right: 6px; }
.formula-box { background: #f8faff; border: 2px solid #bfdbfe; border-radius: 10px; padding: 20px; margin: 18px 0; }
.formula-box .formula-title { font-weight: 700; color: #1e40af; font-size: 0.95rem; margin-bottom: 10px; }
.formula-content { text-align: center; padding: 12px 0; font-size: 1.1rem; }
.formula-explain { background: #eff6ff; border-radius: 6px; padding: 12px 14px; margin-top: 12px; }
.formula-explain .fe-title { font-weight: 700; font-size: 0.85rem; color: #1e40af; margin-bottom: 6px; }
.formula-explain ul { padding-left: 18px; font-size: 0.87rem; color: #374151; }
.formula-explain ul li { margin-bottom: 5px; }
.formula-simple { background: #fef3c7; border-left: 4px solid #f59e0b; padding: 10px 14px; margin-top: 10px; border-radius: 0 6px 6px 0; font-size: 0.88rem; color: #78350f; }
.easy-box { background: #fffbeb; border: 1px solid #fde68a; border-radius: 8px; padding: 14px 18px; margin: 14px 0; }
.easy-box .easy-header { font-weight: 700; color: #92400e; font-size: 0.9rem; margin-bottom: 6px; }
.easy-box .easy-body { font-size: 0.88rem; color: #451a03; line-height: 1.7; }
.original { background: #f1f5f9; border-left: 4px solid #94a3b8; padding: 10px 14px; margin: 10px 0; font-style: italic; font-size: 0.85rem; color: #475569; border-radius: 0 6px 6px 0; }
.tr { cursor: pointer; position: relative; padding: 4px 10px 4px 14px; border-left: 3px solid transparent; border-radius: 0 6px 6px 0; transition: background .15s, border-color .15s; }
.tr:hover { background: #f0fdfa; border-left-color: #14b8a6; }
.tr.active { background: #ecfdf5; border-left-color: #0d9488; }
.tr::after { content: "📖"; position: absolute; right: 8px; top: 6px; font-size: 0.75rem; opacity: 0; transition: opacity .15s; }
.tr:hover::after, .tr.active::after { opacity: 0.65; }
.orig-hidden { display: none; background: #fffbeb; border-left: 4px solid #f59e0b; padding: 12px 16px; margin: 8px 0 16px 14px; font-style: italic; font-size: 0.85rem; color: #78350f; border-radius: 0 8px 8px 0; line-height: 1.65; }
.orig-hidden.show { display: block; }
.orig-hidden::before { content: "📖 원문 (Original): "; font-weight: 700; font-style: normal; color: #92400e; display: block; margin-bottom: 4px; font-size: 0.78rem; letter-spacing: 0.4px; }
.toggle-controls { position: fixed; right: 20px; bottom: 20px; display: flex; flex-direction: column; gap: 8px; z-index: 200; }
.toggle-controls button { background: #0d9488; color: white; border: 0; border-radius: 24px; padding: 10px 16px; font-size: 0.82rem; cursor: pointer; box-shadow: 0 4px 12px rgba(13,148,136,0.35); font-family: inherit; }
.toggle-controls button:hover { background: #0f766e; }
footer { text-align: center; padding: 30px; color: #94a3b8; font-size: 0.82rem; border-top: 1px solid #e2e8f0; margin-top: 20px; }
"""

JS = r"""
(() => {
  const items = Array.from(document.querySelectorAll('.tr'));
  const data = JSON.parse(document.getElementById('originals-data').textContent);

  function ensureOrigBox(el) {
    let box = el.nextElementSibling;
    if (!box || !box.classList || !box.classList.contains('orig-hidden')) {
      box = document.createElement('div');
      box.className = 'orig-hidden';
      const id = el.getAttribute('data-tr');
      box.textContent = data[id] || '(원문 없음)';
      el.parentNode.insertBefore(box, el.nextSibling);
    }
    return box;
  }

  items.forEach(el => {
    el.addEventListener('click', () => {
      const box = ensureOrigBox(el);
      box.classList.toggle('show');
      el.classList.toggle('active');
    });
  });

  document.getElementById('btn-expand-all').addEventListener('click', () => {
    items.forEach(el => {
      const box = ensureOrigBox(el);
      box.classList.add('show');
      el.classList.add('active');
    });
  });
  document.getElementById('btn-collapse-all').addEventListener('click', () => {
    document.querySelectorAll('.orig-hidden.show').forEach(b => b.classList.remove('show'));
    document.querySelectorAll('.tr.active').forEach(b => b.classList.remove('active'));
  });
})();
"""

# section structure: id -> (제목, 섹션 시작 문단들의 prefix)
SECTIONS = [
    ("abstract", "📄 초록 (Abstract)", ["abs"]),
    ("intro", "1. 서론 (Introduction)", ["intro"]),
    ("background", "2. 배경: 신경망 기계번역 (Background)", ["bg"]),
    ("model", "3. 정렬과 번역을 함께 학습하기 (Learning to Align and Translate)", ["model"]),
    ("experiment", "4. 실험 설정 (Experiment Settings)", ["exp"]),
    ("results", "5. 결과 (Results)", ["res"]),
    ("related", "6. 관련 연구 (Related Work)", ["rel"]),
    ("conclusion", "7. 결론 (Conclusion)", ["conc"]),
]

EASY_BOXES = {
    "abstract": ("📚 한 줄로", "긴 문장을 한 벡터에 다 욱여넣지 말고, 매 단어 번역할 때마다 원문 어느 부분을 볼지 그때그때 정해서 보자."),
    "intro": ("🧒 쉽게 비유하면", "외국어 책 한 페이지를 통째로 외워서 번역하려면 어렵죠? 대신 한 줄씩 번역할 때마다 책에서 필요한 단어들만 골라 보면 훨씬 쉬워요. 이게 어텐션이에요."),
    "background": ("🔁 RNN 인코더-디코더란?", "원문을 순서대로 읽으며 단 하나의 요약 벡터를 만들고, 그 벡터에서 번역을 한 단어씩 뽑아내는 구조. 짧으면 잘 되지만, 길어지면 요약이 부실해져요."),
    "model": ("🎯 핵심 아이디어", "원문 단어 하나하나에 양옆 문맥을 담은 '메모(annotation)'를 붙여두고, 번역 단어를 만들 때마다 그 메모들 중 어디를 얼마나 볼지 가중치(α)를 계산해 가중평균(c)을 만들어 사용해요."),
    "experiment": ("⚙️ 실험 한 줄", "WMT'14 영→불 348M 단어로 두 모델(RNNencdec vs RNNsearch)을 각각 30/50 단어 길이로 학습."),
    "results": ("📊 핵심 결과", "RNNsearch-50의 BLEU 26.75 vs 기본 RNNencdec-50의 17.82. 긴 문장(>30 단어)에서 차이가 극적으로 벌어집니다."),
    "related": ("📎 비교 한 줄", "Graves의 손글씨 정렬은 단방향 제약, 본 모델은 비단조 정렬도 자유롭게 — 영어-프랑스어처럼 어순이 다른 언어쌍에 자연스럽게 맞음."),
    "conclusion": ("✅ 마무리", "고정 길이 벡터의 한계를 정렬+어텐션으로 풀어 인간 직관에도 부합하는 번역을 얻음. 어텐션은 이후 Transformer로 발전해 모든 현대 LLM의 기반이 되었습니다."),
}

def html_escape(s):
    return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

def render():
    parts = []
    parts.append("""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>한글 번역 - Neural Machine Translation by Jointly Learning to Align and Translate</title>
<script>
MathJax = {
  tex: { inlineMath: [['$', '$'], ['\\\\(', '\\\\)']], displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']] },
  options: { skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre'] }
};
</script>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
<style>""" + CSS + """</style>
</head>
<body>

<div class="hero">
  <h1>🌐 Neural Machine Translation by Jointly Learning to Align and Translate</h1>
  <div class="subtitle">정렬과 번역을 함께 학습하는 신경망 기계번역 (Attention 메커니즘의 탄생)</div>
  <div>
    <span class="badge">한글 번역본</span>
    <span class="badge">Bahdanau, Cho, Bengio (2014)</span>
    <span class="badge">ICLR 2015</span>
    <span class="badge">원문 토글 지원</span>
  </div>
</div>

<nav>""")
    for sid, title, _ in SECTIONS:
        parts.append(f'  <a href="#{sid}">{title}</a>\n')
    parts.append('  <a href="#terms">전문용어</a>\n  <a href="#formulas">수식</a>\n</nav>\n\n')
    parts.append('<div class="container">\n')

    # 사용 안내 배너
    parts.append("""<div class="usage-banner">
<b>📖 사용법:</b> 한글 번역 문단을 클릭하면 영어 원문이 토글됩니다. 우측 하단 버튼으로 일괄 펼치기/접기도 가능합니다.
</div>
""")

    # 섹션
    for sid, title, prefixes in SECTIONS:
        parts.append(f'<section id="{sid}" class="paper-section">\n')
        parts.append(f'  <h2>{title}</h2>\n')
        easy = EASY_BOXES.get(sid)
        if easy:
            parts.append(f'  <div class="easy-box"><div class="easy-header">{easy[0]}</div><div class="easy-body">{html_escape(easy[1])}</div></div>\n')
        # 문단들
        for pid, kor, _eng in PARAS:
            if any(pid.startswith(p) for p in prefixes):
                parts.append(f'  <p class="tr" data-tr="{pid}">{html_escape(kor)}</p>\n')
        # 모델 섹션에는 수식 박스 삽입
        if sid == "model":
            parts.append('  <h3>📐 핵심 수식</h3>\n')
            for ftitle, fcontent, syms, intuition in FORMULAS:
                parts.append('  <div class="formula-box">\n')
                parts.append(f'    <div class="formula-title">{ftitle}</div>\n')
                parts.append(f'    <div class="formula-content">{fcontent}</div>\n')
                parts.append('    <div class="formula-explain"><div class="fe-title">기호 의미</div><ul>\n')
                for sym, desc in syms:
                    parts.append(f'      <li>{sym} : {html_escape(desc)}</li>\n')
                parts.append('    </ul></div>\n')
                parts.append(f'    <div class="formula-simple">💡 직관: {html_escape(intuition)}</div>\n')
                parts.append('  </div>\n')
        parts.append('</section>\n\n')

    # 전문용어
    parts.append('<section id="terms" class="paper-section">\n  <h2>📚 핵심 전문용어 정리</h2>\n')
    for term, desc in TERMS:
        parts.append(f'  <div class="term-box"><div class="term-header"><span class="term-badge">용어</span>{term}</div><div class="term-body">{html_escape(desc)}</div></div>\n')
    parts.append('</section>\n\n')

    # 수식 모음 (이미 model 섹션에 있으니 요약 표만)
    parts.append('<section id="formulas" class="paper-section">\n  <h2>🧮 수식 요약</h2>\n')
    parts.append('  <p style="font-size:0.92rem;color:#475569">위 3절에 상세 설명. 핵심 4개 수식 한눈에:</p>\n')
    parts.append('  <table style="width:100%;border-collapse:collapse;margin-top:14px;font-size:0.9rem"><thead><tr style="background:#0d9488;color:white"><th style="padding:10px;text-align:left">이름</th><th style="padding:10px;text-align:left">수식</th></tr></thead><tbody>\n')
    for ftitle, fcontent, _, _ in FORMULAS:
        parts.append(f'    <tr><td style="padding:10px;border-bottom:1px solid #e2e8f0">{ftitle}</td><td style="padding:10px;border-bottom:1px solid #e2e8f0">{fcontent}</td></tr>\n')
    parts.append('  </tbody></table>\n</section>\n\n')

    parts.append('</div>\n')
    parts.append('<footer>📄 Bahdanau, D., Cho, K., &amp; Bengio, Y. (2015). Neural Machine Translation by Jointly Learning to Align and Translate. ICLR 2015. arXiv:1409.0473</footer>\n')
    parts.append('<div class="toggle-controls"><button id="btn-expand-all">📖 원문 모두 펼치기</button><button id="btn-collapse-all">📕 모두 접기</button></div>\n')
    parts.append('\n<script type="application/json" id="originals-data">\n')
    parts.append(json.dumps(ORIGINALS, ensure_ascii=False))
    parts.append('\n</script>\n')
    parts.append('<script>' + JS + '</script>\n')
    parts.append('</body></html>\n')
    return ''.join(parts)

def main():
    html = render()
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[OK] {OUT}")
    print(f"  크기: {os.path.getsize(OUT):,} bytes")
    print(f"  줄 수: {html.count(chr(10))}")
    print(f"  data-tr 개수: {len(PARAS)}")
    print(f"  섹션 수: {len(SECTIONS)}")

if __name__ == "__main__":
    main()
