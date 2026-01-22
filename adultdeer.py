import numpy as np
import random
from typing import Tuple, List, Optional

# 指定に基づきインポート文を修正
from deer import Deer

class Adultdeer(Deer):
    """
    成獣シカクラス。
    成獣特有の移動アルゴリズム（餌の探索・境界反射）、空腹度管理、
    および雌個体による繁殖機能を担います。
    """

    def __init__(
        self,
        id: int,
        position: Tuple[float, float],
        speed: float,
        gender: str,
        detection_range: float = 5.0
    ):
        """
        Adultdeerの初期化。

        Args:
            id (int): 個体識別ID
            position (tuple[float, float]): 初期座標 (x, y)
            speed (float): 1ステップあたりの移動距離
            gender (str): 性別 ("male" または "female")
            detection_range (float): 作物の検知可能範囲（メートル）
        """
        super().__init__(id, position, speed)
        self.gender: str = gender
        self.detection_range: float = detection_range
        self.hunger_level: float = 0.0  # 0.0（満腹）～1.0（餓死）
        self.is_pregnant: bool = False  # 妊娠・繁殖可能フラグ
        self.eat_count: int = 0  # 繁殖トリガー用の累積摂食回数
        
        # 移動方向の初期化（単位ベクトル）
        angle = random.uniform(0, 2 * np.pi)
        self._direction = np.array([np.cos(angle), np.sin(angle)])

    def update_state(self, field: 'Field') -> None:
        """
        ステップ毎の空腹度更新と状態管理を行います。
        1ステップ（10秒）経過による空腹度の加算（仕様上は簡易的に一定値加算）を想定。

        Args:
            field (Field): シミュレーションフィールドオブジェクト
        """
        # ステップ経過による空腹度の増加
        self.hunger_level = min(1.0, self.hunger_level + 0.1)
        
        # 繁殖条件の更新（雌かつ作物を2回以上摂取）
        if self.gender == "female" and self.eat_count >= 2:
            self.is_pregnant = True

    def move(self, field: 'Field') -> Tuple[float, float]:
        """
        視界内の作物を目指す、またはランダムな揺らぎを持って移動します。
        フィールド境界（10m x 20m）での跳ね返り処理を含みます。

        Args:
            field (Field): フィールド情報（境界、作物配置）を持つオブジェクト

        Returns:
            Tuple[float, float]: 更新後の(x, y)座標
        """
        # 1. 周囲の作物をスキャン（detection_range内）
        target_crop = field.check_crop(self.position, self.detection_range)
        
        if target_crop:
            # 2. 作物がある場合：ターゲットへの方向ベクトルを算出
            target_pos = np.array(target_crop.position)
            current_pos = np.array(self.position)
            diff = target_pos - current_pos
            dist = np.linalg.norm(diff)
            if dist > 0:
                self._direction = diff / dist
        else:
            # 3. 作物がない場合：±15度のランダムな揺らぎを加算して直進
            angle_jitter = np.radians(random.uniform(-15, 15))
            c, s = np.cos(angle_jitter), np.sin(angle_jitter)
            rotation_matrix = np.array([[c, -s], [s, c]])
            self._direction = np.dot(rotation_matrix, self._direction)
            self._direction /= np.linalg.norm(self._direction)

        # 4. 仮の次座標を算出（speedを乗算）
        new_pos = np.array(self.position) + self._direction * self.speed
        
        # 5. フィールド境界（W:10, H:20）での跳ね返り判定と処理
        # X方向 (0~10)
        if new_pos[0] < 0:
            new_pos[0] = -new_pos[0]
            self._direction[0] *= -1
        elif new_pos[0] > 10:
            new_pos[0] = 20 - new_pos[0]
            self._direction[0] *= -1
            
        # Y方向 (0~20)
        if new_pos[1] < 0:
            new_pos[1] = -new_pos[1]
            self._direction[1] *= -1
        elif new_pos[1] > 20:
            new_pos[1] = 40 - new_pos[1]
            self._direction[1] *= -1

        # 座標を確定して更新
        self.position = (float(new_pos[0]), float(new_pos[1]))
        return self.position

    def eat(self, field: 'Field') -> None:
        """
        現在地の作物を消費し、自身の空腹度を回復します。

        Args:
            field (Field): 作物オブジェクトにアクセスするためのフィールド
        """
        crop = field.get_crop_at(self.position)
        if crop:
            # フィールド資源の減算と自身の状態更新
            crop.consume(0.5)
            self.hunger_level = max(0.0, self.hunger_level - 0.5)
            self.eat_count += 1

    def reproduce(self) -> Optional['Fawn']:
        """
        条件（雌かつ十分な摂食量）を満たした場合、Fawnインスタンスを生成します。

        Returns:
            Optional[Fawn]: 生成された子シカ、条件を満たさない場合はNone
        """
        if self.is_pregnant:
            # 循環参照を避けるための遅延インポート
            from fawn import Fawn
            self.is_pregnant = False
            self.eat_count = 0  # 繁殖フラグのリセット
            return Fawn(parent_id=self.id, position=self.position)
        return None