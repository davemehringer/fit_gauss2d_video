#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

manim -qh --disable_caching script.py \
  Scene01_OpeningScope \
  Scene02_ModelDefinition \
  Scene03_ParameterizationAndInternalState \
  Scene04_InputConventionsFwhmSigma \
  Scene05_AutoSeedingWorkflow \
  Scene06_MaskingAndRetainedPixels \
  Scene07_CurveFitOptimization \
  Scene08_OutputsAndDiagnostics \
  Scene09_PixelVsWorldCoordinates

ffmpeg -y -f concat -safe 0 -i concat_1080p60.txt -c copy final_production.mp4
