import numpy as np
from typing import Tuple, Dict, Set, Any, List

class Crop:
    def __init__(self, quantity: float, health: float = 1.0, position: Tuple[float, float] = (0, 0)):
        self.quantity = quantity
        self.health = health
        self.position = position

    def consume(self, amount: float) -> float:
        actual_amount = min(self.quantity, amount)
        self.quantity -= actual_amount
        return actual_amount

    def damage(self, amount: float) -> None:
        self.health = max(0.0, self.health - amount)

class Field:
    def __init__(self, width: float, height: float, grid_size: float = 1.0):
        self.width = width
        self.height = height
        self.grid_size = grid_size
        self.crops: Dict[Tuple[int, int], Crop] = {}
        self.damage_level = 0.0
        self.damaged_area: Set[Tuple[int, int]] = set()
        self.initial_total_crop_value = 0.0
        self.animals = [] # main.pyからセットされる

    def _pos_to_grid(self, pos: Tuple[float, float]) -> Tuple[int, int]:
        return (int(pos[0] // self.grid_size), int(pos[1] // self.grid_size))

    def add_crop(self, grid_pos: Tuple[int, int], crop: Crop) -> None:
        real_x = grid_pos[0] * self.grid_size + self.grid_size/2
        real_y = grid_pos[1] * self.grid_size + self.grid_size/2
        crop.position = (real_x, real_y)
        self.crops[grid_pos] = crop
        self.initial_total_crop_value += crop.quantity

    def get_animal_list(self):
        return self.animals

    def get_crops(self):
        return list(self.crops.values())

    def get_crop_at(self, x: float, y: float):
        grid_pos = self._pos_to_grid((x, y))
        return self.crops.get(grid_pos, None)

    def check_crop(self, position: Tuple[float, float], radius: float):
        current_pos = np.array(position)
        for crop in self.crops.values():
            dist = np.linalg.norm(current_pos - np.array(crop.position))
            if dist <= radius: return crop
        return None

    def consume_crop(self, target: Any) -> float:
        amount = 10.0
        if isinstance(target, (int, float)):
            self.damage_level += target
            return target
        if hasattr(target, 'position'):
            grid_pos = self._pos_to_grid(target.position)
            if grid_pos in self.crops:
                actual = self.crops[grid_pos].consume(amount)
                self.damage_level += actual
                if self.crops[grid_pos].quantity <= 0:
                    del self.crops[grid_pos]
                return actual
        return 0.0

    def apply_trample(self, position: Tuple[float, float]) -> None:
        grid_pos = self._pos_to_grid(position)
        if 0 <= grid_pos[0] < self.width/self.grid_size and 0 <= grid_pos[1] < self.height/self.grid_size:
            self.damaged_area.add(grid_pos)
            if grid_pos in self.crops:
                self.crops[grid_pos].damage(0.1)

    def get_damage_summary(self) -> Dict[str, Any]:
        damage_rate = (self.damage_level / self.initial_total_crop_value) if self.initial_total_crop_value > 0 else 0
        return {
            "damage_level": self.damage_level,
            "damage_rate": damage_rate,
            "remaining_crops_count": len(self.crops)
        }