#!/bin/bash
# Pull Kaggle Learn lesson + exercise notebooks (data only, never executed).
B=~/kdata/learn
pull(){ c=$1; l=$2; s=$3; d=$B/$c/dl_$l; [ -s "$d"/*.ipynb ] 2>/dev/null && return; mkdir -p $d; for t in 1 2 3; do kaggle kernels pull $s -p $d >/dev/null 2>&1 && break; sleep 5; done; ls $d/*.ipynb >/dev/null 2>&1 && echo "OK $c $l" || echo "FAIL $c $l $s"; }
A=alexisbcook; R=ryanholbrook; D=dansbecker; M=residentmario
c=intermediate-ml
for l in introduction missing-values categorical-variables pipelines cross-validation xgboost data-leakage; do pull $c $l $A/$l; pull $c ex_$l $A/exercise-$l; done
c=feature-engineering
for l in what-is-feature-engineering mutual-information creating-features clustering-with-k-means principal-component-analysis target-encoding feature-engineering-for-house-prices; do pull $c $l $R/$l; done
for l in what-is-feature-engineering mutual-information creating-features clustering-with-k-means principal-component-analysis target-encoding; do pull $c ex_$l $R/exercise-$l; done
c=ml-explainability
for l in use-cases-for-model-insights permutation-importance partial-plots shap-values advanced-uses-of-shap-values; do pull $c $l $D/$l; done
for l in permutation-importance partial-plots shap-values advanced-uses-of-shap-values; do pull $c ex_$l $D/exercise-$l; done
c=data-cleaning
for l in handling-missing-values scaling-and-normalization parsing-dates character-encodings inconsistent-data-entry; do pull $c $l $A/$l; pull $c ex_$l $A/exercise-$l; done
c=pandas
for l in creating-reading-and-writing indexing-selecting-assigning summary-functions-and-maps grouping-and-sorting data-types-and-missing-values renaming-and-combining; do pull $c $l $M/$l; pull $c ex_$l $M/exercise-$l; done
c=data-visualization
for l in hello-seaborn line-charts bar-charts-and-heatmaps scatter-plots distributions choosing-plot-types-and-custom-styles final-project; do pull $c $l $A/$l; pull $c ex_$l $A/exercise-$l; done
c=computer-vision
for l in the-convolutional-classifier convolution-and-relu maximum-pooling custom-convnets the-sliding-window data-augmentation; do pull $c $l $R/$l; pull $c ex_$l $R/exercise-$l; done
