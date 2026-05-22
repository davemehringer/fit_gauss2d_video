# Project Plan: Astroviper Multi-Gaussian 2D Fitting Explainer

Audience: Professional astronomer researchers
Target runtime: ~4m30s to ~5m15s
Style: Methods-focused, implementation-faithful, concise technical narration
Visual direction: dark academic / 3Blue1Brown-inspired, but tuned for astronomy image-analysis workflows

## Core teaching goal
Explain how `fit_multi_gaussian2d` takes one image plane, models it as a shared offset plus N rotated elliptical Gaussian components, seeds the optimizer, fits only retained pixels with bounded nonlinear least squares, and returns fit products that can be inspected plane-by-plane or across cubes.

## Aha moment
The fitter is not “mysterious Gaussian magic.” It is a very explicit pipeline:
1. decide which pixels count,
2. make a physically sensible starting guess,
3. pack all component parameters into one optimizer vector,
4. fit a summed model on the retained coordinates,
5. judge the result from residual structure and uncertainty fields.

## Narrative throughline
We begin with an astronomical cutout containing compact, blended emission. The video then peels back the implementation in the same order the code executes: model definition, parameter packing, guess normalization, auto-seeding, masking/thresholding, `curve_fit`, and outputs. We end by positioning the current implementation as a general image-plane fitter and pointing toward metadata-aware integration with the xradio image schema.

## Source anchors from astroviper
- Main project: `/Users/dmehring/projects/astroviper`
- Primary implementation: `src/astroviper/distributed/image_analysis/multi_gaussian2d_fit.py`
- Demo notebook: `docs/multi_gaussian2d_fit.ipynb`
- Benchmark scene generation: `tests/benchmark/distributed/image_analysis/benchmark_multi_gaussian2d_fit.py`
- Behavioral tests: `tests/unit/distributed/image_analysis/test_multi_gaussian2d_fit.py`

## Technical claims the visuals should remain faithful to
- Core component is a rotated elliptical 2-D Gaussian.
- Full model is `offset + sum_i G_i(x, y)`.
- Internal optimizer layout is `[offset, amp1, x01, y01, sx1, sy1, th1, ...]`.
- Public guesses may be supplied in array/dict forms and can begin in FWHM units.
- Auto-seeding uses retained pixels, median-based offset estimation, greedy brightest-pixel selection, exclusion-radius suppression, and default widths/angles.
- Fitting is done on flattened retained coordinates and values with `scipy.optimize.curve_fit` and bounds.
- Outputs can include fitted parameters, errors, model, residual, success flags, and variance explained.
- Coordinate handling matters: pixel-space and world-space reporting can both appear depending on inputs and settings.

## Visual language
- Background: `#1C1C1C`
- Primary: `#58C4DD` (cyan)
- Secondary: `#83C167` (green)
- Accent: `#FFFF00` (yellow)
- Warning: `#FF6B6B` (red)
- Residual emphasis: `#FF9F1C` (orange)
- Typography: monospace throughout for stable rendering and terminal-like technical tone

## Scene storyboard

### 1. Scene01_OpeningScope (18–22s)
Purpose:
- Establish the scientific use case and scope.

Visual beats:
- Show a stylized astronomy cutout.
- Add tags like “compact emission,” “blended structure,” and “image-plane fit.”
- Introduce a bottom pipeline strip for orientation.

Suggested narration:
- “This fitter is designed for compact or moderately blended structure in astronomical image planes.”
- “The implementation is schema-agnostic today: it fits what the plane looks like, not yet the full metadata context.”

### 2. Scene02_ModelDefinition (24–30s)
Purpose:
- Make the model explicit before discussing optimization.

Visual beats:
- Reveal the equation `model(x,y)=offset+sum_i G_i(x,y)`.
- Show separate offset and component panels combining into the model panel.
- Keep the composition visual, not symbolic only.

Suggested narration:
- “The model is a shared background offset plus a sum of rotated elliptical Gaussian components.”
- “Each component captures one compact structure; the sum explains the observed plane.”

### 3. Scene03_ParameterizationAndInternalState (26–30s)
Purpose:
- Show how the code turns the model into one optimizer state vector.

Visual beats:
- Animate a packed ribbon:
  `[offset | amp1 x01 y01 sx1 sy1 th1 | amp2 x02 y02 sx2 sy2 th2 | ...]`
- Pair each parameter block with a drawn ellipse.
- Emphasize sigma widths and rotation.

Suggested narration:
- “Internally, every component is unpacked into amplitude, center, principal-axis widths, and angle.”
- “Those per-component parameters are concatenated into one vector because the optimizer solves the whole model jointly.”

### 4. Scene04_InputConventionsFwhmSigma (16–20s)
Purpose:
- Clarify the user-facing versus optimizer-facing width conventions.

Visual beats:
- Show a left box for public guesses in FWHM form.
- Show a right box for optimizer state in sigma form.
- Connect them with a conversion arrow.

Suggested narration:
- “User guesses often arrive in a more astronomer-friendly FWHM convention.”
- “Before optimization, widths are normalized into sigma units used by the internal Gaussian parameterization.”

### 5. Scene05_AutoSeedingWorkflow (32–38s)
Purpose:
- Explain how automatic initial guesses are constructed.

Visual beats:
- Start with a noisy plane.
- Show mask/thresholding reducing to retained pixels.
- Add a median-based offset badge.
- Drop a first peak marker, show an exclusion circle, then a second peak marker.
- Draw default ellipses around seeded peaks.

Suggested narration:
- “If guesses are not supplied, the fitter seeds itself from the retained pixels.”
- “It estimates the offset from a median, then greedily selects the brightest remaining peak, suppresses a neighborhood, and repeats.”
- “The resulting seed is simple but structured enough to hand the optimizer a plausible basin of attraction.”

### 6. Scene06_MaskingAndRetainedPixels (20–24s)
Purpose:
- Explain that not every image pixel participates in the fit.

Visual beats:
- Show an input panel with overlays labeled user mask, min threshold, and max threshold.
- Write the final-mask expression.
- Reveal `x_flat`, `y_flat`, and `z_flat` as the arrays actually passed downstream.

Suggested narration:
- “The fit is only defined on the pixels that survive the user mask and threshold logic.”
- “Those retained coordinates and values are then flattened into the vectors used by the model evaluation and optimizer.”

### 7. Scene07_CurveFitOptimization (32–38s)
Purpose:
- Show what `curve_fit` is solving.

Visual beats:
- Put observed, model, and residual panels side by side.
- Show the packed parameter ribbon at the top.
- Animate a component ellipse shifting, stretching, and rotating through pseudo-iterations.
- Highlight that bounds constrain the search.

Suggested narration:
- “Optimization happens on flattened coordinates, not by repeatedly rebuilding the whole image plane abstraction.”
- “`scipy.optimize.curve_fit` adjusts the packed parameter vector within bounds until the summed model best matches the retained data.”
- “Residual structure, not just convergence, is what tells you whether the fit actually succeeded scientifically.”

### 8. Scene08_OutputsAndDiagnostics (26–32s)
Purpose:
- Show what products users get back.

Visual beats:
- Split output box into fitted parameters and diagnostics.
- Include uncertainty caveat for ill-conditioned covariance.

Suggested narration:
- “The useful result is not just one set of fitted amplitudes and centers.”
- “The implementation can also provide diagnostics such as model, residual, variance explained, success state, and parameter uncertainties.”
- “If the covariance is poorly conditioned, uncertainty fields may degrade or become non-finite.”

### 9. Scene09_PixelVsWorldCoordinates (20–24s)
Purpose:
- Connect the math to astronomy coordinate semantics.

Visual beats:
- Place a pixel-frame panel beside a world-frame panel.
- Draw the same ellipse in both frames.
- Show variable names for pixel and world centers.

Suggested narration:
- “Depending on labeled coordinates and fit settings, the reported centers may be interpreted in pixel coordinates, world coordinates, or both.”
- “That distinction matters when you connect the fit back to the science product.”

### 10. Scene10_LimitationsAndRoadmap (28–34s)
Purpose:
- End honestly: when the fitter works, when it strains, and where it is going.

Visual beats:
- Show isolated peaks, blended peaks, and non-Gaussian cases.
- Add a “current” box for generic fitter and a “next” box for xradio metadata-aware integration.
- Summarize the six-step operational recipe.

Suggested narration:
- “This approach is strongest when compact structure is reasonably describable by a small number of Gaussian components.”
- “Residuals become the warning light for blends, mismatch, or non-Gaussian morphology.”
- “The next architectural step is not changing the core optimizer, but wrapping it in metadata-aware image semantics.”

## Production checklist
- Draft render each scene at `-ql`.
- Prioritize visual polish on Scenes 2, 5, and 7.
- Verify scene transitions and title consistency.
- Update `concat.txt` if quality preset changes.
- Stitch clips with ffmpeg.
- Optionally add subcaptions/narration timing in a second pass.

## Deliverables in this directory
- `plan.md` — storyboard and production notes
- `script.py` — initial Manim scene implementation
- `concat.txt` — ffmpeg concat file for draft render output
- `render.sh` — convenience render/stitch script

## Next polish passes
- Replace placeholder heat panels with benchmark-derived synthetic source geometry.
- Add subcaptions to every major animation beat.
- Consider a short appendix scene for angle convention (`math`, `pa`, `auto`) if the audience needs implementation-level detail.
- Consider a separate companion slide or notebook figure with exact API call signatures.
