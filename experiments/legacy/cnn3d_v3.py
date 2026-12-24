"""Version 3 (Direction 1): (2+1)D-CNN ablation family trained 100% from scratch.

- v3_1: 6-layer (2+1)D-CNN + BatchNorm + GAP3D (108,017 params)
- v3_2: v3_1 + Residual Skip Connections (111,073 params)
- v3_3: v3_2 + 3D Squeeze-and-Excitation Channel Attention (113,901 params)
- v3_3_w15: v3_3 width 1.5x (24->48->96, 254,083 params)
- v3_3_w20: v3_3 width 2.0x (32->64->128, 449,753 params)
- v3_4: v3_3 + Temporal Attention Pooling replacing GAP3D (114,958 params)
- v3_5: v3_4 with spatial-only pooling in the final block (114,958 params)

All architectures use 100% built-in Keras layers (no Lambda layers) for clean serialization.
"""

from __future__ import annotations

from tensorflow.keras import layers, models


def conv_2plus1d_unit(
    x: layers.Layer,
    filters: int,
    name_prefix: str,
    final_relu: bool = True,
) -> layers.Layer:
    """Factorized (2+1)D block: Conv3D(1x3x3)->BN->ReLU -> Conv3D(3x1x1)->BN[->ReLU]."""
    x = layers.Conv3D(
        filters,
        (1, 3, 3),
        padding="same",
        use_bias=False,
        kernel_initializer="he_normal",
        name=f"{name_prefix}_spatial_conv",
    )(x)
    x = layers.BatchNormalization(name=f"{name_prefix}_spatial_bn")(x)
    x = layers.ReLU(name=f"{name_prefix}_spatial_relu")(x)

    x = layers.Conv3D(
        filters,
        (3, 1, 1),
        padding="same",
        use_bias=False,
        kernel_initializer="he_normal",
        name=f"{name_prefix}_temp_conv",
    )(x)
    x = layers.BatchNormalization(name=f"{name_prefix}_temp_bn")(x)
    if final_relu:
        x = layers.ReLU(name=f"{name_prefix}_temp_relu")(x)
    return x


def se_block_3d(
    x: layers.Layer,
    filters: int,
    name_prefix: str,
    reduction: int = 4,
) -> layers.Layer:
    """3D Squeeze-and-Excitation channel attention block."""
    se = layers.GlobalAveragePooling3D(name=f"{name_prefix}_se_squeeze")(x)
    se = layers.Dense(
        max(4, filters // reduction),
        activation="relu",
        kernel_initializer="he_normal",
        name=f"{name_prefix}_se_fc1",
    )(se)
    se = layers.Dense(
        filters,
        activation="sigmoid",
        kernel_initializer="he_normal",
        name=f"{name_prefix}_se_fc2",
    )(se)
    se = layers.Reshape((1, 1, 1, filters), name=f"{name_prefix}_se_reshape")(se)
    return layers.Multiply(name=f"{name_prefix}_se_scale")([x, se])


def res_2plus1d_block(
    x: layers.Layer,
    filters: int,
    pool_size: tuple[int, int, int],
    name_prefix: str,
    use_residual: bool = False,
    use_se: bool = False,
) -> layers.Layer:
    """Build one stage consisting of 2x(2+1)D units, optional SE & Residual, and MaxPool3D."""
    main = conv_2plus1d_unit(x, filters, name_prefix=f"{name_prefix}_u1", final_relu=True)
    main = conv_2plus1d_unit(
        main, filters, name_prefix=f"{name_prefix}_u2", final_relu=not use_residual
    )

    if use_se:
        main = se_block_3d(main, filters, name_prefix=name_prefix, reduction=4)

    if use_residual:
        shortcut = layers.Conv3D(
            filters,
            (1, 1, 1),
            padding="same",
            use_bias=False,
            kernel_initializer="he_normal",
            name=f"{name_prefix}_skip_conv",
        )(x)
        shortcut = layers.BatchNormalization(name=f"{name_prefix}_skip_bn")(shortcut)
        main = layers.Add(name=f"{name_prefix}_add")([main, shortcut])
        main = layers.ReLU(name=f"{name_prefix}_out_relu")(main)

    return layers.MaxPooling3D(pool_size=pool_size, name=f"{name_prefix}_pool")(main)


def temporal_attention_pool(
    x: layers.Layer,
    attn_units: int = 16,
    name_prefix: str = "temp_attn",
) -> layers.Layer:
    """Spatial GAP followed by learned Softmax temporal attention across T slices."""
    t_steps = int(x.shape[1])
    pool_h = int(x.shape[2])
    pool_w = int(x.shape[3])
    c_dim = int(x.shape[4])

    seq = layers.AveragePooling3D(
        pool_size=(1, pool_h, pool_w), name=f"{name_prefix}_spatial_gap"
    )(x)
    seq = layers.Reshape((t_steps, c_dim), name=f"{name_prefix}_seq")(seq)

    score = layers.Dense(
        attn_units,
        activation="tanh",
        kernel_initializer="he_normal",
        name=f"{name_prefix}_fc1",
    )(seq)
    score = layers.Dense(1, kernel_initializer="he_normal", name=f"{name_prefix}_fc2")(score)
    weights = layers.Softmax(axis=1, name="temporal_attention_weights")(score)

    attended = layers.Dot(axes=(1, 1), name=f"{name_prefix}_dot")([weights, seq])
    return layers.Flatten(name=f"{name_prefix}_out")(attended)


def _build_v3_backbone(
    input_shape: tuple[int, int, int, int],
    model_name: str,
    use_residual: bool,
    use_se: bool,
    use_temp_attn: bool,
    dropout_head: float = 0.4,
    dense_units: int = 32,
    final_pool_size: tuple[int, int, int] = (2, 2, 2),
    block_filters: tuple[int, int, int] = (16, 32, 64),
    spatial_dropout: float = 0.0,
) -> models.Model:
    inputs = layers.Input(shape=input_shape, name="clip_input")
    x = res_2plus1d_block(
        inputs,
        filters=block_filters[0],
        pool_size=(1, 2, 2),
        name_prefix="block1",
        use_residual=use_residual,
        use_se=use_se,
    )
    x = res_2plus1d_block(
        x,
        filters=block_filters[1],
        pool_size=(2, 2, 2),
        name_prefix="block2",
        use_residual=use_residual,
        use_se=use_se,
    )
    if spatial_dropout > 0.0:
        x = layers.SpatialDropout3D(spatial_dropout, name="block2_sp_drop")(x)
    x = res_2plus1d_block(
        x,
        filters=block_filters[2],
        pool_size=final_pool_size,
        name_prefix="block3",
        use_residual=use_residual,
        use_se=use_se,
    )
    if spatial_dropout > 0.0:
        x = layers.SpatialDropout3D(spatial_dropout, name="block3_sp_drop")(x)

    if use_temp_attn:
        x = temporal_attention_pool(x, attn_units=16, name_prefix="temp_attn")
    else:
        x = layers.GlobalAveragePooling3D(name="global_avg_pool3d")(x)

    x = layers.Dropout(dropout_head, name="head_drop")(x)
    x = layers.Dense(
        dense_units,
        activation="relu",
        kernel_initializer="he_normal",
        name="head_dense",
    )(x)
    outputs = layers.Dense(1, activation="sigmoid", name="head_output")(x)
    return models.Model(inputs=inputs, outputs=outputs, name=model_name)


def build_v3_1_2plus1d(
    input_shape: tuple[int, int, int, int] = (20, 96, 96, 3),
) -> models.Model:
    """v3.1: 6-layer (2+1)D-CNN + BatchNorm + GAP3D (108,017 params)."""
    return _build_v3_backbone(
        input_shape=input_shape,
        model_name="SixLayerCNN_2Plus1D_V3_1",
        use_residual=False,
        use_se=False,
        use_temp_attn=False,
    )


def build_v3_2_res_2plus1d(
    input_shape: tuple[int, int, int, int] = (20, 96, 96, 3),
) -> models.Model:
    """v3.2: v3.1 + Residual Skip Connections (111,073 params)."""
    return _build_v3_backbone(
        input_shape=input_shape,
        model_name="Res2Plus1D_V3_2",
        use_residual=True,
        use_se=False,
        use_temp_attn=False,
    )


def build_v3_3_resse_2plus1d(
    input_shape: tuple[int, int, int, int] = (20, 96, 96, 3),
) -> models.Model:
    """v3.3: v3.2 + 3D SE Channel Attention (113,901 params)."""
    return _build_v3_backbone(
        input_shape=input_shape,
        model_name="ResSE2Plus1D_V3_3",
        use_residual=True,
        use_se=True,
        use_temp_attn=False,
    )


def build_v3_4_resse_2plus1d_tempattn(
    input_shape: tuple[int, int, int, int] = (20, 96, 96, 3),
) -> models.Model:
    """v3.4: v3.3 + Temporal Attention Pooling (114,958 params)."""
    return _build_v3_backbone(
        input_shape=input_shape,
        model_name="ResSE2Plus1D_TempAttn_V3_4",
        use_residual=True,
        use_se=True,
        use_temp_attn=True,
    )


def build_v3_5_resse_2plus1d_tempattn(
    input_shape: tuple[int, int, int, int] = (20, 96, 96, 3),
) -> models.Model:
    """Keep 10 temporal steps for attention when the input has 20 frames."""
    return _build_v3_backbone(
        input_shape=input_shape,
        model_name="ResSE2Plus1D_TempAttn_V3_5",
        use_residual=True,
        use_se=True,
        use_temp_attn=True,
        final_pool_size=(1, 2, 2),
    )


def build_v3_3_w15_resse_2plus1d(
    input_shape: tuple[int, int, int, int] = (20, 96, 96, 3),
) -> models.Model:
    """v3.3 width 1.5x (24->48->96, dense 48, SpatialDropout3D 0.10, 254,083 params)."""
    return _build_v3_backbone(
        input_shape=input_shape,
        model_name="ResSE2Plus1D_W15_V3_3",
        use_residual=True,
        use_se=True,
        use_temp_attn=False,
        block_filters=(24, 48, 96),
        dense_units=48,
        dropout_head=0.45,
        spatial_dropout=0.10,
    )


def build_v3_3_w20_resse_2plus1d(
    input_shape: tuple[int, int, int, int] = (20, 96, 96, 3),
) -> models.Model:
    """v3.3 width 2.0x (32->64->128, dense 64, SpatialDropout3D 0.15, 449,753 params)."""
    return _build_v3_backbone(
        input_shape=input_shape,
        model_name="ResSE2Plus1D_W20_V3_3",
        use_residual=True,
        use_se=True,
        use_temp_attn=False,
        block_filters=(32, 64, 128),
        dense_units=64,
        dropout_head=0.50,
        spatial_dropout=0.15,
    )
