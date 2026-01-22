import numpy as np
from typing import Optional, TYPE_CHECKING

# 循環参照を避けつつ型ヒントを有効にするためのインポート
if TYPE_CHECKING:
    from field import Field, Crop
    from vermin import BaseAnimal

# 仮定される親クラス (base.md / boarlet_fig.md の設計に基づく)
from boar import Boar

class Boarlet(Boar):
    """
    子イノシシ（ウリ坊）を管理するクラス。
    親への追従、好奇心による徘徊、空腹度管理、捕食行動を実装する。
    """

    def __init__(
        self,
        id: int,
        position: tuple[float, float],
        speed: float,
        parent_id: Optional[int] = None,
        curiosity: float = 0.5,
        dependency_level: float = 3.0,
        energy: int = 100,
        speed_multiplier: float = 0.5
    ) -> None:
        """
        Boarletクラスの初期化
        """
        super().__init__(id, position, speed)
        self.parent_id: Optional[int] = parent_id
        self.curiosity: float = curiosity
        self.dependency_level: float = dependency_level
        self.energy: int = energy
        self.speed_multiplier: float = speed_multiplier
        self.is_alive: bool = True  # 提案事項に基づき追加

    def update_status(self) -> None:
        """
        自身の状態（空腹度、生存判定）を更新する。
        """
        if not self.is_alive:
            return

        # 1ステップ（10秒）ごとにエネルギーを消費
        self.energy -= 1
        
        # エネルギー枯渇時の生存判定
        if self.energy <= 0:
            self.energy = 0
            self.is_alive = False

    def move(self, field: 'Field') -> tuple[float, float]:
        """
        親の座標、作物の有無、フィールド境界に基づき移動先を計算・更新する。
        """
        if not self.is_alive:
            return self.position

        # 現在の速度計算（基本はspeed_multiplierを適用）
        current_speed = self.speed * self.speed_multiplier
        if self.energy < 20:
            current_speed *= 0.5

        target_vector = np.array([0.0, 0.0])
        parent_found = False

        # 1. 親個体の検索 (field.get_animal_list() を使用)
        if self.parent_id is not None:
            animals = field.get_animal_list()
            parent = next((a for a in animals if a.id == self.parent_id), None)
            
            if parent:
                parent_found = True
                parent_pos = np.array(parent.position)
                current_pos = np.array(self.position)
                distance = np.linalg.norm(parent_pos - current_pos)

                # 2. 親との距離による分岐
                if distance > self.dependency_level:
                    # 離れすぎている場合は追従
                    target_vector = np.array(self._follow_parent(parent.position))
                else:
                    # 近い場合は足元の作物を確認
                    crop = field.get_crop_at(self.position[0], self.position[1])
                    if crop:
                        # 作物があればその場に留まり捕食
                        self.consume_crop(crop)
                        return self.position
                    else:
                        # なければ好奇心移動
                        target_vector = np.array(self._wander())
        
        # 3. 親不在時、または親が近く作物がない時の徘徊
        if not parent_found:
            target_vector = np.array(self._wander())

        # 座標の計算 (x, y)
        new_x = self.position[0] + target_vector[0] * current_speed
        new_y = self.position[1] + target_vector[1] * current_speed

        # 4. フィールド境界条件（base.md: フィールド端で跳ね返る）
        # 横方向 (W=10)
        if new_x < 0 or new_x > 10:
            target_vector = (-target_vector[0], target_vector[1]) # 指示通り修正
            new_x = max(0, min(10, self.position[0] + target_vector[0] * current_speed))
        
        # 縦方向 (H=20)
        if new_y < 0 or new_y > 20:
            target_vector = (target_vector[0], -target_vector[1]) # 指示通り修正
            new_y = max(0, min(20, self.position[1] + target_vector[1] * current_speed))

        self.position = (float(new_x), float(new_y))
        return self.position

    def consume_crop(self, crop: 'Crop') -> None:
        """
        作物を捕食し、エネルギーを回復する
        """
        # 作物の耐久力を減らし、得られたエネルギーを回復
        energy_gain = crop.consume(amount=10)
        self.energy = min(100, self.energy + energy_gain)

    def _follow_parent(self, parent_pos: tuple[float, float]) -> tuple[float, float]:
        """
        親の座標へ向かう単位ベクトルを計算する
        """
        direction = np.array(parent_pos) - np.array(self.position)
        norm = np.linalg.norm(direction)
        if norm == 0:
            return (0.0, 0.0)
        unit_vector = direction / norm
        return (float(unit_vector[0]), float(unit_vector[1]))

    def _wander(self) -> tuple[float, float]:
        """
        好奇心(curiosity)に基づき、ランダムな移動ベクトルを生成する
        """
        random_vector = np.random.uniform(-1, 1, 2)
        random_vector *= self.curiosity
        norm = np.linalg.norm(random_vector)
        if norm == 0:
            return (0.0, 0.0)
        unit_vector = random_vector / norm
        return (float(unit_vector[0]), float(unit_vector[1]))