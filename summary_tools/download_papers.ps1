# 논문 일괄 다운로드 스크립트
$ErrorActionPreference = 'Continue'
$base = 'c:\_proj\study_for_article_of_ai'

$papers = @(
  @{ Week='w2';  Id='1409.0473';  Name='neural_machine_translation_by_jointly_learning_to_align_and_translate.pdf' },
  @{ Week='w3';  Id='1706.03762'; Name='attention_is_all_you_need.pdf' },
  @{ Week='w4';  Id='1810.04805'; Name='bert_pretraining_of_deep_bidirectional_transformers.pdf' },
  @{ Week='w5';  Id='2005.14165'; Name='language_models_are_few_shot_learners_gpt3.pdf' },
  @{ Week='w6';  Id='2109.01652'; Name='finetuned_language_models_are_zero_shot_learners_flan.pdf' },
  @{ Week='w7';  Id='2103.00020'; Name='learning_transferable_visual_models_from_natural_language_supervision_clip.pdf' },
  @{ Week='w7';  Id='2201.12086'; Name='blip_bootstrapping_language_image_pretraining.pdf' },
  @{ Week='w8';  Id='1701.06538'; Name='outrageously_large_neural_networks_sparsely_gated_moe.pdf' },
  @{ Week='w9';  Id='2005.11401'; Name='retrieval_augmented_generation_for_knowledge_intensive_nlp_tasks_rag.pdf' },
  @{ Week='w10'; Id='1902.00751'; Name='parameter_efficient_transfer_learning_for_nlp_adapter.pdf' },
  @{ Week='w11'; Id='2106.09685'; Name='lora_low_rank_adaptation_of_large_language_models.pdf' },
  @{ Week='w12'; Id='2203.02155'; Name='training_language_models_to_follow_instructions_with_human_feedback_instructgpt.pdf' },
  @{ Week='w13'; Id='2201.11903'; Name='chain_of_thought_prompting_elicits_reasoning_cot.pdf' },
  @{ Week='w14'; Id='2302.13971'; Name='llama_open_and_efficient_foundation_language_models.pdf' },
  @{ Week='w14'; Id='2402.14905'; Name='mobilellm_optimizing_sub_billion_parameter_language_models.pdf' },
  @{ Week='w15'; Id='2306.05685'; Name='judging_llm_as_a_judge_with_mt_bench_and_chatbot_arena.pdf' },
  @{ Week='w16'; Id='2305.18290'; Name='direct_preference_optimization_dpo.pdf' },
  @{ Week='w16'; Id='2304.03442'; Name='generative_agents_interactive_simulacra_of_human_behavior.pdf' },
  @{ Week='w17'; Id='2210.03629'; Name='react_synergizing_reasoning_and_acting_in_language_models.pdf' },
  @{ Week='w18'; Id='2302.04761'; Name='toolformer_language_models_can_teach_themselves_to_use_tools.pdf' },
  @{ Week='w19'; Id='2310.11511'; Name='self_rag_learning_to_retrieve_generate_and_critique.pdf' },
  @{ Week='w20'; Id='2308.08155'; Name='autogen_enabling_next_gen_llm_applications_via_multi_agent.pdf' },
  @{ Week='w21'; Id='2504.19874'; Name='turboquant_online_vector_quantization.pdf' },
  @{ Week='w22'; Id='2503.17407'; Name='a_comprehensive_survey_on_long_context_language_modeling.pdf' }
)

foreach ($p in $papers) {
  $dir = Join-Path $base $p.Week
  if (-not (Test-Path $dir)) {
    New-Item -ItemType Directory -Path $dir -Force | Out-Null
    Write-Host "[MKDIR] $($p.Week)"
  }
  $dst = Join-Path $dir $p.Name
  if (Test-Path $dst) {
    Write-Host "[SKIP ] $($p.Week)/$($p.Name)"
    continue
  }
  $url = "https://arxiv.org/pdf/$($p.Id)"
  try {
    Invoke-WebRequest -Uri $url -OutFile $dst -UseBasicParsing -TimeoutSec 60
    $size = (Get-Item $dst).Length
    Write-Host "[OK   ] $($p.Week)/$($p.Name) ($([math]::Round($size/1KB)) KB)"
  } catch {
    Write-Host "[FAIL ] $($p.Week)/$($p.Name) : $_"
  }
}

# Berkeley blog (w20 두번째) - HTML로 저장
$bairDir = Join-Path $base 'w20'
$bairFile = Join-Path $bairDir 'shift_from_models_to_compound_ai_systems_berkeley_blog.html'
if (-not (Test-Path $bairFile)) {
  try {
    Invoke-WebRequest -Uri 'https://bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/' -OutFile $bairFile -UseBasicParsing -TimeoutSec 60
    Write-Host "[OK   ] w20/berkeley_blog.html"
  } catch {
    Write-Host "[FAIL ] w20/berkeley_blog.html : $_"
  }
}

Write-Host "`n=== 다운로드 완료 ==="
