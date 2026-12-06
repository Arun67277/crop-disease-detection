"""Model architectures for AgroSense: Custom CNN, MobileNetV2, EfficientNet-B0, and ConvNeXt-Tiny."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import torch
import torch.nn as nn
from torchvision.models import (
    ConvNeXt_Tiny_Weights,
    EfficientNet_B0_Weights,
    MobileNet_V2_Weights,
    convnext_tiny,
    efficientnet_b0,
    mobilenet_v2,
)


class CustomCNN(nn.Module):
    """4-block Convolutional Neural Network trained from scratch as the baseline model."""

    def __init__(self, num_classes: int, dropout: float = 0.35) -> None:
        super().__init__()
        self.features = nn.Sequential(
            self._conv_block(3, 16),
            self._conv_block(16, 32),
            self._conv_block(32, 64),
            self._conv_block(64, 128),
        )
        self.pool = nn.AdaptiveAvgPool2d((1, 1))
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Dropout(p=dropout),
            nn.Linear(128, 96),
            nn.ReLU(inplace=True),
            nn.Dropout(p=dropout * 0.5),
            nn.Linear(96, num_classes),
        )

    @staticmethod
    def _conv_block(in_channels: int, out_channels: int) -> nn.Sequential:
        return nn.Sequential(
            nn.Conv2d(in_channels, out_channels, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.features(x)
        x = self.pool(x)
        return self.classifier(x)


def build_mobilenet_v2(
    num_classes: int,
    pretrained: bool = True,
    pretrained_weights_path: Optional[Path] = None,
    dropout: float = 0.35,
) -> nn.Module:
    """Create a MobileNetV2 model for plant disease classification."""
    if pretrained and pretrained_weights_path is not None and pretrained_weights_path.exists():
        model = mobilenet_v2(weights=None)
        state_dict = torch.load(pretrained_weights_path, map_location="cpu", weights_only=True)
        model.load_state_dict(state_dict)
    elif pretrained:
        model = mobilenet_v2(weights=MobileNet_V2_Weights.DEFAULT)
    else:
        model = mobilenet_v2(weights=None)

    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(p=dropout),
        nn.Linear(in_features, num_classes),
    )
    return model


def build_efficientnet_b0(
    num_classes: int,
    pretrained: bool = True,
    pretrained_weights_path: Optional[Path] = None,
    dropout: float = 0.35,
) -> nn.Module:
    """Create an EfficientNet-B0 model for fine-grained plant disease classification."""
    if pretrained and pretrained_weights_path is not None and pretrained_weights_path.exists():
        model = efficientnet_b0(weights=None)
        state_dict = torch.load(pretrained_weights_path, map_location="cpu", weights_only=True)
        model.load_state_dict(state_dict)
    elif pretrained:
        model = efficientnet_b0(weights=EfficientNet_B0_Weights.DEFAULT)
    else:
        model = efficientnet_b0(weights=None)

    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(p=dropout),
        nn.Linear(in_features, 256),
        nn.SiLU(inplace=True),
        nn.Dropout(p=dropout * 0.5),
        nn.Linear(256, num_classes),
    )
    return model


def build_convnext_tiny(
    num_classes: int,
    pretrained: bool = True,
    pretrained_weights_path: Optional[Path] = None,
    dropout: float = 0.35,
) -> nn.Module:
    """Create a ConvNeXt-Tiny model for high-accuracy plant disease classification."""
    if pretrained and pretrained_weights_path is not None and pretrained_weights_path.exists():
        model = convnext_tiny(weights=None)
        state_dict = torch.load(pretrained_weights_path, map_location="cpu", weights_only=True)
        model.load_state_dict(state_dict)
    elif pretrained:
        model = convnext_tiny(weights=ConvNeXt_Tiny_Weights.DEFAULT)
    else:
        model = convnext_tiny(weights=None)

    norm_layer = model.classifier[0]
    in_features = model.classifier[2].in_features
    model.classifier = nn.Sequential(
        norm_layer,
        nn.Flatten(1),
        nn.Dropout(p=dropout),
        nn.Linear(in_features, 256),
        nn.GELU(),
        nn.Dropout(p=dropout * 0.5),
        nn.Linear(256, num_classes),
    )
    return model


def build_model(
    arch: str,
    num_classes: int,
    pretrained: bool = False,
    pretrained_weights_path: Optional[Path] = None,
) -> nn.Module:
    """Instantiate a supported model architecture by name."""
    if arch == "custom_cnn":
        return CustomCNN(num_classes=num_classes)
    if arch == "mobilenet_v2":
        return build_mobilenet_v2(
            num_classes=num_classes,
            pretrained=pretrained,
            pretrained_weights_path=pretrained_weights_path,
        )
    if arch == "efficientnet_b0":
        return build_efficientnet_b0(
            num_classes=num_classes,
            pretrained=pretrained,
            pretrained_weights_path=pretrained_weights_path,
        )
    if arch == "convnext_tiny":
        return build_convnext_tiny(
            num_classes=num_classes,
            pretrained=pretrained,
            pretrained_weights_path=pretrained_weights_path,
        )
    raise ValueError(f"Unsupported architecture: {arch}")
