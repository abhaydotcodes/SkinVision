"""
SkinVision Model Architecture
==========================================
Exact reproduction of the architecture from training__2_.ipynb.
Backbones: EfficientNet-B7, DenseNet201, ConvNeXt-Large (timm)
Fusion: Concatenate (6016ch) -> BatchNorm -> Min-Max Norm -> 1x1 Conv (3072ch)
Classifier: Dropout(0.5) -> Linear(3072, 23)

DO NOT modify this file's structure without also retraining --
the state_dict keys must match exactly for checkpoint loading to work.
"""

import torch
import torch.nn as nn
import timm


# ==========================================================
# EfficientNet-B7 Backbone
# ==========================================================
class EfficientNetBackbone(nn.Module):
    def __init__(self):
        super().__init__()
        self.model = timm.create_model(
            "tf_efficientnet_b7",
            pretrained=False,  # weights come from checkpoint, not ImageNet
            num_classes=0,
            global_pool="",
        )
        self.pool = nn.AdaptiveAvgPool2d((7, 7))
        self.out_channels = 2560

    def forward(self, x):
        x = self.model.forward_features(x)
        x = self.pool(x)
        return x


# ==========================================================
# DenseNet201 Backbone
# ==========================================================
class DenseNetBackbone(nn.Module):
    def __init__(self):
        super().__init__()
        self.model = timm.create_model(
            "densenet201",
            pretrained=False,
            num_classes=0,
            global_pool="",
        )
        self.pool = nn.AdaptiveAvgPool2d((7, 7))
        self.out_channels = 1920

    def forward(self, x):
        x = self.model.forward_features(x)
        x = self.pool(x)
        return x


# ==========================================================
# ConvNeXt-Large Backbone
# ==========================================================
class ConvNeXtBackbone(nn.Module):
    def __init__(self):
        super().__init__()
        self.model = timm.create_model(
            "convnext_large.fb_in22k_ft_in1k_384",
            pretrained=False,
            num_classes=0,
            global_pool="",
        )
        self.pool = nn.AdaptiveAvgPool2d((7, 7))
        self.out_channels = 1536

    def forward(self, x):
        x = self.model.forward_features(x)
        x = self.pool(x)
        return x


# ==========================================================
# CHASHNIt Feature Fusion
# ==========================================================
class FeatureFusion(nn.Module):
    def __init__(self):
        super().__init__()
        self.batch_norm = nn.BatchNorm2d(6016)
        self.fusion = nn.Sequential(
            nn.Conv2d(
                in_channels=6016,
                out_channels=3072,
                kernel_size=1,
                stride=1,
                padding=0,
                bias=False,
            ),
            nn.BatchNorm2d(3072),
            nn.ReLU(inplace=True),
        )

    def min_max_normalize(self, x):
        B = x.size(0)
        x = x.view(B, -1)
        x_min = x.min(dim=1, keepdim=True)[0]
        x_max = x.max(dim=1, keepdim=True)[0]
        x = (x - x_min) / (x_max - x_min + 1e-8)
        x = x.view(B, 6016, 7, 7)
        return x

    def forward(self, eff_features, dense_features, convnext_features):
        x = torch.cat([eff_features, dense_features, convnext_features], dim=1)
        x = self.batch_norm(x)
        x = self.min_max_normalize(x)
        x = self.fusion(x)
        return x


# ==========================================================
# SkinVision Model
# ==========================================================
class SkinVision(nn.Module):
    def __init__(self, num_classes=23):
        super().__init__()
        self.efficientnet = EfficientNetBackbone()
        self.densenet = DenseNetBackbone()
        self.convnext = ConvNeXtBackbone()
        self.fusion = FeatureFusion()
        self.global_pool = nn.AdaptiveAvgPool2d((1, 1))
        self.classifier = nn.Sequential(
            nn.Dropout(0.5),
            nn.Linear(3072, num_classes),
        )

    def forward(self, x):
        eff_features = self.efficientnet(x)
        dense_features = self.densenet(x)
        conv_features = self.convnext(x)

        fused = self.fusion(eff_features, dense_features, conv_features)

        fused = self.global_pool(fused)
        fused = torch.flatten(fused, start_dim=1)

        logits = self.classifier(fused)
        return logits

    def get_gradcam_target_layer(self):
        """
        Returns the layer to hook for Grad-CAM.
        We use the last conv in the fusion block since it's the final
        spatial feature map before global pooling -- it reflects the
        combined attention of all three backbones.
        """
        return self.fusion.fusion[0]


def load_model(checkpoint_path: str, device: torch.device, num_classes: int = 23) -> SkinVision:
    """
    Loads SkinVision model with trained weights from a checkpoint dict
    saved via: torch.save({"epoch": ..., "model_state_dict": ..., "val_loss": ...}, path)
    """
    model = SkinVision(num_classes=num_classes).to(device)
    checkpoint = torch.load(checkpoint_path, map_location=device)

    state_dict = checkpoint["model_state_dict"] if "model_state_dict" in checkpoint else checkpoint
    model.load_state_dict(state_dict)
    model.to(device)
    model.eval()
    return model
