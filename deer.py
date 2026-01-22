import numpy as np
import random
from typing import Tuple, List

# 前提：Vermin基底クラス（base.mdの設計に基づく）
class Vermin:
    """すべての動物の共通属性とメソッドを定義する基底クラス。"""
    def __init__(self, animal_id: int, position: Tuple[float, float], speed: float):
        self.id: int = animal_id
        self.position: Tuple[float, float] = position
        self.speed: float = speed

    def move(self, field) -> Tuple[float, float]:
        """サブクラスでオーバーライドされる移動メソッド。"""
        raise NotImplementedError("Subclasses must implement move()")

class Deer(Vermin):
    """
    畑（Field）内におけるシカ固有の移動ロジックや行動を管理するクラス。
    """

    def __init__(
        self,
        animal_id: int,
        position: Tuple[float, float],
        speed: float,
        direction: float = 0.0,
        hunger_level: int = 50,
        jump_power: float = 1.0,
        herd_id: int = 0
    ):
        """
        Deerクラスの初期化。

        Args:
            animal_id (int): 個体識別ID
            position (tuple[float, float]): 初期座標 (x, y)
            speed (float): 1ステップあたりの移動距離
            direction (float): 現在の進行方向（ラジアン）
            hunger_level (int): 空腹度 (0-100)
            jump_power (float): 障害物を無視できる能力値
            herd_id (int): 群れを識別するID
        """
        super().__init__(animal_id, position, speed)
        self.direction: float = direction
        self.hunger_level: int = hunger_level
        self.is_alert: bool = False
        self.jump_power: float = jump_power
        self.herd_id: int = herd_id
        
        # アルゴリズム用定数
        self._hunger_threshold: int = 70  # 空腹状態とみなす閾値

    def sense_danger(self, sensors: List) -> None:
        """
        センサーの検知状態を確認し、警戒フラグ(is_alert)を更新する。

        Args:
            sensors (list): 検知判定を行うセンサーオブジェクトのリスト
        """
        # 設計書シーケンス図に基づき、センサーのアクティブ状態を確認
        for sensor in sensors:
            if hasattr(sensor, 'is_active') and sensor.is_active:
                self.is_alert = True
                return
        
        self.is_alert = False

    def move(self, field) -> Tuple[float, float]:
        """
        自身の状態（警戒、空腹）に基づき移動ベクトルを決定し、新座標を計算する。

        Args:
            field: フィールド情報を持つオブジェクト（width, height, cropsを保持）

        Returns:
            tuple[float, float]: 更新後の (x, y) 座標
        """
        # 1. ベクトルの決定
        if self.is_alert:
            # 警戒状態：ランダムかつ高速な逃避（通常の1.5倍速と定義）
            self.direction = random.uniform(0, 2 * np.pi)
            current_speed = self.speed * 1.5
        elif self.hunger_level > self._hunger_threshold:
            # 空腹：最短作物への追従
            nearest_crop_pos = field.get_nearest_crop(self.position)
            if nearest_crop_pos:
                target_x, target_y = nearest_crop_pos
                self.direction = np.arctan2(target_y - self.position[1], target_x - self.position[0])
            current_speed = self.speed
        else:
            # 通常：ジグザグ移動（現在の方向にランダムな微変化を加える）
            self.direction += random.uniform(-np.pi / 4, np.pi / 4)
            current_speed = self.speed

        # 2. 暫定新座標の計算
        new_x = self.position[0] + current_speed * np.cos(self.direction)
        new_y = self.position[1] + current_speed * np.sin(self.direction)

        # 3. 境界チェックと鏡面反射
        new_x, new_y = self._check_boundary(new_x, new_y, field.width, field.height)

        # 4. 座標更新
        self.position = (new_x, new_y)
        return self.position

    def eat(self, field) -> None:
        """
        フィールド内の作物を消費し、空腹度を回復させる。

        Args:
            field: フィールドオブジェクト
        """
        # 簡易的な実装：一回の捕食で空腹度を30回復（0以下にはならない）
        consume_amount = 10
        field.consume_crop(consume_amount)
        self.hunger_level = max(0, self.hunger_level - 30)

    def _check_boundary(self, x: float, y: float, width: float, height: float) -> Tuple[float, float]:
        """
        フィールド端に達した場合の鏡面反射計算。

        Args:
            x (float): 計算上の次ステップx座標
            y (float): 計算上の次ステップy座標
            width (float): フィールドの横幅
            height (float): フィールドの縦幅

        Returns:
            tuple[float, float]: 反射を考慮した確定座標
        """
        # X方向の反射
        if x < 0:
            x = abs(x)
            self.direction = np.pi - self.direction
        elif x > width:
            x = 2 * width - x
            self.direction = np.pi - self.direction

        # Y方向の反射
        if y < 0:
            y = abs(y)
            self.direction = -self.direction
        elif y > height:
            y = 2 * height - y
            self.direction = -self.direction

        return x, y