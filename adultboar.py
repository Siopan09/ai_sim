import numpy as np
import random
from typing import Optional, Tuple, List, Any

class Boar:
    """種族特有の移動アルゴリズムを持つ子クラス (Verminを継承)"""
    def __init__(self, id: int, position: Tuple[float, float], movement_speed: float):
        self.id: int = id
        self.position: Tuple[float, float] = position
        self.movement_speed: float = movement_speed
        self.species_type: str = "Boar"

class Adultboar(Boar):
    """
    成獣イノシシクラス
    
    Vermin/Boarから継承した基本能力に加え、成獣特有の空腹度管理、
    索敵範囲、摂食行動をシミュレートする。
    """

    def __init__(
        self, 
        id: int, 
        position: Tuple[float, float], 
        movement_speed: float,
        hunger_level: float = 1.0,
        perception_range: float = 5.0
    ):
        """
        Adultboarの初期化
        """
        super().__init__(id, position, movement_speed)
        self.hunger_level: float = hunger_level
        self.perception_range: float = perception_range
        # 修正：IDではなくオブジェクトを直接保持する
        self.target_crop: Optional[Any] = None
        self.current_direction: np.ndarray = self._get_random_vector()
        
        # 個体差の導入 (アーキテクト提案)
        self.movement_speed *= random.uniform(0.9, 1.1)

    def _get_random_vector(self) -> np.ndarray:
        """ランダムな方向ベクトルを生成する内部メソッド"""
        angle = random.uniform(0, 2 * np.pi)
        return np.array([np.cos(angle), np.sin(angle)])

    def update_state(self) -> None:
        """
        ステップごとの空腹度減少を更新する。
        """
        self.hunger_level = max(0.0, self.hunger_level - 0.01)

    def search_food(self, field: Any) -> None:
        """
        周囲の作物を探索しターゲットを決定する。
        """
        crops = field.get_crops()
        closest_dist = float('inf')
        self.target_crop = None 

        for crop in crops:
            # 距離計算 (numpy活用)
            dist = np.linalg.norm(np.array(self.position) - np.array(crop.position))
            if dist <= self.perception_range and dist < closest_dist:
                closest_dist = dist
                # 修正：Cropオブジェクトを直接ターゲットに設定
                self.target_crop = crop

    def move(self, field: Any) -> Tuple[float, float]:
        """
        base.mdの境界条件に基づき座標を更新。
        """
        pos_array = np.array(self.position, dtype=float)
        
        # 修正：オブジェクトの保持有無で判定
        if self.target_crop is not None:
            # ターゲット方向へのベクトル計算
            direction = np.array(self.target_crop.position) - pos_array
            dist = np.linalg.norm(direction)
            if dist > 0:
                self.current_direction = direction / dist
            else:
                self.target_crop = None
        else:
            # ランダムなノイズを加えて前回の進行方向を維持
            noise = self._get_random_vector() * 0.2
            new_dir = self.current_direction + noise
            self.current_direction = new_dir / np.linalg.norm(new_dir)

        # 座標更新
        new_pos = pos_array + self.current_direction * self.movement_speed

        # 境界条件：フィールド端で跳ね返る (base.md 1.1: 横10, 縦20)
        if new_pos[0] < 0 or new_pos[0] > 10:
            self.current_direction[0] *= -1
            new_pos[0] = np.clip(new_pos[0], 0, 10)
        if new_pos[1] < 0 or new_pos[1] > 20:
            self.current_direction[1] *= -1
            new_pos[1] = np.clip(new_pos[1], 0, 20)

        self.position = (float(new_pos[0]), float(new_pos[1]))
        return self.position

    def eat(self, field: Any) -> None:
        """
        作物の量を減らし自身の空腹度を回復する。
        """
        # 現在位置にある作物を取得
        current_crop = field.get_crop_at(self.position[0], self.position[1])
        if current_crop:
            # 修正：ID属性に依存せず、オブジェクトをそのまま渡す
            field.consume_crop(current_crop)
            self.hunger_level = min(1.0, self.hunger_level + 0.3)
            self.target_crop = None

    def update_lifecycle(self, field: Any) -> None:
        """
        一連の行動更新（詳細設計4に基づくメインロジック）
        """
        self.update_state()

        # 索敵 (空腹度が閾値0.7以下かつターゲット未設定時)
        if self.hunger_level < 0.7 and self.target_crop is None:
            self.search_food(field)

        self.move(field)

        # 摂食判定
        current_crop = field.get_crop_at(self.position[0], self.position[1])
        if current_crop:
            self.eat(field)

    def get_ground_truth(self, step: int) -> List[Any]:
        """
        base.md 指定の正解データ形式でログを返す。
        形式: [step, animal_id, type, sex, age, x, y]
        """
        return [step, self.id, "Boar", "Male", "Adult", self.position[0], self.position[1]]