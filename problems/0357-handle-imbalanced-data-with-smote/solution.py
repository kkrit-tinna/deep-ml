import numpy as np

def smote(X_minority: np.ndarray, n_synthetic: int, k: int = 5) -> np.ndarray:
    """
    Generate synthetic samples using SMOTE algorithm.

    Note: the random seed is set by the grader before your function runs,
    so you do NOT need to set it. Just use numpy's global RNG directly
    (np.random.randint, np.random.random, ...).

    Args:
        X_minority: 2D array of minority class samples (n_samples, n_features)
        n_synthetic: Number of synthetic samples to generate
        k: Number of nearest neighbors to consider

    Returns:
        2D array of synthetic samples (n_synthetic, n_features)
    """
    n_samples, n_features = X_minority.shape
    k_actual = min(k, n_samples - 1)

    if k_actual <= 0 or n_synthetic == 0:
        return np.empty((0, n_features))
    
    synthetic = np.empty((n_synthetic, n_features))

    for s in range(n_synthetic):
        i = np.random.randint(0, n_samples)
        j = np.random.randint(0, k_actual)
        gap = np.random.random()
        # Squared Euclidean distance preserves the ordering of Euclidean distance
        d = np.sum((X_minority - X_minority[i])**2, axis=1)
        # exclude the sample itself
        d[i] = np.inf

        neighbors = np.argsort(d, kind='stable')[: k_actual]
        nn = neighbors[j]

        synthetic[s] = X_minority[i] + gap * (X_minority[nn] - X_minority[i])

    return synthetic
