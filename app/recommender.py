from pathlib import Path
from typing import Any, Dict, List, Tuple

from sentence_transformers import SentenceTransformer, util

from app.data import Plant

LOCAL_MODEL = Path(__file__).resolve().parents[1] / "models" / "plant-encoder"


class AIPlantRecommender:
    def __init__(
        self,
        plants: List[Plant],
        model_name: str = str(LOCAL_MODEL),
    ) -> None:
        print(f"Loading semantic model: {model_name}", flush=True)
        self.model = SentenceTransformer(model_name, local_files_only=True)
        self.plants = plants
        plant_texts = [
            f"{p.name}. {p.description} الإضاءة: {p.light}، الرطوبة: {p.humidity}، العناية: {p.care_level}"
            for p in self.plants
        ]
        self.plant_embeddings = self.model.encode(plant_texts, convert_to_tensor=True)
        print("Plant model is ready.", flush=True)

    def _climate_score(
        self,
        plant: Plant,
        current_temp: float,
        current_humidity: str,
        available_light: str,
    ) -> Tuple[float, List[str]]:
        score = 0.0
        reasons: List[str] = []
        if plant.min_temp <= current_temp <= plant.max_temp:
            score += 50.0
            reasons.append(
                f"درجة الحرارة ({current_temp:g}°C) مناسبة لمداه ({plant.min_temp:g}–{plant.max_temp:g}°C)"
            )
        else:
            diff = min(abs(current_temp - plant.min_temp), abs(current_temp - plant.max_temp))
            score += max(0.0, 50.0 - diff * 5.0)
            reasons.append(f"الحرارة ({current_temp:g}°C) قريبة من مداه الطبيعي")

        if plant.light == available_light:
            score += 30.0
            reasons.append("الإضاءة مطابقة لاحتياجه")
        elif available_light == "direct" and plant.light == "indirect":
            score += 15.0
            reasons.append("يفضّل إضاءة غير مباشرة (ابعده عن الشمس المباشرة)")
        elif available_light == "indirect" and plant.light == "low":
            score += 22.0
            reasons.append("يتحمل الإضاءة غير المباشرة والظل")
        else:
            score += 5.0

        if plant.humidity == current_humidity:
            score += 20.0
            reasons.append("الرطوبة مناسبة")
        else:
            score += 10.0
        return score, reasons

    def recommend(
        self,
        user_need_text: str,
        current_temp: float,
        current_humidity: str,
        available_light: str,
        pet_safe_only: bool = False,
        top_k: int = 3,
    ) -> List[Dict[str, Any]]:
        if not user_need_text.strip():
            return []
        query_embedding = self.model.encode(user_need_text, convert_to_tensor=True)
        cosine_scores = util.cos_sim(query_embedding, self.plant_embeddings)[0].cpu().tolist()
        semantic_scores = {
            plant.id: max(0.0, min(100.0, float(cosine_scores[idx]) * 100.0))
            for idx, plant in enumerate(self.plants)
        }
        return self.recommend_with_scores(
            current_temp, current_humidity, available_light, semantic_scores, pet_safe_only, top_k
        )

    def recommend_with_scores(
        self,
        current_temp: float,
        current_humidity: str,
        available_light: str,
        semantic_scores: Dict[str, float],
        pet_safe_only: bool = False,
        top_k: int = 3,
    ) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        for plant in self.plants:
            if pet_safe_only and not plant.pet_safe:
                continue
            semantic_score = max(0.0, min(100.0, float(semantic_scores.get(plant.id, 0.0))))
            climate_score, reasons = self._climate_score(
                plant, current_temp, current_humidity, available_light
            )
            final_score = 0.55 * climate_score + 0.45 * semantic_score
            results.append({
                "id": plant.id,
                "plant": plant.name,
                "description": plant.description,
                "final_score": round(final_score, 1),
                "semantic_match": round(semantic_score, 1),
                "climate_match": round(climate_score, 1),
                "care_level": plant.care_level,
                "pet_safe": plant.pet_safe,
                "reasons": reasons,
            })
        results.sort(key=lambda item: item["final_score"], reverse=True)
        return results[:max(1, min(top_k, len(results)))]
