"""
MLP network used by train.py and check_fairness.py.

It lives in its own module so the saved model.joblib can be loaded from any
script: pickle stores the class as ``model.MLP`` and imports it from here.
"""

import torch
import torch.nn as nn


class MLP(nn.Module):
    """
    Feed-forward network for binary classification.

    Parameters
    ----------
    input_dim : int
        Number of input features.
    output_dim : int
        Number of output classes.
    """

    def __init__(self, input_dim: int = 24, output_dim: int = 2) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.ReLU(),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Linear(32, output_dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Compute raw class scores (logits) for a batch of inputs.

        Parameters
        ----------
        x : torch.Tensor
            Input batch of shape ``(batch_size, input_dim)``.

        Returns
        -------
        torch.Tensor
            Logits of shape ``(batch_size, output_dim)``.
        """
        return self.net(x)
