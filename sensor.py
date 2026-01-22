import numpy as np
from typing import Any

class Sensor:
    """
    害獣の動きを検知し、設置座標から一定範囲内に動物が侵入したかを判定するセンサー。
    LPWA通信を模したステータス管理や電池残量の管理を行う。
    """

    def __init__(
        self,
        sensor_id: int,
        position: tuple[float, float],
        radius: float = 5.0,
        battery: float = 100.0,
        battery_consumption_per_step: float = 0.1
    ) -> None:
        """
        Sensorクラスのコンストラクタ。

        Args:
            sensor_id (int): センサーを一意に識別するためのID。
            position (tuple[float, float]): センサーの設置座標 (x, y)。
            radius (float): 動物を検知可能な半径（メートル）。
            battery (float): 初期電池残量（0.0〜100.0）。
            battery_consumption_per_step (float): 1ステップあたりの電力消費量。
        """
        self.sensor_id: int = sensor_id
        self.position: np.ndarray = np.array(position, dtype=float)
        self.radius: float = radius
        self.battery: float = battery
        self.battery_consumption_per_step: float = battery_consumption_per_step
        self.is_active: bool = True if battery > 0 else False

    def _consume_battery(self) -> None:
        """
        ステップ実行ごとに内部で電池を消費し、is_activeを更新する。
        """
        if self.battery > 0:
            self.battery -= self.battery_consumption_per_step
            if self.battery <= 0:
                self.battery = 0.0
                self.is_active = False

    def detect(self, animal_list: list[Any]) -> list[int]:
        """
        範囲内の動物のIDリストを返す。

        Args:
            animal_list (list[Vermin]): 判定対象となる動物オブジェクトのリスト。

        Returns:
            list[int]: 検知範囲内に存在する動物のIDリスト。
        """
        # 電池消費（シーケンス図およびフローチャートの実行サイクルに基づく）
        self._consume_battery()

        # 非稼働時は空リストを返却
        if not self.is_active:
            return []

        detected_ids: list[int] = []

        for animal in animal_list:
            # animal.position (tuple[float, float]) との距離を算出
            animal_pos = np.array(animal.get_position())
            distance = np.linalg.norm(self.position - animal_pos)

            # 算出距離がradius以下であればIDを追加
            if distance <= self.radius:
                detected_ids.append(animal.animal_id)

        return detected_ids

    def get_status(self) -> dict[str, Any]:
        """
        ログ出力用の現在ステータス（ID、稼働状況、電池残量）を取得する。

        Returns:
            dict: センサーの現在の状態。
        """
        return {
            "sensor_id": self.sensor_id,
            "is_active": int(self.is_active),
            "battery": self.battery,
            "position": tuple(self.position)
        }

    def power_on_off(self, state: bool) -> None:
        """
        外部からセンサーをリモート操作して稼働状態を変更する。
        ただし、電池残量がない場合は強制的にFalseとなる。
        """
        if self.battery > 0:
            self.is_active = state
        else:
            self.is_active = False