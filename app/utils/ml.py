import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import pickle
import os
from typing import Tuple, List, Optional

from app.core.logging import get_logger

logger = get_logger(__name__)

# Model storage
MODEL_PATH = "anomaly_model.pkl"
SCALER_PATH = "scaler.pkl"


class AnomalyDetector:
    """ML-based anomaly detection using Isolation Forest."""
    
    def __init__(self, contamination: float = 0.1):
        """Initialize anomaly detector."""
        self.contamination = contamination
        self.model = None
        self.scaler = None
        self.is_trained = False
        self.feature_names = [
            "amount", "account_age_days", "transaction_frequency",
            "amount_zscore", "is_high_risk_merchant", "is_international",
            "device_risk_score"
        ]
        self.load_model()
    
    def extract_features(self, transaction: dict) -> List[float]:
        """Extract feature vector from transaction."""
        features = [
            float(transaction.get("amount", 0)),
            float(transaction.get("account_age_days", 1)),
            float(transaction.get("transaction_frequency", 0)),
            self._calculate_amount_zscore(transaction.get("amount", 0)),
            float(self._is_high_risk_merchant(transaction.get("merchant_category", ""))),
            float(transaction.get("is_international", False)),
            self._calculate_device_risk(transaction.get("device_id", ""))
        ]
        return features
    
    def train(self, transactions: List[dict]) -> None:
        """Train model on transaction history."""
        if not transactions:
            logger.warning("No transactions to train on, using untrained model")
            return
        
        X = np.array([self.extract_features(t) for t in transactions])
        
        # Fit scaler and model
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)
        
        self.model = IsolationForest(
            contamination=self.contamination,
            random_state=42,
            n_estimators=100
        )
        self.model.fit(X_scaled)
        self.is_trained = True
        
        self.save_model()
        logger.info(f"Model trained on {len(transactions)} transactions")
    
    def predict(self, transaction: dict) -> Tuple[bool, float]:
        """Predict if transaction is anomalous.
        
        Returns:
            (is_anomalous, anomaly_score)
        """
        if not self.is_trained or self.model is None or self.scaler is None:
            logger.warning("Model not trained, returning default scores")
            return False, 0.0
        
        X = np.array([self.extract_features(transaction)])
        X_scaled = self.scaler.transform(X)
        
        # Get prediction and anomaly score
        prediction = self.model.predict(X_scaled)[0]
        anomaly_score = -self.model.score_samples(X_scaled)[0]
        
        # Normalize score to 0-1 range
        anomaly_score = max(0, min(1, (anomaly_score + 2) / 4))
        
        is_anomalous = prediction == -1
        
        return is_anomalous, float(anomaly_score)
    
    def save_model(self) -> None:
        """Save trained model to disk."""
        if self.model and self.scaler:
            with open(MODEL_PATH, 'wb') as f:
                pickle.dump(self.model, f)
            with open(SCALER_PATH, 'wb') as f:
                pickle.dump(self.scaler, f)
            logger.info("Model saved successfully")
    
    def load_model(self) -> None:
        """Load model from disk if available."""
        if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
            try:
                with open(MODEL_PATH, 'rb') as f:
                    self.model = pickle.load(f)
                with open(SCALER_PATH, 'rb') as f:
                    self.scaler = pickle.load(f)
                self.is_trained = True
                logger.info("Model loaded from disk")
            except Exception as e:
                logger.error(f"Failed to load model: {e}")
    
    @staticmethod
    def _calculate_amount_zscore(amount: float, mean: float = 500, std: float = 1000) -> float:
        """Calculate Z-score for amount."""
        return abs((amount - mean) / std) if std != 0 else 0.0
    
    @staticmethod
    def _is_high_risk_merchant(category: str) -> int:
        """Check if merchant category is high-risk."""
        high_risk_categories = [
            "gambling", "cryptocurrency", "money_transfer", 
            "wire_transfer", "cash_advance", "jewelry"
        ]
        return 1 if category.lower() in high_risk_categories else 0
    
    @staticmethod
    def _calculate_device_risk(device_id: str) -> float:
        """Calculate device risk score (0-1)."""
        # Simple simulation: risk based on device_id characteristics
        return 0.3 if device_id else 0.0


# Global detector instance
detector = AnomalyDetector()
