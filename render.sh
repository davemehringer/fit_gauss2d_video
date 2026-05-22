#!/usr/bin/env bash
set -euo pipefail

# Draft render (fast)
manim -ql --disable_caching script.py \
  Scene01_OpeningScope \
  Scene02_ModelDefinition \
  Scene03_ParameterizationAndInternalState \
  Scene04_InputConventionsFwhmSigma \
  Scene05_AutoSeedingWorkflow \
  Scene06_MaskingAndRetainedPixels \
  Scene07_CurveFitOptimization \
  Scene08_OutputsAndDiagnostics \
  Scene09_PixelVsWorldCoordinates

# Stitch draft output
ffmpeg -y -f concat -safe 0 -i concat.txt -c copy final.mp4

# For production quality, switch to -qh and update concat paths to 1080p60.
