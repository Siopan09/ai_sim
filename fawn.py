import numpy as np
from typing import TYPE_CHECKING

# 循環参照を避けるための型ヒント用インポート
if TYPE_CHECKING:
    from field import Field
    from vermin import Vermin

class Fawn:
    """
    子鹿クラス (Fawn)
    
    継承構造: Vermin -> Deer -> Fawn
    子鹿特有の行動（親への追従、成長、空腹管理）を実装。
    """

    def __init__(
        self,
        id: int,
        position: tuple[float, float],
        speed: float,
        parent_id: int | None = None,
        growth_rate: float = 0.0,
        hunger: float = 0.0,
        fear_level: float = 0.2,
        energy: float = 100.0
    ):
        """
        子鹿の属性を初期化します。
        """
        self.id = id
        self.position = np.array(position, dtype=float)
        self.speed = speed
        self.parent_id = parent_id
        self.growth_rate = growth_rate
        self.hunger = hunger
        self.fear_level = fear_level
        self.energy = energy
        self.is_panicked = False  # アーキテクト提案フラグ

    def update_status(self) -> None:
        """
        1ステップ(10秒)経過に伴う内部状態（成長度、空腹度、体力）の更新。
        """
        STEP_TIME = 10.0  # base.md の定義
        self.growth_rate += 0.001 * STEP_TIME
        self.hunger += 0.05 * STEP_TIME
        self.energy -= 0.01 * STEP_TIME
        
        self.hunger = min(self.hunger, 100.0)
        self.energy = max(self.energy, 0.0)

    def move(self, field: 'Field') -> tuple[float, float]:
        """
        親の追従または作物の探索に基づく座標更新。
        
        Args:
            field (Field): フィールド情報
            
        Returns:
            tuple[float, float]: 更新後の新座標 (x, y)
        """
        target_vector = np.array([0.0, 0.0])
        hunger_threshold = 50.0  
        safe_distance = 2.0      

        # 1. 親個体の検索 (修正箇所: get_animal_list() メソッドを使用)
        parent = None
        if self.parent_id is not None:
            parent = next((v for v in field.get_animal_list() if v.id == self.parent_id), None)

        # 2. 優先順位の判定とベクトルの生成
        if self.hunger > hunger_threshold or parent is None:
            # 索餌優先
            closest_crop = field.get_closest_crop(tuple(self.position))
            if closest_crop:
                target_vector = np.array(closest_crop.position) - self.position
            else:
                target_vector = np.random.uniform(-1, 1, 2)
        else:
            # 追従優先
            parent_pos = np.array(parent.position)
            dist_to_parent = np.linalg.norm(parent_pos - self.position)
            if dist_to_parent > safe_distance:
                target_vector = parent_pos - self.position

        # 3. 座標更新 (1ステップ=10秒)
        if np.linalg.norm(target_vector) > 0:
            unit_vector = target_vector / np.linalg.norm(target_vector)
            move_step = unit_vector * self.speed * 10.0
            self.position += move_step

        # 4. フィールド境界条件（跳ね返り/クリッピング）
        self.position[0] = np.clip(self.position[0], 0, 10) # Field W=10
        self.position[1] = np.clip(self.position[1], 0, 20) # Field H=20

        return (float(self.position[0]), float(self.position[1]))

    def eat(self, field: 'Field') -> None:
        """
        座標付近の作物を消費し、空腹度を回復。
        """
        crop = field.get_crop_at(tuple(self.position))
        if crop and crop.amount > 0:
            eat_amount = min(crop.amount, 10.0)
            crop.amount -= eat_amount
            self.hunger = max(self.hunger - (eat_amount * 2.0), 0.0)

    def draw(self) -> None:
        """
        描画処理。
        """
        pass