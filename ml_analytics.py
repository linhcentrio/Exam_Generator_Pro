""" Machine Learning Analytics for Personalized Recommendations """

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Any
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error
import streamlit as st
import logging
from database import db

class MLAnalytics:
    """Machine Learning powered analytics"""

    def __init__(self):
        self.scaler = StandardScaler()
        self.models = {}

    @st.cache_data(ttl=1800)  # Cache for 30 minutes
    def get_user_clusters(_self, min_users: int = 5) -> Dict[str, Any]:
        """Cluster users based on performance patterns"""
        try:
            # Get all user results with db.get_connection() as conn:
            with db.get_connection() as conn:
                query = """
                SELECT username, AVG(score) as avg_score, COUNT(*) as attempts, 
                       AVG(time_taken) as avg_time, 
                       SUM(CASE WHEN score >= 60 THEN 1 ELSE 0 END) as passes
                FROM results 
                GROUP BY username 
                HAVING attempts >= 3
                """
                results = pd.read_sql_query(query, conn)

            if len(results) < min_users:
                return {"clusters": [], "insights": "Insufficient data for clustering"}

            # Feature engineering
            features = ['avg_score', 'attempts', 'avg_time', 'passes']
            X = results[features].fillna(0)

            # Standardize features
            X_scaled = _self.scaler.fit_transform(X)

            # Determine optimal clusters (2-4)
            n_clusters = min(4, max(2, len(results) // 3))

            # Perform clustering
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            clusters = kmeans.fit_predict(X_scaled)
            results['cluster'] = clusters

            # Analyze clusters
            cluster_analysis = []
            cluster_names = ["Beginners", "Intermediate", "Advanced", "Expert"]

            for i in range(n_clusters):
                cluster_data = results[results['cluster'] == i]
                cluster_analysis.append({
                    "name": cluster_names[i] if i < len(cluster_names) else f"Group {i+1}",
                    "size": len(cluster_data),
                    "avg_score": cluster_data['avg_score'].mean(),
                    "avg_attempts": cluster_data['attempts'].mean(),
                    "characteristics": _self._describe_cluster(cluster_data)
                })

            return {
                "clusters": cluster_analysis,
                "user_clusters": results[['username', 'cluster']].to_dict('records'),
                "insights": _self._generate_cluster_insights(cluster_analysis)
            }

        except Exception as e:
            logging.error(f"Clustering failed: {e}")
            return {"clusters": [], "insights": "Clustering analysis unavailable"}

    def _describe_cluster(self, cluster_data: pd.DataFrame) -> str:
        """Generate cluster description"""
        avg_score = cluster_data['avg_score'].mean()
        avg_attempts = cluster_data['attempts'].mean()

        if avg_score >= 80:
            performance = "High performers"
        elif avg_score >= 60:
            performance = "Average performers"
        else:
            performance = "Struggling learners"

        activity = "Active" if avg_attempts >= 10 else "Moderate"

        return f"{performance}, {activity} users"

    def _generate_cluster_insights(self, clusters: List[Dict]) -> str:
        """Generate insights from cluster analysis"""
        if not clusters:
            return "No clusters found"

        largest_cluster = max(clusters, key=lambda x: x['size'])
        highest_score = max(clusters, key=lambda x: x['avg_score'])

        return f"Largest group: {largest_cluster['name']} ({largest_cluster['size']} users). " \
               f"Best performing: {highest_score['name']} (avg: {highest_score['avg_score']:.1f}%)"

    @st.cache_data(ttl=900)  # Cache for 15 minutes
    def predict_user_score(_self, username: str, exam_difficulty: str = "medium") -> Dict[str, Any]:
        """Predict user's likely score for an exam"""
        try:
            user_results = db.get_user_results(username)

            if len(user_results) < 3:
                return {
                    "prediction": None, 
                    "confidence": "low", 
                    "trend": "stable",
                    "message": "Need more attempts for accurate prediction"
                }

            # Prepare features
            scores = [r['score'] for r in user_results[-10:]]  # Last 10 attempts

            # Simple trend-based prediction
            if len(scores) >= 5:
                # Linear regression on recent scores
                X = np.array(range(len(scores))).reshape(-1, 1)
                y = np.array(scores)

                model = LinearRegression().fit(X, y)
                next_score = model.predict([[len(scores)]])[0]

                # Adjust for difficulty
                difficulty_modifiers = {"easy": 1.1, "medium": 1.0, "hard": 0.9}
                adjusted_score = next_score * difficulty_modifiers.get(exam_difficulty, 1.0)
                adjusted_score = max(0, min(100, adjusted_score))  # Clamp to 0-100

                # Calculate confidence based on score variance
                score_variance = np.var(scores)
                confidence = "high" if score_variance < 100 else "medium" if score_variance < 400 else "low"

                return {
                    "prediction": round(adjusted_score, 1),
                    "confidence": confidence,
                    "trend": "improving" if model.coef_[0] > 2 else "declining" if model.coef_[0] < -2 else "stable",
                    "message": f"Based on {len(scores)} recent attempts"
                }
            else:
                # Simple average for fewer attempts
                avg_score = sum(scores) / len(scores)
                return {
                    "prediction": round(avg_score, 1),
                    "confidence": "low",
                    "trend": "stable",
                    "message": "Limited data available"
                }

        except Exception as e:
            logging.error(f"Score prediction failed: {e}")
            return {
                "prediction": None, 
                "confidence": "low", 
                "trend": "stable",
                "message": "Prediction unavailable"
            }

    @st.cache_data(ttl=1800)
    def get_personalized_recommendations(_self, username: str) -> List[Dict[str, Any]]:
        """Get personalized study recommendations with fixed priority field"""
        try:
            user_results = db.get_user_results(username)

            if not user_results:
                return [{"type": "welcome", "priority": "medium", "message": "Start with some practice exams!"}]

            recommendations = []

            # Analyze performance patterns
            recent_scores = [r['score'] for r in user_results[-5:]]
            avg_recent = sum(recent_scores) / len(recent_scores)

            # Performance-based recommendations
            if avg_recent < 60:
                recommendations.append({
                    "type": "improvement",
                    "priority": "high",
                    "message": "Focus on fundamental concepts",
                    "action": "Review easier topics and practice more"
                })
            elif avg_recent < 80:
                recommendations.append({
                    "type": "challenge",
                    "priority": "medium",
                    "message": "Try medium difficulty exams",
                    "action": "Challenge yourself with harder questions"
                })
            else:
                recommendations.append({
                    "type": "excellence",
                    "priority": "low",
                    "message": "Excellent performance! Try advanced topics",
                    "action": "Explore complex subjects or help others"
                })

            # Difficulty-based recommendations
            difficulty_performance = _self._analyze_difficulty_performance(username)
            for difficulty, performance in difficulty_performance.items():
                if performance['avg_score'] < 60 and performance['attempts'] > 0:
                    recommendations.append({
                        "type": "difficulty_focus",
                        "priority": "medium",
                        "message": f"Improve {difficulty} difficulty performance",
                        "action": f"Practice more {difficulty} level questions"
                    })

            # Activity-based recommendations
            days_since_last = _self._days_since_last_attempt(user_results)
            if days_since_last > 7:
                recommendations.append({
                    "type": "activity",
                    "priority": "high",
                    "message": "Stay consistent with practice",
                    "action": "Take an exam this week"
                })

            return recommendations[:3]  # Limit to top 3 recommendations

        except Exception as e:
            logging.error(f"Recommendations failed: {e}")
            return [{"type": "error", "priority": "medium", "message": "Recommendations unavailable"}]

    def _analyze_difficulty_performance(self, username: str) -> Dict[str, Dict]:
        """Analyze performance by difficulty"""
        try:
            with db.get_connection() as conn:
                query = """
                SELECT e.difficulty, AVG(r.score) as avg_score, COUNT(*) as attempts
                FROM results r
                JOIN exams e ON r.exam_id = e.id
                WHERE r.username = ?
                GROUP BY e.difficulty
                """
                results = conn.execute(query, (username,)).fetchall()

            return {row['difficulty']: {"avg_score": row['avg_score'], "attempts": row['attempts']} for row in results}
        except:
            return {}

    def _days_since_last_attempt(self, results: List[Dict]) -> int:
        """Calculate days since last attempt"""
        if not results:
            return 999

        try:
            from datetime import datetime
            last_attempt = datetime.fromisoformat(results[0]['created_at'])
            return (datetime.now() - last_attempt).days
        except:
            return 0

    def get_learning_path(self, username: str) -> List[Dict[str, Any]]:
        """Generate adaptive learning path"""
        try:
            user_results = db.get_user_results(username)

            # Default path for new users
            if len(user_results) < 3:
                return [
                    {"difficulty": "easy", "topics": ["Basic concepts"], "reason": "Building foundation"},
                    {"difficulty": "medium", "topics": ["Intermediate topics"], "reason": "Progressive learning"},
                    {"difficulty": "hard", "topics": ["Advanced concepts"], "reason": "Challenge yourself"}
                ]

            # Analyze current level
            recent_performance = {
                "easy": [],
                "medium": [],
                "hard": []
            }

            # Group by difficulty
            for result in user_results[-10:]:  # Last 10 attempts
                exam = db.get_exam(result['exam_id'])
                if exam:
                    difficulty = exam.get('difficulty', 'medium')
                    recent_performance[difficulty].append(result['score'])

            # Generate adaptive path
            learning_path = []

            for difficulty in ["easy", "medium", "hard"]:
                scores = recent_performance[difficulty]
                if scores:
                    avg_score = sum(scores) / len(scores)
                    if avg_score < 70:
                        learning_path.append({
                            "difficulty": difficulty,
                            "topics": [f"{difficulty.title()} topics"],
                            "reason": f"Improve {difficulty} performance (current: {avg_score:.1f}%)"
                        })
                else:
                    learning_path.append({
                        "difficulty": difficulty,
                        "topics": [f"{difficulty.title()} topics"],
                        "reason": f"Explore {difficulty} level content"
                    })

            return learning_path

        except Exception as e:
            logging.error(f"Learning path generation failed: {e}")
            return []

# Global instance
@st.cache_resource
def get_ml_analytics():
    """Get cached ML analytics instance"""
    return MLAnalytics()
