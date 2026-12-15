"""Export the dense NGNN ridge operator using the immutable v1 dictionary."""

import hashlib
from pathlib import Path

import numpy as np


def build(source, destination):
    assert (
        hashlib.sha256(source.read_bytes()).hexdigest()
        == "e55ba67998039ba7cb4837798b0464e06e5939245d3275802cbbd6f0aa3fcb6a"
    )
    with np.load(source, allow_pickle=False) as artifact:
        basis = artifact["dictionary"].astype(np.float64)
        assert (
            np.all(artifact["code_channel_scale"] == 1)
            and not artifact["has_bias"].item()
        )
    assert basis.shape == (3072, 512)
    gram = basis.T @ basis + (1e-6 + 1e-8) * np.eye(512)
    projection = np.linalg.solve(gram, basis.T).T.copy()
    np.testing.assert_allclose(gram @ projection.T, basis.T, atol=1e-10)
    destination.parent.mkdir(exist_ok=True, parents=True)
    np.save(destination, projection, allow_pickle=False)
    print(hashlib.sha256(destination.read_bytes()).hexdigest())


if __name__ == "__main__":
    import sys

    build(Path(sys.argv[1]), Path(sys.argv[2]))
