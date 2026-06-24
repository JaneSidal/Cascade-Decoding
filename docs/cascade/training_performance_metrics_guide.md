# Training and Performance Metrics Guide for Cascade-Decoding

## Scope and claim boundary

이 문서는 Cascade-Decoding 저장소 내부용 가이드이다.

이 문서는 descriptive-only/no-claim 문서이다. 목적은 학습 상태와 decoder 성능을 어떻게 진단해야 하는지 설명하는 것이다.

이 문서는 다음을 확정하지 않는다.

| 닫힌 항목 | 상태 |
| --- | --- |
| repository performance | closed |
| model-vs-baseline better/worse conclusion | closed |
| paper reproduction | closed |
| paper comparison | closed |
| lower/higher LER claim | closed |
| threshold optimization success | closed |
| production threshold selection | closed |
| production readiness | closed |

따라서 이 문서의 모든 내용은 진단 절차와 해석 경계에 관한 설명이며, 성능 우열이나 논문 재현 결과가 아니다.

## Current audited project state

현재 문서 작성 기준 상태는 다음과 같다.

| 항목 | 값 |
| --- | --- |
| Current HEAD | `abce2f03358ebe82d638d792a97101d21d11f206` |
| Current HEAD subject | `chore: add controlled per-sample score target export` |
| Artifact inventory | `65` |
| 직전 완료 batch | B103PSI controlled per-sample score/target export execution completed |
| B103PSI audit status | Audit-081PSI pending |
| 이전 감사 완료 지점 | B102PSD PASS, Audit-080PSD PASS |
| 정상 untracked 상태 | `CASCADE_DECODING_MD_SOURCE.zip`, `artifacts/` |

중요한 경계:

```text
B103PSI는 실행 완료 상태이지만,
Audit-081PSI가 아직 통과되지 않았으므로 audited complete로 쓰지 않는다.
```

B101TSI threshold diagnostic에서 기록된 availability 상태는 다음과 같다.

| 항목 | 상태 |
| --- | --- |
| score/probability extraction | unavailable |
| target availability | unavailable |
| threshold failure records | 0 |
| confusion metric records | 0 |
| paired baseline context records | 0 |

이는 diagnostic availability 결과이며, decoder 성능 결론이 아니다.

B103PSI per-sample export summary 상태는 다음과 같다.

| 항목 | 상태 |
| --- | --- |
| export_record_mode | `per_case_unavailable_records` |
| JSONL record count | `8` |
| score availability | unavailable |
| target availability | unavailable |
| prediction availability | unavailable |
| same-sample baseline availability | unavailable |
| threshold sweep readiness | unavailable |
| confusion metric readiness | unavailable |
| paired outcome readiness | unavailable |

Unavailable field는 값을 발명하지 않고 unavailable 상태로 기록되었다. 이 문서는 raw record, score, logit, probability, target 값, raw tensor를 포함하지 않는다.

## Why training metrics and decoder metrics are different

Training metric이 답하는 질문은 다음이다.

```text
신경망 모델이 supervised objective를 학습하고 있는가?
```

Decoder metric이 답하는 질문은 다르다.

```text
decoder가 같은 QEC sample에서 logical observable을 올바르게 예측하는가?
```

일반 ML accuracy만으로는 부족하다. Logical failure label은 심하게 불균형할 수 있기 때문이다.

예를 들어 `gt_obs = 0`이 대부분이면, 모델이 항상 0만 예측해도 accuracy가 높게 보일 수 있다. 따라서 decoder 진단에서는 majority baseline, no-decoder context, same-sample PyMatching context, logical failure fraction을 함께 봐야 한다.

## Core training diagnostics

학습이 정상인지 보려면 최소한 다음 항목을 확인해야 한다.

| 진단 항목 | 의미 |
| --- | --- |
| train loss | 학습 데이터에서 supervised objective가 줄어드는지 |
| validation loss | held-out 또는 검증 데이터에서 objective가 유지되는지 |
| train/validation loss gap | overfit 여부 |
| train accuracy | 학습 샘플에서 label을 맞추는 비율 |
| validation accuracy | 검증 샘플에서 label을 맞추는 비율 |
| positive recall | 실제 positive logical label을 놓치지 않는지 |
| positive precision | positive 예측이 의미 있는지 |
| F1 | precision/recall 균형 |
| balanced accuracy | class imbalance를 완화한 accuracy |
| best validation epoch | 가장 좋은 검증 지점 |
| final epoch vs best epoch | 마지막 checkpoint가 best와 얼마나 다른지 |
| positive label rate | class imbalance 정도 |

좋은 패턴은 다음과 같다.

```text
train loss decreases
validation loss decreases or plateaus
train/validation gap remains controlled
positive metrics are non-trivial
```

나쁜 패턴은 다음과 같다.

```text
train loss decreases while validation loss rises
train loss does not move
validation metrics collapse
accuracy is high but positive recall is zero
loss is NaN or unstable
```

B97TRI에서 기록된 학습 곡선 진단 상태는 다음과 같다.

| 항목 | 상태 |
| --- | --- |
| epoch_record_count | 10 |
| loss curve | available |
| accuracy curve | available |
| positive metrics | partial |
| optional debug checkpoint | absent |

이 항목들은 학습 진단 상태를 설명한다. 이 자체가 decoder 성능 claim은 아니다.

## Score, probability, prediction, and target

Decoder 평가에서 자주 쓰는 용어는 다음과 같다.

| 이름 | 의미 |
| --- | --- |
| target | ground-truth label. 보통 `gt_obs` 또는 logical observable target |
| score/logit | thresholding 전 raw model output |
| probability | sigmoid 또는 normalized score. `[0, 1]` 범위의 confidence-like output |
| prediction | threshold 적용 후 최종 0/1 output. 보통 threshold는 `0.5` |

예시 1:

```text
target = 1
score = 2.0
probability = 0.88
threshold = 0.5
prediction = 1

prediction == target 이므로 correct
```

예시 2:

```text
target = 1
score = -1.5
probability = 0.18
threshold = 0.5
prediction = 0

prediction != target 이므로 logical prediction failure
```

주의할 점:

```text
probability는 calibration diagnostics가 뒷받침되기 전까지
calibrated probability라고 해석하면 안 된다.
```

## Per-sample records needed for decoder evaluation

유용한 decoder 평가는 sample 단위 record가 필요하다.

필요한 record 예시는 다음과 같다.

| 필드 | 의미 |
| --- | --- |
| `case_id` | 어떤 d, p, seed, shot 조건인지 |
| `sample_index` | case 내부 sample index |
| `model score/logit` | threshold 전 모델 출력 |
| `model probability` | sigmoid 또는 normalized score |
| `model prediction` | threshold 후 `pred_obs` |
| `target / gt_obs` | 정답 logical observable |
| `PyMatching prediction if available` | same-sample baseline prediction |
| `model_correct` | 모델 예측이 target과 일치하는지 |
| `baseline_correct` | baseline 예측이 target과 일치하는지 |
| `model_baseline_agree/disagree` | 모델과 baseline 예측이 같은지 |

Per-sample score/target이 없으면 다음 진단은 완전히 계산할 수 없다.

```text
threshold sweep
confusion matrix
calibration
paired outcome diagnostics
```

이 가이드에서는 raw input tensor export와 full raw syndrome tensor export가 필요하지 않다. 해당 export는 별도 승인 전까지 closed 상태로 둔다.

## Threshold sweep diagnostics

Threshold sweep은 고정된 threshold grid를 바꾸며 metric 변화를 보는 진단이다.

예:

```text
threshold = 0.05, 0.10, ..., 0.95
```

목적은 모델 score가 target 0/1을 구분하는 ordering 정보를 담고 있는지 보는 것이다.

B101TSI 상태:

```text
threshold sweep framework exists
score/probability extraction unavailable
target availability unavailable
threshold failure records = 0
confusion records = 0
paired baseline context records = 0
```

이는 threshold framework availability 진단이며, 성능 결론이 아니다.

## Confusion, calibration, and paired-outcome metrics

Confusion metric은 0/1 logical observable 예측을 다음처럼 나눈다.

| 항목 | 의미 |
| --- | --- |
| TP | target 1, prediction 1 |
| TN | target 0, prediction 0 |
| FP | target 0, prediction 1 |
| FN | target 1, prediction 0 |
| precision | positive 예측의 정확성 |
| recall | positive target을 잡는 비율 |
| specificity | negative target을 맞추는 비율 |
| balanced accuracy | imbalance를 완화한 accuracy |
| F1 | precision/recall 균형 |

Calibration metric은 score/probability가 실제 target 빈도와 맞는지 본다.

| 항목 | 의미 |
| --- | --- |
| reliability curve | 예측 확률 bin과 실제 빈도 비교 |
| ECE | expected calibration error |
| MCE | maximum calibration error |
| Brier score | probability 예측의 제곱 오차 |
| NLL | negative log likelihood |

Paired outcome metric은 같은 sample에서 model과 baseline을 나란히 비교해야 한다.

| 항목 | 의미 |
| --- | --- |
| both_correct | 둘 다 target을 맞춤 |
| both_wrong | 둘 다 target을 틀림 |
| model_only_wrong | model만 틀림 |
| baseline_only_wrong | baseline만 틀림 |
| model_baseline_agree | 예측 bit가 같음 |
| model_baseline_disagree | 예측 bit가 다름 |

Paired model/PyMatching 분석은 반드시 same-sample이어야 한다. 서로 다른 sample set을 비교하면 failure mode 해석이 흔들린다.

## QEC logical-performance metrics

QEC decoder 성능은 일반 ML accuracy만으로 결정되지 않는다. 최종적으로는 logical observable correctness가 중요하다.

주요 QEC logical-performance metric 후보는 다음과 같다.

| Metric | 의미 |
| --- | --- |
| logical failure count | `pred_obs != gt_obs`인 sample 수 |
| logical failure fraction | logical failure count / shots |
| block logical error rate candidate | block 단위 failure fraction |
| per-round/per-cycle normalized logical error rate candidate | rounds 또는 cycle 기준 normalize한 후보 metric |
| Wilson or credible interval | finite shots에서의 불확실성 |
| distance scaling | d가 커질 때 failure가 어떻게 변하는지 |
| p-scaling | physical error rate p 변화에 대한 반응 |
| error suppression factor candidate | distance scaling을 요약하는 후보 값 |

이 항목들은 metric 정의와 confidence interval이 안정된 뒤에 사용해야 한다.

## Shot count and statistical confidence

`shots`는 Stim에서 sample한 QEC instance 수이다.

Zero failure가 관측되었을 때 거칠게 쓰는 95% one-sided upper bound는 다음과 같다.

```text
p_fail <= approximately 3 / N
```

| shots N | zero-failure upper bound |
| ---: | ---: |
| `10^3` | around `3e-3` |
| `10^5` | around `3e-5` |
| `10^7` | around `3e-7` |
| `10^9` | around `3e-9` |
| `10^12` | around `3e-12` |

따라서 1000 shots에서 failure가 0개라고 해도 `1e-5` decoder와 `1e-10` decoder를 구분할 수 없다.

Shot regime은 대략 다음처럼 나눌 수 있다.

| shots | 용도 |
| ---: | --- |
| 16~128 | smoke, shape, debug |
| 1k~10k | initial diagnostics |
| 100k | LER trend stabilization begins |
| 1M+ | rare logical failure analysis becomes more meaningful |
| 10M+ | target LER에 따라 paper-scale low-LER study에 가까워짐 |

작은 shot 결과는 파이프라인 진단에는 유용하지만, 성능 claim의 근거로 쓰면 안 된다.

## Distance and physical-error-rate generalization

Physical error rate `p`에 대한 일반화는 distance `d` 일반화보다 쉬울 수 있다.

높은 p에서 학습하고 낮은 p에서 평가하는 전략은 경우에 따라 가능하지만, noise model이 달라지면 retraining 또는 fine-tuning이 필요할 수 있다.

Distance generalization은 decoder architecture에 더 강하게 의존한다.

| 구조 | d-generalization 관점 |
| --- | --- |
| local fully-convolutional pre-decoder | local correction을 학습하므로 distance across behavior가 더 자연스러울 수 있음 |
| full logical neural decoder/classifier | logical ambiguity가 global/topological이므로 d-specific depth, capacity, fine-tuning이 필요할 수 있음 |

논문 배경은 다음처럼만 안전하게 언급한다.

```text
Chamberland-style AI pre-decoder는 fully convolutional/local 구조와 downstream decoding 조합 맥락을 가진다.

Gu-style Cascade neural decoder는 scalable convolutional structure와 distance-dependent receptive field/depth 고려를 강조한다.
```

이 저장소가 해당 논문들을 재현했다는 뜻은 아니다.

## Completed roadmap so far

현재까지 완료된 주요 diagnostic/provenance milestone은 다음과 같다.

| 항목 | 상태 |
| --- | --- |
| bounded pipeline and artifact discipline | established |
| bounded checkpoint/evaluation pipeline | established |
| same-sample baseline descriptive pipeline | established |
| repository-internal larger-scale d=3,d=5 benchmark artifacts | created |
| B97TRI training curve diagnostics | created |
| B98TRR training curve interpretation report | created |
| B99TRD docs refresh | completed |
| B100TS threshold sweep diagnostic approval | completed |
| B101TSI threshold sweep diagnostic framework | completed |
| B102PSD per-sample score/target export approval | completed |
| Audit-080PSD | completed |
| B103PSI controlled per-sample score/target export execution | completed, audit pending |

이 항목들은 진단과 provenance milestone이다. repository performance claim이 아니다.

## Current bottleneck

B103PSI summary 기준 현재 export mode는 다음이다.

```text
export_record_mode = per_case_unavailable_records
```

따라서 현재 병목은 data-interface availability에 남아 있다.

```text
score/probability unavailable
target unavailable
prediction unavailable
same-sample baseline context unavailable
threshold/confusion/paired-outcome readiness unavailable
```

즉 threshold sweep, confusion metric, calibration, paired outcome diagnostic은 아직 decoder behavior를 완전히 평가할 수 없다.

다음 필수 단계는 Audit-081PSI이다. B103PSI 결과는 Audit-081PSI 통과 전까지 audited evidence로 사용하면 안 된다.

## Future roadmap

B103PSI가 audit 후 실제 per-sample records available 상태로 확장되는 경우:

1. Audit-081PSI를 통과한다.
2. actual scores/targets로 threshold sweep을 다시 실행한다.
3. confusion metrics를 계산한다.
4. calibration diagnostics를 실행한다.
5. paired model/PyMatching outcome breakdown을 계산한다.
6. shots를 `10k -> 100k -> 1M` 순서로 늘린다.
7. d=7 targeted benchmark gate를 연다.
8. metric definition과 statistical confidence가 안정된 뒤에만 paper-aligned comparison을 검토한다.

B103PSI가 unavailable records만 생성한 상태가 유지되는 경우:

1. Audit-081PSI를 통과한다.
2. model inference output path를 점검한다.
3. checkpoint output interface를 점검한다.
4. logits/probabilities가 어디에서 버려지는지 점검한다.
5. Stim `dets_and_obs`와 `gt_obs` extraction 경로를 점검한다.
6. approved data-interface recovery gate를 추가한다.
7. 그 뒤 per-sample export를 다시 시도한다.

## Practical decision checklist

Training이 건강해 보이려면:

- train/validation loss가 안정적으로 움직여야 한다.
- validation gap이 controlled 상태여야 한다.
- positive metrics가 non-trivial이어야 한다.

Classifier가 유용해 보이려면:

- score가 target 0/1을 분리해야 한다.
- threshold sweep에서 metric이 의미 있게 변해야 한다.
- confusion metrics가 계산 가능해야 한다.

Decoder가 의미 있어 보이려면:

- `gt_obs` target이 available이어야 한다.
- `pred_obs`가 available이어야 한다.
- logical failure fraction이 computable이어야 한다.
- same-sample baseline paired context가 available이어야 한다.

Paper comparison이 의미 있으려면:

- d, p, noise, rounds, shots, metric definitions가 align되어야 한다.
- confidence interval이 보고되어야 한다.
- small-shot smoke data에서 claim을 만들면 안 된다.

## Closed claims

다음 claim은 closed 상태로 유지한다.

```text
no_repository_performance_claim
no_model_vs_baseline_better_worse_claim
no_statistical_significance_claim
no_paper_comparison_claim
no_paper_reproduction_claim
no_generalization_claim
no_speedup_latency_throughput_claim
no_lower_higher_ler_claim
no_threshold_optimization_success_claim
no_production_threshold_selection_claim
no_production_ready_checkpoint_claim
no_raw_tensor_export_claim
```
