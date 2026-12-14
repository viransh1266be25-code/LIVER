"""
HepatoCare AI - Pipeline Model Definitions
Decoupled model classes for clean serialization and unpickling across modules.
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any

NUMERICAL_FEATURES = [
    "Age", "Total_Bilirubin", "Direct_Bilirubin", "Alkaline_Phosphotase",
    "Alamine_Aminotransferase", "Aspartate_Aminotransferase",
    "Total_Protiens", "Albumin", "Albumin_and_Globulin_Ratio"
]

class PureLogisticRegression:
    def __init__(self, lr=0.01, max_iter=1000, l2_reg=0.1, random_state=42):
        self.lr = lr
        self.max_iter = max_iter
        self.l2_reg = l2_reg
        self.random_state = random_state
        self.weights = None
        self.bias = 0.0

    def sigmoid(self, z):
        return 1.0 / (1.0 + np.exp(-np.clip(z, -20, 20)))

    def fit(self, X: np.ndarray, y: np.ndarray):
        np.random.seed(self.random_state)
        n_samples, n_features = X.shape
        self.weights = np.random.randn(n_features) * 0.01
        self.bias = 0.0

        for _ in range(self.max_iter):
            linear_model = np.dot(X, self.weights) + self.bias
            y_predicted = self.sigmoid(linear_model)

            dw = (1 / n_samples) * (np.dot(X.T, (y_predicted - y)) + self.l2_reg * self.weights)
            db = (1 / n_samples) * np.sum(y_predicted - y)

            self.weights -= self.lr * dw
            self.bias -= self.lr * db
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        linear_model = np.dot(X, self.weights) + self.bias
        probs = self.sigmoid(linear_model)
        return np.vstack([1.0 - probs, probs]).T

    def predict(self, X: np.ndarray, threshold=0.5) -> np.ndarray:
        probs = self.predict_proba(X)[:, 1]
        return (probs >= threshold).astype(int)

class DecisionNode:
    def __init__(self, feature=None, threshold=None, left=None, right=None, value=None):
        self.feature = feature
        self.threshold = threshold
        self.left = left
        self.right = right
        self.value = value

class PureDecisionTree:
    def __init__(self, max_depth=5, min_samples_split=5):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.root = None

    def fit(self, X: np.ndarray, y: np.ndarray):
        self.root = self._build_tree(X, y, depth=0)
        return self

    def _build_tree(self, X: np.ndarray, y: np.ndarray, depth: int):
        n_samples, n_features = X.shape
        if depth >= self.max_depth or n_samples < self.min_samples_split or len(np.unique(y)) == 1:
            leaf_val = float(np.mean(y))
            return DecisionNode(value=leaf_val)

        feat_idxs = np.random.choice(n_features, int(np.sqrt(n_features)) + 1, replace=False)
        best_feat, best_thresh = self._best_split(X, y, feat_idxs)
        
        if best_feat is None:
            return DecisionNode(value=float(np.mean(y)))

        left_idxs = X[:, best_feat] <= best_thresh
        right_idxs = X[:, best_feat] > best_thresh

        left_child = self._build_tree(X[left_idxs], y[left_idxs], depth + 1)
        right_child = self._build_tree(X[right_idxs], y[right_idxs], depth + 1)

        return DecisionNode(feature=best_feat, threshold=best_thresh, left=left_child, right=right_child)

    def _best_split(self, X: np.ndarray, y: np.ndarray, feat_idxs: np.ndarray):
        best_gain = -1.0
        split_idx, split_thresh = None, None
        parent_impurity = self._gini(y)

        for feat in feat_idxs:
            thresholds = np.percentile(X[:, feat], [25, 50, 75])
            for thresh in thresholds:
                left_y = y[X[:, feat] <= thresh]
                right_y = y[X[:, feat] > thresh]
                if len(left_y) == 0 or len(right_y) == 0:
                    continue
                gain = parent_impurity - (len(left_y)/len(y) * self._gini(left_y) + len(right_y)/len(y) * self._gini(right_y))
                if gain > best_gain:
                    best_gain = gain
                    split_idx = feat
                    split_thresh = thresh
        return split_idx, split_thresh

    def _gini(self, y: np.ndarray):
        p = np.mean(y)
        return 2 * p * (1 - p)

    def _predict_row(self, node: DecisionNode, x: np.ndarray) -> float:
        if node.value is not None:
            return node.value
        if x[node.feature] <= node.threshold:
            return self._predict_row(node.left, x)
        return self._predict_row(node.right, x)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        probs = np.array([self._predict_row(self.root, x) for x in X])
        return np.vstack([1.0 - probs, probs]).T

class PureRandomForest:
    def __init__(self, n_estimators=25, max_depth=6, random_state=42):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.random_state = random_state
        self.trees: List[PureDecisionTree] = []

    def fit(self, X: np.ndarray, y: np.ndarray):
        np.random.seed(self.random_state)
        self.trees = []
        n_samples = len(y)
        for i in range(self.n_estimators):
            idxs = np.random.choice(n_samples, n_samples, replace=True)
            tree = PureDecisionTree(max_depth=self.max_depth)
            tree.fit(X[idxs], y[idxs])
            self.trees.append(tree)
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        all_probs = np.array([tree.predict_proba(X)[:, 1] for tree in self.trees])
        avg_probs = np.mean(all_probs, axis=0)
        return np.vstack([1.0 - avg_probs, avg_probs]).T

    def predict(self, X: np.ndarray, threshold=0.5) -> np.ndarray:
        probs = self.predict_proba(X)[:, 1]
        return (probs >= threshold).astype(int)

class CleanILPDPipeline:
    def __init__(self, model):
        self.model = model
        self.means = {}
        self.stds = {}
        self.medians = {}

    def fit(self, df_x: pd.DataFrame, y: pd.Series):
        X = df_x.copy()
        for col in NUMERICAL_FEATURES:
            med = float(X[col].median())
            self.medians[col] = med
            X[col] = X[col].fillna(med)

        X_num = X[NUMERICAL_FEATURES].values.astype(float)
        gender_arr = (X["Gender"] == "Female").astype(float).values.reshape(-1, 1)
        X_all = np.hstack([X_num, gender_arr])

        self.means = np.mean(X_all, axis=0)
        self.stds = np.std(X_all, axis=0) + 1e-8
        X_scaled = (X_all - self.means) / self.stds

        self.model.fit(X_scaled, y.values)
        return self

    def transform(self, df_x: pd.DataFrame) -> np.ndarray:
        X = df_x.copy()
        for col in NUMERICAL_FEATURES:
            med = self.medians.get(col, 0.0)
            X[col] = X[col].fillna(med)
        X_num = X[NUMERICAL_FEATURES].values.astype(float)
        gender_arr = (X["Gender"] == "Female").astype(float).values.reshape(-1, 1)
        X_all = np.hstack([X_num, gender_arr])
        return (X_all - self.means) / self.stds

    def predict_proba(self, df_x: pd.DataFrame) -> np.ndarray:
        X_trans = self.transform(df_x)
        return self.model.predict_proba(X_trans)

    def predict(self, df_x: pd.DataFrame) -> np.ndarray:
        X_trans = self.transform(df_x)
        return self.model.predict(X_trans)
