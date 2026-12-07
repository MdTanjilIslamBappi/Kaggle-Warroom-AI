# Kaggle Learn: Computer Vision (Keras/TF convnets), 2026-12-04

Status: DONE 2026-12-04, 100% on portal (6 tutorials + 6 exercises, run in Chrome on CPU).

## Lessons
1. **Convolutional classifier**: base (conv feature extractor) + head (dense classifier). Transfer learning: load pretrained base (VGG16 / InceptionV1), `base.trainable = False`, add `Flatten` + `Dense(6, relu)` + `Dense(1, sigmoid)`; compile `Adam(epsilon=0.01)`, `binary_crossentropy`, `binary_accuracy`. InceptionV1 curves overfit less than VGG16 on Car-or-Truck.
2. **Convolution and ReLU**: feature extraction = filter (conv), detect (ReLU), condense (pool). Kernel = learned weights; edge-detect kernel `[[-1,-1,-1],[-1,8,-1],[-1,-1,-1]]`. Backend ops `tf.nn.conv2d`, `tf.nn.relu`. ReLU zeros the "unimportant" responses -> sparse feature maps.
3. **Maximum pooling**: `tf.nn.pool(window_shape=(2,2), pooling_type='MAX', strides=(2,2), padding='SAME')` / `layers.MaxPool2D`. Removes zero-padding and gives small translation invariance. GlobalAvgPool2D shrinks each feature map to one number, so the base output becomes a feature vector (the head can be a simple logistic model).
4. **Sliding window**: params = kernel size, stride, padding ('valid' shrinks, 'same' keeps size). Receptive field grows with depth (3x3 stacked twice = 5x5). Same idea in 1-D: `tf.nn.conv1d` with detrend `[-1,1]`, moving-average, Spencer kernels on time series (useful for feature engineering on sequences).
5. **Custom convnets**: blocks of Conv2D(+Conv2D) + MaxPool with filters doubling 32->64->128; deeper = larger receptive field and more abstract features; adding block 3 reduced overfitting vs tutorial 1.
6. **Data augmentation**: Keras preprocessing layers inside the model (`RandomContrast(0.1)`, `RandomFlip('horizontal')`, `RandomRotation(0.1)`, `RandomTranslation`, `RandomWidth`); only active in training. Choose transforms that preserve the label (no vertical flip for cars, ok for satellite/medical). BatchNormalization(renorm=True) stabilises training.

## Use in our projects
- **ConnectX / game agents**: the board is an image; a small convnet (3x3 kernels, `padding='same'`, no pooling on a 6x7 board) over 2-channel (own/opp) planes is the standard policy/value net; symmetry augmentation = horizontal flip (Connect4 is mirror symmetric), which doubles self-play data for free.
- **Santa / grid puzzles**: 2-D conv features on grid states; pooling only when location invariance is wanted.
- **Time-series (NTL, fraud)**: 1-D conv kernels (detrend, smoothing) as cheap engineered features before GBDT.
- **Transfer learning first**: freeze the pretrained base, train the head, then optionally unfreeze top blocks with a low LR.
- Kaggle GPU quota exhausted -> set the notebook accelerator to None; tiny convnets still train on CPU (reduced epochs).

## Exercise results (CPU, reduced epochs; numbers are what the runs printed)
- ex1 InceptionV1 base + Dense(6)/Dense(1) head, 5 epochs: val_binary_accuracy 0.809 -> 0.825 -> 0.833 -> 0.837 (epoch 5 val not captured); ~100-150 s/epoch on CPU.
- ex5 custom 3-block convnet, 1 epoch: val_binary_accuracy 0.578 (from scratch learns slowly; pretrained base wins at low budget).
- ex6 same + augmentation, 1 epoch: val_binary_accuracy 0.578, 533 s/epoch (augmentation layers make CPU training ~3x slower).
- ex4 is concept-only (receptive field of three stacked 3x3 = 7x7).

## Portal gotchas
- Forks of CV exercises 1, 5 and 6 default to GPU T4 x2; with GPU quota used up (32:18/30 h on 12-04) switch Session options > Accelerator to None before Run All.
- Clicking the table of contents during a run once raised a JS dialog that froze the tab; navigate to the /edit URL to recover, re-import, Run All once.
- Exercise 4: Run All stopped before q_1.check(); run that cell alone (shift+Enter) for credit.
