# 04 Domain reference

Sources: the NLP, CV, TensorFlow and Learn-course pages from the owner's list. Short by design; the course notebooks are linked in `SOURCES.md`.

## NLP ladder (Kaggle's three NLP guides)
1. **Intro** (tabular-style NLP):
   - clean (lowercase, strip punctuation, stopwords, stemming);
   - vectorise (bag of words, then TF-IDF, which down-weights common words);
   - XGBoost;
   - confusion matrix, precision/recall.

   **Leakage warning:** the notebooks fit the vectoriser before splitting; refit inside each fold instead.
2. **Intermediate:**
   - dense word embeddings (cosine similarity, PCA plots);
   - padding and sequence matrices;
   - SimpleRNN, LSTM (gates against vanishing gradients) and bidirectional LSTM, all in the Keras functional API.

   Motivation: bag of words loses word order ("not good, it was excellent").
3. **Advanced:**
   - a Transformer from scratch: Q/K/V self-attention, sine/cosine positional encoding, multi-head attention with add & norm and a feed-forward network;
   - encoder and decoder layers, causal masking;
   - a Portuguese→English translator with autoregressive decoding.

**Relevance to NTL:** our members already sit at the top of this ladder (fine-tuned LLM readers plus sparse TF-IDF specialists). The useful reminders are the leakage rule and that sparse n-gram models remain strong baselines (CLAUDE.md B2).

## Transfer learning for computer vision (guide plus example notebooks)
- **Pattern:** take an ImageNet- or COCO-pretrained backbone, replace the head, freeze it and then unfreeze it gradually, with augmentation.

| Task | Example (credit) | Backbone |
|---|---|---|
| Multiclass | Cats vs Dogs (gpreda); Brain-tumour MRI (jaykumar1607); APTOS retinopathy (carlolepelaars) | ResNet, EfficientNet |
| Multilabel | Human Protein Atlas RGBY (iafoss) | ResNet34, 4-channel input |
| Detection | Global Wheat DETR (tanulsingh077); Airbus ships Mask-RCNN (hmendonca) | DETR, Mask R-CNN |
| Segmentation | Sartorius cells (julian3833); SIIM pneumothorax (hmendonca) | Mask R-CNN |
| Emotion | gauravsharma99 (MobileNet), odins0n (DenseNet) | |
| Pose / keypoints | CenterNet baseline (hocop1) | CenterNet |
| Video anomaly | odins0n | DenseNet on frames |

## TensorFlow guide
- **Courses:** Intro to Deep Learning (Keras on tabular data), then Computer Vision (CNNs).
- **Advanced notebooks:**
  - cdeotte's TF roBERTa QA head (Tweet Sentiment Extraction, 0.705);
  - YOLOv3 in TF;
  - dimitreoliveira's deep-learning time series (MLP, CNN, LSTM, CNN-LSTM);
  - awsaf49's SETI EfficientNet on **TPU**, with TFRecords.
- **TPU tip:** TFRecord shards plus `tf.data` are the standard way to feed TPUs fast. This is relevant to our TPU quota (20 h a week) and the queued `ntl-tpu-probe`.

## Feature engineering (Learn course, Ryan Holbrook; all 7 lessons read)
1. **Mutual information** ranks features by how much they reveal about the target; it catches non-linear relationships that correlation misses.
   - Tell scikit-learn which features are discrete (`discrete_features=`); anything that must be a float is continuous.
   - **A low MI score does not mean useless:** a feature can matter through an *interaction*. In the course, `fuel_type` has low MI but splits the price-horsepower trend in two. Plot before dropping.
2. **Create features with pandas:**
   - mathematical transforms; counts (sum of booleans);
   - building up and breaking down strings (IDs, addresses, dates);
   - group transforms (`groupby().transform('mean')`).

   Rules of thumb:
   - Linear models learn sums and differences but nothing more complex.
   - **Ratios are hard for most models, so supply them.**
   - Neural nets need inputs scaled near 0.
   - Trees can approximate any combination but still gain from explicit key interactions when data is small.
   - **Counts help trees,** which cannot aggregate across many features on their own.

   Find ideas through domain research, the data documentation, past winning write-ups, and visualisation.
3. **K-means cluster labels or distances** as features, for spatial and segment structure.
   - The cluster label is *categorical*: one-hot encode it for linear models.
   - K-means is scale-sensitive, so rescale first.
   - The distances to centroids are also features.
4. **PCA:** decorrelate features and find new axes of variation; also useful for spotting anomalies.
   - Numeric features only; **standardise first**; constrain outliers.
   - Uses: use components as features, or use a loading to suggest a feature, e.g. a difference of two variables.
5. **Target encoding (mean or likelihood encoding):** replace a category with its target mean.
   - Risks: unknown and rare categories, and overfitting.
   - **Fit it on a separate "encoding" split** or out of fold.
   - **Smoothing:** `w·in_category + (1−w)·overall`; the m-estimate gives `w = n/(n+m)`, available as `category_encoders.MEstimateEncoder`.
   - Best for high-cardinality categories, e.g. zip codes.
6. **House Prices capstone pipeline:** load → clean → set dtypes (categorical/ordinal) → impute (0 for numbers, "None" for categories, or add missing-indicator columns) → baseline score → MI ranking → create features → K-means and PCA features → target encoding on a held-out split.
   - Label encoding is fine for tree ensembles; use one-hot for linear models.

## Data cleaning (Learn course, Rachael Tatman)
- **Missing values:** first ask *why* a value is missing (not recorded, or does not exist); then drop, fill, or impute with a missing-indicator column.
- **Scaling vs normalisation:**
  - *scaling* changes the range (min-max), for distance-based models;
  - *normalisation* changes the shape (e.g. Box-Cox) for models that assume a normal distribution.
- **Dates:** parse with an explicit `format=`, then check the day-of-month distribution.
- **Encodings:** detect with `charset_normalizer`/`chardet` before reading, and **convert to UTF-8 at read time**, then keep everything in UTF-8.
- **Inconsistent entries:** lowercase and strip, then fuzzy-match (`fuzzywuzzy` ratio) to merge near-duplicate categories.

## LLM engineering (GenAI course whitepapers and notebooks)
- **Inference acceleration** (Foundational LLMs whitepaper):
  - **Output-preserving, so try these first; they are quality-neutral:**
    - Flash Attention: exact attention with fewer memory reads and writes; 2–4× faster attention.
    - Prefix (KV) caching: reuse the prefill for a shared prefix. Keep the prefix stable; a timestamp at the start breaks the cache.
    - Speculative decoding: a small drafter proposes tokens and the large model verifies them in parallel. This only helps the decode phase, which is memory-bound.
    - Batching and parallelism.
  - **Output-approximating, which trades quality:** quantisation (int8/int4: less memory and communication, often a mild quality loss) and distillation.
  - Prefill (reading the input) is compute-bound; decode (generating) is memory-bound. Scoring the likelihood of a fixed passage is **prefill only**, so the decode-side tricks do not apply.
- **Fine-tuning:**
  - SFT, then RLHF.
  - **PEFT:** adapters, **LoRA** (two low-rank matrices; plug-and-play per task), QLoRA (quantised base), soft prompts.
  - The GenAI notebook tunes Gemini on only 50 rows per class with PEFT, and **evaluates the baseline before tuning**.
- **Embeddings** (whitepaper and notebooks):
  - The Gemini embedding `task_type` matters: `RETRIEVAL_QUERY` vs `RETRIEVAL_DOCUMENT` for search, `SEMANTIC_SIMILARITY`, `CLASSIFICATION`.
  - Evaluate retrieval with precision@k, recall@k and nDCG on labelled pairs.
  - Training uses dual encoders with a **contrastive loss** and hard-negative mining.
  - Classic recipe: embeddings as features feeding a small Keras head.
  - Vector search: LSH and trees, HNSW, ScaNN; vector databases bring operational costs.
  - RAG: Chroma, then retrieve, then generate with sources.
- **Gemini API features shown:**
  - function calling (OpenAPI schema or Python functions, including compositional calls);
  - Google Search grounding with source metadata;
  - the Live API;
  - streaming;
  - multimodal files;
  - context caching (billed per token-hour, so set an expiry);
  - `response_schema` for JSON;
  - LangGraph state-machine agents with a human node.
- **MLOps for GenAI** (whitepaper):
  - Lifecycle: discover → develop and experiment → evaluate → deploy → govern.
  - Version prompts, chains and datasets like code.
  - Evaluate automatically, with an LLM-judge (AutoSxS-style pairwise) once manual inspection stops scaling.
  - For agents: a tool registry, tool-selection strategies at scale, and observability plus memory.
- **Domain LLMs** (SecLM, Med-PaLM):
  - Domain models win through domain data plus task-specific evaluation, e.g. USMLE-style questions plus clinician panels.
  - Med-PaLM 2 used *ensemble refinement* (sample several reasoning paths, then refine), which is self-consistency's relative.

## Geospatial analysis (Learn course, all 5 lessons read)
- GeoPandas `GeoDataFrame`s with point, line and polygon geometry; read with `.read_file()`.
- **Coordinate reference systems:** always set or convert the CRS before measuring. Lat/lon (EPSG:4326) is in degrees, so project to a metre-based CRS for distances and areas.
  - All layers in one plot must share a CRS (`to_crs`).
  - folium needs EPSG:4326.
  - Equal-area projections are the right choice for areas.
- **Interactive maps** with folium: markers, clusters, heatmaps, choropleths.
- **Geocoding** turns place names into coordinates. Spatial joins (`sjoin`) match points to polygons.
- **Proximity analysis:** distances, buffers, `unary_union`, nearest features.
