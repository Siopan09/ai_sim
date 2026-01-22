import numpy as np
from typing import Tuple, Optional, List, TYPE_CHECKING

# 循環参照防止のための型チェック
if TYPE_CHECKING:
    from field import Field, Crop

class Vermin:
    """
    すべての動物の共通属性を定義する基底クラス。
    """
    def __init__(self, animal_id: int, position: Tuple[float, float], speed: float):
        self.id: int = animal_id
        self.position: Tuple[float, float] = position
        self.speed: float = speed

    def move(self, field: 'Field') -> Tuple[float, float]:
        """抽象メソッド：移動ロジックを実装する"""
        raise NotImplementedError("Subclasses must implement move()")

class Boar(Vermin):
    """
    イノシシ（Boar）の行動ロジックを実装するクラス。
    
    Attributes:
        hunger_level (float): 0.0（満腹）〜1.0（飢餓）の内部状態。
        search_radius (float): 作物を検知可能な半径 (m)。
        direction_angle (float): 現在の進行方向（ラジアン）。
        target_crop (Optional[Crop]): ターゲットとしている作物オブジェクト。
        is_panicked (bool): 逃走状態フラグ。
    """

    def __init__(
        self, 
        animal_id: int, 
        position: Tuple[float, float], 
        speed: float,
        search_radius: float = 5.0
    ):
        super().__init__(animal_id, position, speed)
        self.hunger_level: float = 0.0
        self.search_radius: float = search_radius
        self.direction_angle: float = np.random.uniform(0, 2 * np.pi)
        self.target_crop: Optional['Crop'] = None
        self.is_panicked: bool = False

    def move(self, field: 'Field') -> Tuple[float, float]:
        """
        フィールド状況に応じた移動を行い、更新後の座標を返す。
        
        Args:
            field (Field): シミュレーションフィールドのインスタンス。
            
        Returns:
            Tuple[float, float]: 更新後の座標 (x, y)。
        """
        # 1. 内部状態更新：ステップ毎の空腹度加算
        self.hunger_level = min(1.0, self.hunger_level + 0.05)

        # 移動ベクトルの初期化
        move_vector = np.array([0.0, 0.0])

        # 2. 行動モード判定
        if self.is_panicked:
            # パニック状態：フィールド端（安全圏）を目指すベクトルを生成
            # 中心から外側へ向かう簡易的な逃走ロジック
            center = np.array([field.width / 2, field.height / 2])
            current_pos = np.array(self.position)
            escape_vec = current_pos - center
            norm = np.linalg.norm(escape_vec)
            move_vector = escape_vec / norm if norm > 0 else np.array([1.0, 0.0])
        
        else:
            # 通常状態：ターゲット探索または追跡
            if self.target_crop is None or self.target_crop.amount <= 0:
                self.target_crop = self._find_nearest_crop(field)

            if self.target_crop and self.hunger_level > 0.2:
                # ターゲットへの最短経路ベクトル
                target_pos = np.array(self.target_crop.position)
                current_pos = np.array(self.position)
                direction_vec = target_pos - current_pos
                dist = np.linalg.norm(direction_vec)
                if dist > 0:
                    move_vector = direction_vec / dist
                    # 進行方向アングルの更新（直進性の維持用）
                    self.direction_angle = np.arctan2(move_vector[1], move_vector[0])
            else:
                # ターゲット不在または満腹時：direction_angle に基づく直進
                move_vector = np.array([
                    np.cos(self.direction_angle),
                    np.sin(self.direction_angle)
                ])

        # 3. 座標計算 (new_position = current_position + vector * speed)
        new_pos_array = np.array(self.position) + (move_vector * self.speed)
        
        # 4. 境界処理（跳ね返り）
        self.position = self._apply_boundary_condition(new_pos_array, field)
        
        return self.position

    def eat(self, crop: 'Crop') -> None:
        """
        指定した作物を捕食し、空腹度を回復させる。
        
        Args:
            crop (Crop): 捕食対象の作物オブジェクト。
        """
        eat_amount = min(crop.amount, 0.3)
        crop.amount -= eat_amount
        self.hunger_level = max(0.0, self.hunger_level - eat_amount * 2)
        if crop.amount <= 0:
            self.target_crop = None

    def _find_nearest_crop(self, field: 'Field') -> Optional['Crop']:
        """
        search_radius内にある最も近い作物を探索する。
        """
        nearest_crop = None
        min_dist = self.search_radius
        current_pos = np.array(self.position)

        for crop in field.crops:
            dist = np.linalg.norm(current_pos - np.array(crop.position))
            if dist < min_dist:
                min_dist = dist
                nearest_crop = crop
        
        return nearest_crop

    def _apply_boundary_condition(self, new_pos: np.ndarray, field: 'Field') -> Tuple[float, float]:
        """
        フィールド境界（W:10, H:20）での跳ね返り処理を適用する。
        """
        x, y = new_pos
        
        # X方向の判定
        if x < 0:
            x = abs(x)
            self.direction_angle = np.pi - self.direction_angle
        elif x > field.width:
            x = 2 * field.width - x
            self.direction_angle = np.pi - self.direction_angle
            
        # Y方向の判定
        if y < 0:
            y = abs(y)
            self.direction_angle = -self.direction_angle
        elif y > field.height:
            y = 2 * field.height - y
            self.direction_angle = -self.direction_angle
            
        return (float(x), float(y))

    def draw(self) -> None:
        """
        自身の現在地を画面上に描画する（デバッグ・可視化用想定）。
        """
        print(f"Boar[{self.id}] at {self.position} (Hunger: {self.hunger_level:.2f})")