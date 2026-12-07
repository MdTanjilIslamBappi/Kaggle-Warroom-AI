# Kaggle Learn guide: Advanced NLP (Large Language Models), read in full 2026-12-03

Source: https://www.kaggle.com/learn-guide/advanced-nlp, all 3,795 characters of the guide page, plus all 6 linked notebooks by arminnorouzig, read cell by cell. Local copies are in `~/kb_sources/notebooks/arminnorouzig__advanced-nlp-*`.

## Page links (all 13 checked)
- Course notebooks:
  - Module 1: Attention Revolution
  - Module 2: Positional Encoding
  - Module 3: Encoder & Decoder
  - Module 4: Building the Transformer
  - Module 5: Inference & Translation
  - Conclusion
- Prerequisites:
  - intermediate-nlp guide, with modules Word Embeddings, RNNs and LSTM
  - Kaggle Python course

## Content, module by module
1. **Attention.**
   - Formula: softmax(QK^T/sqrt(d_k))V. The sqrt(d_k) scaling keeps the softmax from saturating.
   - Softmax alternatives it lists: hard attention, sparsemax, sigmoid attention, and linear attention (O(N) instead of O(N^2)).
   - Demo: `layers.MultiHeadAttention` on Wiki-words 250-d embeddings, then GlobalAveragePooling and a sigmoid output. Trained on 200 samples for 5 epochs.
2. **Positional encoding.**
   - Self-attention alone is permutation-equivariant; the notebook proves this with np.allclose on swapped inputs.
   - Uses sinusoidal PE (sin on even dims, cos on odd, base 10000). It has 0 parameters and is added to the embeddings.
   - Checks that adjacent positions have higher cosine similarity than distant ones.
3. **Encoder and decoder layers.**
   - Both are post-LN: LayerNorm(x + Dropout(Sublayer(x))). The FFN is ReLU with dff = 2 to 4 times d_model.
   - The decoder layer adds masked self-attention and cross-attention, with Q from the decoder and K, V from the encoder.
   - An encoder-only classifier is the "BERT pattern".
4. **Full Transformer.**
   - Masks:
     - padding mask: token != 0, shape (b,1,L);
     - look-ahead mask: lower triangle;
     - combined mask: the AND of the two.
   - Embeddings are scaled by sqrt(d_model) before the PE is added.
   - Teacher forcing: input `tar[:, :-1]`, labels `tar[:, 1:]`, with SparseCCE(from_logits).
   - Data: 500 TED PT-EN pairs.
5. **Inference.**
   - Greedy autoregressive decoding, with no KV cache: it re-runs the full decoder every step.
   - Beam search, length penalty and coverage are named but not implemented.
   - The training/inference gap is laid out in a table: gold input at train time, own predictions at test time.
6. **Conclusion.**
   - Recap of the modules; BERT (MLM), GPT and T5 families; fine-tune with HF `transformers`.
   - Points to the Disaster Tweets competition.

## Defects found while reading (do not copy)
- **Vocabulary leak:** the vocabulary is adapted on the full dataset before `validation_split`. Already logged in 01_competition_craft.md.
- **Module 5 does not run:** it uses `df_sample` without defining it (the merge result is `df_merged`). Its prose still describes `tfds.load`, but the code reads CSVs.
- **Training pairs are not sentence pairs:** they are whole TED-talk *transcripts* cut to 40 tokens. Source and target are not aligned translations of each other, so "translation quality" there means little.
- **Inconsistent epoch counts:** the headers say 5 or 10 epochs, the code runs 30.
- **Special-token lookup:** the START/END ids are found as 'start'/'end', because TextVectorization strips the brackets. So any real word "start" or "end" collides with them.

## What this gives our projects (verdict)
**Nothing new for the NTL model stack.** We already run DeBERTa (an encoder-only Transformer) plus TF-IDF and n-grams. The course covers basics below that level: no pretraining, no fine-tuning recipes, no LoRA, no likelihood scoring.

Three ideas do transfer:
1. **Decoder LM = next-token likelihood (NTL).**
   - Module 5's loop is the same machinery as our LLM-likelihood features (NTL-20261205-001 GLM step 1, and the NTL-20261203-002 TPU kernel).
   - Per-token log-prob, entropy and rank under a causal mask are exactly "how surprised is model X by this text".
   - This supports the current plan; it adds no new idea.
2. **Exposure bias is the named cause of SANTA-017's failure.**
   - The ML ranker scored top-1 0.79 under teacher-forced evaluation, but the greedy rebuild got 0/48.
   - That is exactly the teacher-forcing/greedy gap in Module 5's table. The remedies are beam search (keep top-k partial programs) and scheduled sampling, i.e. training on the model's own rollouts.
   - If Santa ever reopens an ML-guided rebuild, try beam search over the ranker before declaring it killed. Gate: rebuild success > 0/48 at k = 8 on the same 48 cases, CPU only.
3. **Linear/sparse attention list.**
   - Linear attention is the mechanism behind Kimi-Linear (our private mirror). It explains why that model needs flash-linear-attention kernels offline.
   - No action needed.

**For quantum (VQCC): none.** It is the same verdict as for the other Learn courses.
