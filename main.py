import random
import numpy as np
import csv
import os  # フォルダ作成用
from collections import Counter
from field import Field, Crop
from sensor import Sensor
from adultboar import Adultboar
from adultdeer import Adultdeer
from boarlet import Boarlet
from fawn import Fawn

def main():
    # --- 設定 ---
    FIELD_WIDTH, FIELD_HEIGHT = 10.0, 20.0
    NUM_STEPS = 1000 
    LOG_DIR = "animal_logs" # ログ保存用フォルダ
    if not os.path.exists(LOG_DIR):
        os.makedirs(LOG_DIR)
    
    field = Field(width=FIELD_WIDTH, height=FIELD_HEIGHT)
    
    # 作物配置
    for x in range(int(FIELD_WIDTH)):
        for y in range(int(FIELD_HEIGHT)):
            if random.random() < 0.4:
                field.add_crop((x, y), Crop(quantity=100.0))
    
    # --- 動物の完全ランダム生成 ---
    animals = []
    total_animal_count = random.randint(5, 12)
    species_options = [Adultboar, Adultdeer, Boarlet, Fawn]

    for i in range(total_animal_count):
        animal_class = random.choice(species_options)
        a_id = 1000 + i
        start_x = random.uniform(0, FIELD_WIDTH)
        start_y = random.uniform(0, FIELD_HEIGHT)
        random_speed = random.uniform(0.2, 0.8)
        
        # インスタンス生成
        if animal_class == Adultboar:
            new_animal = Adultboar(id=a_id, position=(start_x, start_y), movement_speed=random_speed)
        elif animal_class == Boarlet:
            new_animal = Boarlet(id=a_id, position=(start_x, start_y), speed=random_speed, parent_id=a_id-1)
        elif animal_class == Adultdeer:
            new_animal = Adultdeer(id=a_id, position=(start_x, start_y), speed=random_speed, gender=random.choice(["male", "female"]))
        else:
            new_animal = Fawn(id=a_id, position=(start_x, start_y), speed=random_speed, parent_id=a_id-1)
        
        # 属性補完
        new_animal.animal_id = a_id
        if hasattr(new_animal, 'detection_range'): new_animal.detection_range = 30.0
        if hasattr(new_animal, 'energy'): new_animal.energy = 10000
        
        animals.append(new_animal)

    field.animals = animals

    # --- 個体別ログの準備 ---
    # 各個体専用のデータリストを辞書形式で保持
    individual_logs = {a.animal_id: [] for a in animals}

    print(f"個体別ログを作成中... (合計 {len(animals)} 頭)")

    # --- メインループ ---
    for step in range(1, NUM_STEPS + 1):
        for animal in animals:
            before_damage = field.damage_level
            
            # 行動
            if hasattr(animal, 'update_lifecycle'): animal.update_lifecycle(field)
            elif hasattr(animal, 'move'): animal.move(field)
            field.apply_trample(animal.position)

            # 摂食補完
            if "deer" in animal.__class__.__name__.lower():
                target_crop = field.get_crop_at(animal.position[0], animal.position[1])
                if target_crop: field.consume_crop(target_crop)
            
            # このステップでこの個体が与えた被害
            damage_caused = field.damage_level - before_damage
            
            # 個体別リストに記録
            individual_logs[animal.animal_id].append([
                step,
                animal.__class__.__name__,
                round(animal.position[0], 3),
                round(animal.position[1], 3),
                round(damage_caused, 1)
            ])

    # --- CSVファイルへの書き出し（個体別） ---
    for animal in animals:
        species = animal.__class__.__name__
        filename = f"{LOG_DIR}/{species}_{animal.animal_id}.csv"
        
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Step", "Species", "X", "Y", "Damage_Caused"])
            writer.writerows(individual_logs[animal.animal_id])

    # --- 全体サマリーも作成 ---
    with open(f"{LOG_DIR}/_summary.txt", "w", encoding="utf-8") as f:
        counts = Counter([a.__class__.__name__ for a in animals])
        f.write("Simulation Summary\n")
        f.write("==================\n")
        for s, c in counts.items():
            f.write(f"{s}: {c} heads\n")
        f.write(f"Total Damage: {round(field.damage_level, 1)}\n")

    print(f"\n完了！ '{LOG_DIR}' フォルダ内に全個体のログを保存しました。")

if __name__ == "__main__":
    main()