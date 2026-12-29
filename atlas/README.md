# ATLAS R10 — Mathematics, physics-informed machine learning and validation

**Veir Vigg · Independent chemical engineering research project**

**Research status:** Computational proof of concept · Synthetic holdout validation · Physical validation pending

ATLAS explores whether a weak, frequency-dependent hydraulic relaxation signature can be detected using fewer modeled observations. It combines an analytical transfer-function hypothesis, supervised learning and constrained measurement-design optimization. All reported performance below comes from synthetic experiments, not measurements of an industrial plant or membrane. The model is a normalized, dimensionless response hypothesis; it is not a mechanistic constitutive equation for a particular membrane.

**Key result:** 78 modeled observations, 99.47% nominal and 97.47% stress-condition signature detection, with a worst ordinary-control false-positive rate of 0.53%. An artifact that generates the same spectrum remains indistinguishable.

## 1. Mathematical derivation

Let $`f`$ be frequency in Hz, $`\omega=2\pi f`$, $`\tau_k>0`$ relaxation times in seconds and $`a_k`$ dimensionless response amplitudes. The model is

```math
H(f)=1+\frac{a_1}{1+i\omega\tau_1}+\frac{a_2}{1+i\omega\tau_2}.
```

For a compensated pair, let $`a_1=a`$, $`a_2=-a`$, and assume $`\tau_2>\tau_1`$ without loss of generality after relabeling the modes:

```math
H(f)-1=\frac{ia\omega(\tau_2-\tau_1)}{(1+i\omega\tau_1)(1+i\omega\tau_2)}.
```

The two modes cancel at DC: $`H(0)=1`$. At very high frequencies, $`H(f)\to 1`$. At intermediate frequencies they need not cancel.

```math
\mathrm{Re}(H-1)=a\left[\frac{1}{1+\omega^2\tau_1^2}-\frac{1}{1+\omega^2\tau_2^2}\right]
```

```math
\mathrm{Im}(H-1)=a\omega\left[\frac{\tau_2}{1+\omega^2\tau_2^2}-\frac{\tau_1}{1+\omega^2\tau_1^2}\right].
```

Taking the squared magnitude,

```math
|H-1|^2=\frac{a^2(\tau_2-\tau_1)^2\omega^2}{(1+\omega^2\tau_1^2)(1+\omega^2\tau_2^2)}.
```

With $`x=\omega^2`$ and $`C=a^2(\tau_2-\tau_1)^2`$,

```math
\frac{d|H-1|^2}{dx}=\frac{C(1-\tau_1^2\tau_2^2 x^2)}{[(1+\tau_1^2 x)(1+\tau_2^2 x)]^2}.
```

For nonzero amplitude and distinct time constants, the derivative changes from positive to negative at $`x=1/(\tau_1\tau_2)`$. The response peaks at

```math
f_{\ast}=\frac{1}{2\pi\sqrt{\tau_1\tau_2}},\qquad \left|H-1\right|_{\max}=|a|\frac{\tau_2-\tau_1}{\tau_2+\tau_1}.
```

The imaginary component changes sign at this positive frequency. At the crossover, the excess response is entirely real. Its signed real value is $`a(\tau_2-\tau_1)/(\tau_2+\tau_1)`$; its magnitude is the absolute value of that expression. Thus a frequency sweep can expose a modeled response hidden at steady state.

For the standard experiment, $`a=0.01`$, $`\tau_1=3.16227766`$ s and $`\tau_2=100`$ s. The predicted maximum magnitude of the deviation from unity, expressed as a percentage, is **0.93869% at 0.00894994 Hz** (approximately one cycle every 111.73 seconds). This is not an increase in measured permeability or production. These are deductions from the assumed model, not a newly established physical law.

## 2. Statistical measurement model

R10 models corrected complex spectra at each frequency $`f_j`$:

```math
Y_j=H_jD_j+s\max(|H_jD_j|,0.1)(\epsilon_{rj}+i\epsilon_{ij}),\quad s=\sigma\sqrt{\frac{2}{r}}.
```

Here $`r`$ is repeat count, $`\sigma`$ is the per-quadrature fractional noise of an individual modeled channel before averaging, and the two errors are independent standard normal variates. The square root applies to the entire fraction 2/r, so the modeled per-quadrature variance factor is 2σ²/r. The factor of two approximates independent primary and reference noise. R10 uses this additive corrected-spectrum approximation, not R9's exact noisy complex ratio. A residual timing offset $`\delta`$ produces $`D_j=e^{-i\omega_j\delta}`$; a lag mismatch also contributes $`(1+i\omega_j t)/(1+i\omega_j 1.2t)`$. The timing error is shared across the frequencies of an episode, not independent per point. In the standard benchmark, the offset is drawn uniformly over ±0.001 s; the clock-drift control adds an independent offset drawn over the same range. In the lag-mismatch control, the lag is 0.01 s multiplied by exp(U), where U is uniform on [−1.1, 1.1].

Nominal fractional noise is 0.005; stress noise is 0.00625. Synthetic target amplitudes share a common uniform scale factor between 0.75 and 1.25; time constants independently receive multiplicative factors exp(U), where U is uniform on [−0.25, 0.25]. Same-sign alternative-response controls use three amplitudes of common sign, each with magnitude uniformly drawn from 0.005 to 0.15, and independent log-uniform time constants from min(τ₁, τ₂)/30 to 30 max(τ₁, τ₂), fixed across candidate windows. This tests robustness to a stipulated population rather than proving accuracy in a plant.

For a conservative timing guard, the implementation subtracts the allowance

```math
B_j=(|Y_j|+4s\max(|Y_j|,0.1))\min(2,\omega_j\delta_{\mathrm{bound}}).
```

The sign guard requires both a positive and a negative lobe, each supported by at least two neighboring frequency samples. With frequency indices from 0 to N−1, define $`z_{qj}=(q\mathrm{Im}Y_j-B_j)/m_j`$, where $`q=\pm1`$ and $`m_j=s\max(|Y_j|,0.1)`$. Its exact score is

```math
P_q=\max_{j=0,\ldots,N-2}\min(z_{qj},z_{q,j+1})
```

```math
S_{\mathrm{sign}}=\min(P_{+1},P_{-1}).
```

The coherent guard instead pools weighted evidence separately in the two predicted lobes. With $`h_j=\mathrm{Im}H(f_j)`$ and $`m_j=s\max(|Y_j|,0.1)`$, let the sign q take the values +1 and −1, and define

```math
w_{qj}=\max(qh_j,0),\quad L_q=\frac{\sum_j w_{qj}(q\mathrm{Im}Y_j-B_j)/m_j}{\sqrt{\sum_j w_{qj}^2}}.
```

The coherent score is $`\min(L_+,L_-)`$ when both template lobes exist (the implementation assigns a large negative sentinel when a lobe has effectively zero template norm). These fixed mathematical guards are comparison baselines, not learned models.

## 3. Physics-informed supervised learning

ATLAS trains a regularized linear classifier on nonlinear, physics-derived features rather than raw measurements alone. For $`N`$ sampled frequencies, stack the real and imaginary parts of $`Y-1`$ into $`v\in\mathbb{R}^{2N}`$. Normalize analytical template vectors to unit Euclidean norm and collect them in columns of $`M`$. The template bank contains five two-mode responses (nominal, plus independent combinations of 0.6 and 1.6 times the nominal time constants), three single-relaxation nuisance modes, a real constant and an imaginary linear-frequency mode. Features include $`M^Tv`$, the two signed lobe scores, the sign-guard score, the centered real-response projection and the complex RMS. The implementation rescales these features, uses clipped inverse hyperbolic sine, absolute values and the smaller coherent lobe, then standardizes each resulting feature column.

With standardized training feature matrix $`Z`$, binary labels $`y`$, $`n`$ training episodes and label mean $`\bar y`$, the model minimizes

```math
J(w,b)=\frac{1}{n}\|Zw+b\mathbf{1}-y\|_2^2+0.15\|w\|_2^2.
```

Because the training features are centered, $`b=\bar y`$, and the closed-form optimum is

```math
w=\left(\frac{Z^TZ}{n}+0.15I\right)^{-1}\frac{Z^T(y-\bar y\mathbf{1})}{n}.
```

For a new standardized feature vector $`u`$, the resulting score is $`\hat s=u^Tw+b`$. It is **not** a probability. Training labels are balanced between simulated target and pooled ordinary controls.

The detection threshold is calibrated on a separate null ensemble:

```math
T=\max_{c\in\mathcal{C}}Q_{1-\alpha/2}(s_c),\qquad \alpha=0.01.
```

Here the empirical quantile uses the higher order statistic (99.5th percentile when the ordinary-control target is 1%). The detector flags a signature when its score strictly exceeds the calibrated threshold. The ordinary controls comprise clean, same-sign positive, same-sign negative, clock drift and lag mismatch. Exact fixture mimics are evaluated separately, because they are intentionally indistinguishable in the primary observation model.

## 4. Constrained measurement optimization

A measurement design consists of minimum and maximum frequencies, point count $`N`$, and repeat count $`r`$. Frequencies are geometrically spaced:

```math
f_j=f_{\min}\left(\frac{f_{\max}}{f_{\min}}\right)^{j/(N-1)},\quad j=0,\ldots,N-1.
```

The modeled observation burden is $`C=Nr`$, doubled for a second witness channel. An observation means one repeat at one frequency of a corrected-spectrum channel, not one raw sensor read or ADC sample. A one-period time proxy is $`r\sum_j 1/f_j`$ (doubled if the witness acquisition is sequential). This omits settling, multiple cycles, scheduling and acquisition overhead; it is not measured test duration.

The search ranks analytical predictions of guarded lobe strength and complex template energy, then evaluates shortlisted designs and detector choices in Monte Carlo simulations. The desired operating constraints are worst-condition target detection ≥95%, worst ordinary-control false-positive rate ≤1%, and at most 1,620 modeled observations. Among feasible candidates, the optimizer minimizes observation burden and then the duration proxy. For an infeasible design, let $`D`$ be the minimum target detection rate across nominal and stress conditions, $`F`$ the maximum ordinary-control false-positive rate across both conditions, and $`C`$ the observation count. The search minimizes the following penalty before sample count and time tie-breakers:

```math
J_{\mathrm{design}}=\max(0,0.95-D)+4\max(0,F-0.01)+\frac{\max(0,C-1620)}{1620}.
```

This is a finite, heuristic search; it does not establish a globally optimal experimental design.

The benchmark screened 1,200 analytical candidates, simulated 34 initial designs (32 shortlisted plus two baselines) and 16 locally refined designs, and confirmed eight shortlisted design/detector pairs before freezing the selected configuration. Search-stage simulation used 240 episodes per case per condition and the independent confirmation used 600. The final validation used 1,000 episodes per case per condition in each of three batches. Search seed: 170231. Independent validation seed: 927111. Training, calibration and evaluation use separate random streams; each validation batch re-fits and calibrates the learning pipeline separately under nominal and stress conditions. The experiment estimates the pipeline under these assumptions, not the robustness of one fixed trained model under changing noise.

## 5. Holdout results and uncertainty

The selected design uses 13 frequencies from 0.001378605827 to 0.4640150835 Hz, with six repeats per frequency: **78 modeled observations**. Baseline: 41 points × 12 repeats over 0.001–0.1 Hz. Wide reference: 81 points × 20 repeats over 0.0005–5 Hz. The following complete ablation table compares detector methods at the three fixed designs on held-out synthetic evaluations.

| Measurement design / detector | Observations | Nominal detection | Stress detection | Worst ordinary FP |
| --- | ---: | ---: | ---: | ---: |
| Selected / sign guard | 78 | 13.87% | 7.70% | 0.43% |
| Selected / coherent guard | 78 | 47.37% | 28.13% | 0.60% |
| **Selected / physics ridge** | **78** | **99.47%** | **97.47%** | **0.53%** |
| Baseline / sign guard | 492 | 90.70% | 73.67% | 0.27% |
| Baseline / coherent guard | 492 | 100% | 99.70% | 0.50% |
| Baseline / physics ridge | 492 | 100% | 100% | 0.57% |
| Wide / sign guard | 1,620 | 0.00% | 0.00% | 0.57% |
| Wide / coherent guard | 1,620 | 94.53% | 91.53% | 0.63% |
| Wide / physics ridge | 1,620 | 98.60% | 97.90% | 0.47% |

The selected design uses **84.15% fewer modeled observations** than the baseline and **95.19% fewer** than the wide design. The percentage reduction is calculated as 100 times the fractional reduction:

```math
R=100\left(1-\frac{C_{\mathrm{selected}}}{C_{\mathrm{reference}}}\right)
```

Here R is expressed in percent. These are observation-count reductions, not measured energy or time savings.

For an observed success proportion $`\hat p=k/n`$, the individual two-sided Wilson 95% interval is

```math
\frac{\hat p+z^2/(2n)\pm z\sqrt{\hat p(1-\hat p)/n+z^2/(4n^2)}}{1+z^2/n},\quad z=1.96.
```

Three validation batches of 1,000 episodes per case per condition yielded 2,984/3,000 nominal detections, 2,924/3,000 stress detections and at most 16/3,000 false detections among ordinary controls. The individual lower detection bounds are 99.14% and 96.84%; the worst individual upper false-positive bound is 0.865%. The maximum ordinary false-positive count occurs in the stressed clean control. Wilson intervals are descriptive pooled binomial intervals; episodes within a batch share a fitted model and threshold, so these do not account for between-fit variability. They are not simultaneous guarantees, nor proof of generalization to physical experiments.

The 492-observation ridge baseline has higher detection but requires more modeled observations. At 78 observations the learned detector substantially outperforms both mathematical guards, isolating the value of the supervised scoring approach under the assumed synthetic distributions.

## 6. Identifiability: what ATLAS cannot prove

The unshared simulated exact fixture mimic was flagged at 99.50% nominal and 97.27% under stress. The shared mimic, without a reference witness, was flagged at 99.33% and 96.60%. Both are deliberately generated with the target primary-spectrum distribution. If the material and artifact cases generate identical observation distributions, any deterministic or randomized classifier operating on those observations alone has equal flagging probabilities for the two cases (in expectation; finite-sample rates may differ). With equal class priors, the best possible classification accuracy between them is 50%. No increase in training data or model complexity can remove that ambiguity.

An optional independently noisy witness channel can help if it shares the fixture artifact but not the material response. The paired detector uses the primary corrected spectrum divided by the witness (a small-value safeguard prevents division by near-zero magnitudes) and an approximate additional noise factor of √2. In a separate quick synthetic benchmark (600 episodes per case per condition), paired-witness detection was 92.00% nominal and 72.83% under stress, while shared mimic flagging was 0.50% and 0.17%. Unshared mimic flagging was 93.33% nominal and 74.50% under stress, consistent with the identical joint observation distributions. In this optional experiment the selected primary design used 81 modeled observations, or 162 with the witness. This is a conditional simulation result, not a validated physical correction.

**Next scientific step:** independently characterize instrument timing and fixtures, collect calibrated complex pressure/flow spectra across multiple real specimens and controls, blind the material identities, and evaluate pre-specified thresholds on new experiments. Real noise, transport assumptions, repeatability and the physical origin of the signature must be independently tested.

---

**Status:** Mathematical derivation and synthetic algorithm validation only. No novel scientific law, experimental confirmation, verified degradation diagnostic or industrial performance is claimed. This page documents the R10 computational methodology and benchmark; it is not a peer-reviewed publication or a complete reproducible source-code release.
