# ATLAS R10 — Mathematics, physics-informed machine learning and validation

**Veir Vigg | Independent chemical engineering research project**

ATLAS explores whether a weak, frequency-dependent hydraulic relaxation signature can be detected using fewer modeled observations. It combines an analytical transfer-function hypothesis, supervised learning and constrained measurement-design optimization. All reported performance below comes from synthetic experiments, not measurements of an industrial plant or membrane.

## 1. Mathematical derivation

Let $f$ be frequency in Hz, $\omega=2\pi f$, $\tau_k>0$ relaxation times in seconds and $a_k$ dimensionless response amplitudes. The model is

$$H(f)=1+\frac{a_1}{1+i\omega\tau_1}+\frac{a_2}{1+i\omega\tau_2}.$$

For a compensated pair, $a_1=a$, $a_2=-a$, and $\tau_2>\tau_1$:

$$H(f)-1=\frac{ia\omega(\tau_2-\tau_1)}{(1+i\omega\tau_1)(1+i\omega\tau_2)}.$$

The two modes cancel at DC: $H(0)=1$. At very high frequencies, $H(f)\to 1$. At intermediate frequencies they need not cancel.

$$\operatorname{Re}(H-1)=a\left[\frac{1}{1+\omega^2\tau_1^2}-\frac{1}{1+\omega^2\tau_2^2}\right]$$

$$\operatorname{Im}(H-1)=a\omega\left[\frac{\tau_2}{1+\omega^2\tau_2^2}-\frac{\tau_1}{1+\omega^2\tau_1^2}\right].$$

Taking the squared magnitude,

$$|H-1|^2=\frac{a^2(\tau_2-\tau_1)^2\omega^2}{(1+\omega^2\tau_1^2)(1+\omega^2\tau_2^2)}.$$

With $x=\omega^2$ and $C=a^2(\tau_2-\tau_1)^2$,

$$\frac{d|H-1|^2}{dx}=\frac{C(1-\tau_1^2\tau_2^2 x^2)}{[(1+\tau_1^2 x)(1+\tau_2^2 x)]^2}.$$

For nonzero amplitude and distinct time constants, the derivative changes from positive to negative at $x=1/(\tau_1\tau_2)$. The response peaks at

$$f_*=\frac{1}{2\pi\sqrt{\tau_1\tau_2}},\qquad |H-1|_{\max}=|a|\frac{\tau_2-\tau_1}{\tau_2+\tau_1}.$$

The imaginary component also crosses zero at this frequency. Thus a frequency sweep can expose a modeled response hidden at steady state.

For the standard experiment, $a=0.01$, $\tau_1=3.16227766$ s and $\tau_2=100$ s. The predicted maximum excess gain is approximately **0.939% at 0.00895 Hz**. These are deductions from the assumed model, not a newly established physical law.

## 2. Statistical measurement model

R10 models corrected complex spectra at each frequency $f_j$:

$$Y_j=H_jD_j+s\max(|H_jD_j|,0.1)(\epsilon_{rj}+i\epsilon_{ij}),\quad s=\sqrt{\frac{2}{r}}\sigma.$$

Here $r$ is repeat count, $\sigma$ fractional noise before averaging, and the two errors are independent standard normal variates. A residual timing offset $\delta$ produces $D_j=e^{-i\omega_j\delta}$; a lag mismatch also contributes $(1+i\omega_j t)/(1+i\omega_j 1.2t)$. The timing error is shared across the frequencies of an episode, not independent per point.

Nominal fractional noise is 0.005; stress noise is 0.00625. Synthetic target amplitudes jointly vary by ±25% and individual log time constants vary by ±0.25. This tests robustness to a stipulated population rather than proving accuracy in a plant.

For a conservative timing guard, the implementation subtracts the allowance

$$B_j=(|Y_j|+4s\max(|Y_j|,0.1))\min(2,\omega_j\delta_{\mathrm{bound}}).$$

The sign guard looks for adjacent opposite-sign quadrature lobes. The coherent guard instead pools weighted evidence separately in the two predicted lobes. With $h_j=\operatorname{Im}H(f_j)$ and $m_j=s\max(|Y_j|,0.1)$, define for each sign $q\in\{-1,+1\}$

$$w_{qj}=\max(qh_j,0),\quad L_q=\frac{\sum_j w_{qj}(q\operatorname{Im}Y_j-B_j)/m_j}{\sqrt{\sum_j w_{qj}^2}}.$$

The coherent score is $\min(L_+,L_-)$ when both template lobes exist. These fixed mathematical guards are comparison baselines, not learned models.

## 3. Physics-informed supervised learning

ATLAS trains a regularized linear classifier on nonlinear, physics-derived features rather than raw measurements alone. For $N$ sampled frequencies, stack the real and imaginary parts of $Y-1$ into $v\in\mathbb{R}^{2N}$. Normalize analytical template vectors to unit Euclidean norm and collect them in columns of $M$. Features include $M^Tv$, the two signed lobe scores, the sign-guard score, the centered real-response projection and the complex RMS. The implementation rescales these features, uses clipped inverse hyperbolic sine, absolute values and the smaller coherent lobe, then standardizes each resulting feature column.

With standardized training feature matrix $Z$, binary labels $y$, $n$ training episodes and label mean $\bar y$, the model minimizes

$$J(w,b)=\frac{1}{n}\|Zw+b\mathbf{1}-y\|_2^2+0.15\|w\|_2^2.$$

Because the training features are centered, $b=\bar y$, and the closed-form optimum is

$$w=\left(\frac{Z^TZ}{n}+0.15I\right)^{-1}\frac{Z^T(y-\bar y\mathbf{1})}{n}.$$

The resulting score is $\hat s=z^Tw+b$. It is **not** a probability. Training labels are balanced between simulated target and pooled ordinary controls.

The detection threshold is calibrated on a separate null ensemble:

$$T=\max_{c\in\mathcal C}Q_{1-\alpha/2}(s_c),\qquad \alpha=0.01.$$

The detector flags a signature when its score exceeds the calibrated threshold. The ordinary controls comprise clean, same-sign positive, same-sign negative, clock drift and lag mismatch. Exact fixture mimics are evaluated separately, because they are intentionally indistinguishable in the primary observation model.

## 4. Constrained measurement optimization

A measurement design consists of minimum and maximum frequencies, point count $N$, and repeat count $r$. Frequencies are geometrically spaced:

$$f_j=f_{\min}\left(\frac{f_{\max}}{f_{\min}}\right)^{j/(N-1)},\quad j=0,\ldots,N-1.$$

The modeled observation burden is $C=Nr$, doubled for a second witness channel. A one-period time proxy is $r\sum_j 1/f_j$ (not measured test duration).

The search ranks analytical predictions of guarded lobe strength and complex template energy, then evaluates shortlisted designs and detector choices in Monte Carlo simulations. The desired operating constraints are worst-condition target detection ≥95%, worst ordinary-control false-positive rate ≤1%, and at most 1,620 modeled observations. Among feasible candidates, the optimizer minimizes observation burden and then the duration proxy. Infeasible designs are ranked by detection shortfall, ordinary false-positive excess (weighted fourfold) and budget penalty.

The benchmark screened 1,200 analytical candidates, evaluated 50 Monte Carlo designs and confirmed shortlisted design/detector pairs before freezing the selected configuration. Search seed: 170231. Independent validation seed: 927111. Training, calibration and evaluation use separate random streams; each validation batch re-fits and calibrates the learning pipeline.

## 5. Holdout results and uncertainty

The selected design uses 13 frequencies from 0.001378605827 to 0.4640150835 Hz, with six repeats per frequency: **78 modeled observations**. The following table compares fixed detectors and designs on held-out synthetic evaluations.

| Measurement design / detector | Observations | Nominal detection | Stress detection | Worst ordinary FP |
| --- | ---: | ---: | ---: | ---: |
| Selected / sign guard | 78 | 13.87% | 7.70% | 0.43% |
| Selected / coherent guard | 78 | 47.37% | 28.13% | 0.60% |
| **Selected / physics ridge** | **78** | **99.47%** | **97.47%** | **0.53%** |
| Baseline / sign guard | 492 | 90.70% | 73.67% | 0.27% |
| Baseline / physics ridge | 492 | 100% | 100% | 0.57% |
| Wide / physics ridge | 1,620 | 98.60% | 97.90% | 0.47% |

The selected design uses $100(1-78/492)=84.15\%$ fewer modeled observations than the baseline and $100(1-78/1620)=95.19\%$ fewer than the wide design. These are observation-count reductions, not measured energy or time savings.

For an observed success proportion $\hat p=k/n$, the individual two-sided Wilson 95% interval is

$$\frac{\hat p+z^2/(2n)\ \pm\ z\sqrt{\hat p(1-\hat p)/n+z^2/(4n^2)}}{1+z^2/n},\quad z=1.96.$$

Three validation batches of 1,000 episodes per case per condition yielded 2,984/3,000 nominal detections, 2,924/3,000 stress detections and at most 16/3,000 false detections among ordinary controls. The individual lower detection bounds are 99.14% and 96.84%; the worst individual upper false-positive bound is 0.865%. These are not simultaneous confidence guarantees.

The 492-observation ridge baseline has higher detection but requires more modeled observations. At 78 observations the learned detector substantially outperforms both mathematical guards, isolating the value of the supervised scoring approach under the assumed synthetic distributions.

## 6. Identifiability: what ATLAS cannot prove

A simulated exact fixture mimic was flagged at 99.50% nominal and 97.27% under stress. If the material and artifact cases generate identical distributions, $P(Y\mid\mathrm{material})=P(Y\mid\mathrm{artifact})$, any deterministic or randomized classifier operating on those observations alone has identical flagging probabilities for them. No increase in training data or model complexity can remove that ambiguity.

An optional independently noisy witness channel can help if it shares the fixture artifact but not the material response. In a separate quick synthetic benchmark (600 episodes per case per condition), paired-witness detection was 92.00% nominal and 72.83% under stress, while shared mimic flagging was 0.50% and 0.17%. Unshared mimics remained indistinguishable from material. This is a conditional simulation result, not a validated physical correction.

**Next scientific step:** independently characterize instrument timing and fixtures, collect calibrated complex pressure/flow spectra across multiple real specimens and controls, blind the material identities, and evaluate pre-specified thresholds on new experiments. Real noise, transport assumptions, repeatability and the physical origin of the signature must be independently tested.

---

**Status:** Mathematical derivation and synthetic algorithm validation only. No novel scientific law, experimental confirmation, verified degradation diagnostic or industrial performance is claimed. This page documents the R10 computational methodology and benchmark; it is not a peer-reviewed publication or a complete reproducible source-code release.
