import numpy as np
from typing import Tuple, List, Any

class Vermin:
    """
    害獣の共通属性と基本行動を定義する基底クラス。
    
    Attributes:
        animal_id (int): 個体識別ID
        position (tuple[float, float]): 現在座標 (x, y)
        direction (float): 移動方向 (ラジアン)
        weight (float): 体重 (kg)
        height (float): 体高 (m)
        walk_speed (float): 歩行速度 (m/step)
        run_speed (float): 走行速度 (m/step)
        hunger_level (float): 空腹度
        age (str): 年齢区分 (Adult/Young)
        state (str): 現在の行動状態 (IDLE/WALKING/RUNNING/EATING等)
        species_type (str): 種族識別用 (Boar/Deer等)
    """

    def __init__(
        self,
        animal_id: int,
        position: Tuple[float, float],
        direction: float,
        weight: float,
        height: float,
        walk_speed: float,
        run_speed: float,
        age: str,
        species_type: str = "Unknown"
    ) -> None:
        """Verminクラスのコンストラクタ。"""
        self.animal_id: int = animal_id
        self.position: Tuple[float, float] = position
        self.direction: float = direction
        self.weight: float = weight
        self.height: float = height
        self.walk_speed: float = walk_speed
        self.run_speed: float = run_speed
        self.hunger_level: float = 0.0
        self.age: str = age
        self.state: str = "IDLE"
        self.species_type: str = species_type

    def update(self, field: Any) -> None:
        """
        1ステップ内の全処理（思考・移動・食事）を統括する。
        
        Args:
            field (Field): シミュレーションフィールドのインスタンス
        """
        # 1. 空腹パラメータ加算
        self.hunger_level += 1.0

        # 2. Fieldから周辺の作物リストを取得
        crops_near = field.get_crops_near(self.position)

        # 3. 行動決定ロジック
        if crops_near and self.hunger_level > 5.0:
            # 作物があり、かつ空腹なら食事
            self.eat(field)
            self.state = "EATING"
        else:
            # 作物がない、あるいは満腹なら移動
            self.state = "WALKING"
            self.move()

    def move(self) -> Tuple[float, float]:
        """
        現在の速度と方向に基づき座標を更新する。
        
        Returns:
            Tuple[float, float]: 更新後の座標
        """
        speed = self.walk_speed if self.state == "WALKING" else self.run_speed
        if self.state == "IDLE" or self.state == "EATING":
            speed = 0.0

        dx = np.cos(self.direction) * speed
        dy = np.sin(self.direction) * speed

        new_x = self.position[0] + dx
        new_y = self.position[1] + dy
        self.position = (new_x, new_y)

        # 境界判定と跳ね返り処理
        self._check_boundary_collision()

        return self.position

    def _check_boundary_collision(self) -> None:
        """
        フィールド端（W:10, H:20）での接触判定と跳ね返り処理を行う。
        """
        x, y = self.position
        # base.md のフィールドサイズ設定 (W=10, H=20) に基づく
        width, height = 10.0, 20.0
        
        collision = False

        # X方向の判定
        if x < 0:
            x = -x
            self.direction = np.pi - self.direction
            collision = True
        elif x > width:
            x = 2 * width - x
            self.direction = np.pi - self.direction
            collision = True

        # Y方向の判定
        if y < 0:
            y = -y
            self.direction = -self.direction
            collision = True
        elif y > height:
            y = 2 * height - y
            self.direction = -self.direction
            collision = True

        if collision:
            self.position = (x, y)
            # 方向を [0, 2π] の範囲に正規化
            self.direction %= (2 * np.pi)

    def eat(self, field: Any) -> None:
        """
        座標上の作物を減らし、自身の空腹度を回復させる。
        
        Args:
            field (Field): フィールドオブジェクト
        """
        # 周辺の作物を取得し、最初の1つを消費する（簡易ロジック）
        crops = field.get_crops_near(self.position)
        if crops:
            crops[0].consume(2.0)  # 作物量を2.0減少
            self.hunger_level = max(0.0, self.hunger_level - 5.0)

    def stop(self) -> None:
        """速度を0にし、状態をIDLEにする。"""
        self.state = "IDLE"

    def fly(self) -> None:
        """飛行移動（障害物を無視した移動ロジック）。"""
        # 基底クラスでは単純な移動として実装（必要に応じて拡張）
        self.move()

    def get_ground_truth(self, step: int) -> List[Any]:
        """
        正解データのログ形式を返す。
        
        Args:
            step (int): 現在のシミュレーションステップ
            
        Returns:
            List: [step, animal_id, type, sex, age, x, y] 形式のリスト
        """
        # base.md の出力形式に基づき、sexは "N/A" 固定とする
        return [
            step,
            self.animal_id,
            self.species_type,
            "N/A",
            self.age,
            self.position[0],
            self.position[1]
        ]