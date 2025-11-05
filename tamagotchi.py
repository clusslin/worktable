#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
電子雞遊戲 (Tamagotchi Game)
具備六大屬性：體質、力量、敏捷、智力、精神、運氣
"""

import random
import time
from datetime import datetime


class Tamagotchi:
    """電子雞類別"""

    def __init__(self, name):
        """
        初始化電子雞

        Args:
            name: 電子雞的名字
        """
        self.name = name
        self.birthday = datetime.now()

        # 六大屬性 (範圍: 0-100)
        self.constitution = 50  # 體質 - 影響生命值和耐力
        self.strength = 50      # 力量 - 影響攻擊力
        self.agility = 50       # 敏捷 - 影響速度和閃避
        self.intelligence = 50  # 智力 - 影響學習能力
        self.spirit = 50        # 精神 - 影響魔法和意志力
        self.luck = 50          # 運氣 - 影響各種隨機事件

        # 基本狀態
        self.hunger = 50        # 飢餓度 (0=飽足, 100=非常餓)
        self.happiness = 50     # 快樂度 (0-100)
        self.energy = 100       # 精力 (0-100)
        self.health = 100       # 健康度 (0-100)
        self.age = 0            # 年齡 (天)
        self.level = 1          # 等級
        self.experience = 0     # 經驗值

        self.is_alive = True

    def get_age_in_hours(self):
        """獲取年齡（小時）"""
        return (datetime.now() - self.birthday).total_seconds() / 3600

    def feed(self):
        """餵食電子雞"""
        if not self.is_alive:
            return "電子雞已經不在了... 😢"

        if self.hunger <= 10:
            return f"{self.name} 已經很飽了，不需要餵食！"

        # 降低飢餓度
        self.hunger = max(0, self.hunger - 30)

        # 增加體質（有機會）
        if random.random() < 0.3:
            self.constitution = min(100, self.constitution + 1)
            constitution_msg = " 體質 +1!"
        else:
            constitution_msg = ""

        # 稍微增加快樂度
        self.happiness = min(100, self.happiness + 5)

        self.experience += 5
        self._check_level_up()

        return f"餵食了 {self.name}！飢餓度降低。{constitution_msg}"

    def train_strength(self):
        """力量訓練"""
        if not self.is_alive:
            return "電子雞已經不在了... 😢"

        if self.energy < 20:
            return f"{self.name} 太累了，需要休息！"

        # 消耗精力
        self.energy -= 20
        self.hunger = min(100, self.hunger + 10)

        # 增加力量
        gain = random.randint(1, 3)
        self.strength = min(100, self.strength + gain)

        # 可能也增加體質
        if random.random() < 0.5:
            self.constitution = min(100, self.constitution + 1)

        self.experience += 10
        self._check_level_up()

        return f"{self.name} 進行了力量訓練！力量 +{gain}"

    def train_agility(self):
        """敏捷訓練"""
        if not self.is_alive:
            return "電子雞已經不在了... 😢"

        if self.energy < 20:
            return f"{self.name} 太累了，需要休息！"

        # 消耗精力
        self.energy -= 20
        self.hunger = min(100, self.hunger + 10)

        # 增加敏捷
        gain = random.randint(1, 3)
        self.agility = min(100, self.agility + gain)

        self.experience += 10
        self._check_level_up()

        return f"{self.name} 進行了敏捷訓練！敏捷 +{gain}"

    def study(self):
        """學習（智力訓練）"""
        if not self.is_alive:
            return "電子雞已經不在了... 😢"

        if self.energy < 15:
            return f"{self.name} 太累了，無法專心學習！"

        # 消耗精力
        self.energy -= 15

        # 增加智力
        gain = random.randint(1, 3)
        self.intelligence = min(100, self.intelligence + gain)

        # 智力高的電子雞學習效果更好
        bonus = self.intelligence // 25
        self.experience += 15 + bonus

        self._check_level_up()

        return f"{self.name} 認真學習了！智力 +{gain}"

    def meditate(self):
        """冥想（精神訓練）"""
        if not self.is_alive:
            return "電子雞已經不在了... 😢"

        if self.energy < 10:
            return f"{self.name} 太累了，無法集中精神！"

        # 消耗較少精力
        self.energy -= 10

        # 增加精神
        gain = random.randint(1, 3)
        self.spirit = min(100, self.spirit + gain)

        # 冥想也能恢復一些健康和快樂
        self.health = min(100, self.health + 5)
        self.happiness = min(100, self.happiness + 5)

        self.experience += 12
        self._check_level_up()

        return f"{self.name} 進行了冥想！精神 +{gain}"

    def play(self):
        """玩耍"""
        if not self.is_alive:
            return "電子雞已經不在了... 😢"

        if self.energy < 15:
            return f"{self.name} 太累了，沒力氣玩！"

        # 消耗精力
        self.energy -= 15
        self.hunger = min(100, self.hunger + 5)

        # 增加快樂度
        self.happiness = min(100, self.happiness + 20)

        # 玩耍時運氣可能會增加
        if random.random() < 0.2:
            self.luck = min(100, self.luck + 1)
            luck_msg = " 運氣 +1!"
        else:
            luck_msg = ""

        # 可能發現寶物（運氣影響）
        if random.randint(1, 100) <= self.luck:
            treasure = random.choice(["閃亮石頭", "四葉草", "幸運硬幣", "神秘寶珠"])
            treasure_msg = f" 發現了 {treasure}！運氣 +2"
            self.luck = min(100, self.luck + 2)
        else:
            treasure_msg = ""

        self.experience += 8
        self._check_level_up()

        return f"{self.name} 開心地玩耍！快樂度增加。{luck_msg}{treasure_msg}"

    def rest(self):
        """休息"""
        if not self.is_alive:
            return "電子雞已經不在了... 😢"

        # 恢復精力
        self.energy = min(100, self.energy + 40)

        # 恢復健康
        self.health = min(100, self.health + 10)

        # 增加飢餓度
        self.hunger = min(100, self.hunger + 15)

        return f"{self.name} 好好休息了一下，精力恢復了！"

    def _check_level_up(self):
        """檢查是否升級"""
        exp_needed = self.level * 100
        if self.experience >= exp_needed:
            self.level += 1
            self.experience = 0
            # 升級獎勵：所有屬性 +2
            self.constitution = min(100, self.constitution + 2)
            self.strength = min(100, self.strength + 2)
            self.agility = min(100, self.agility + 2)
            self.intelligence = min(100, self.intelligence + 2)
            self.spirit = min(100, self.spirit + 2)
            self.luck = min(100, self.luck + 2)
            return True
        return False

    def update_status(self):
        """更新狀態（時間流逝的影響）"""
        if not self.is_alive:
            return

        # 隨著時間，飢餓度增加
        self.hunger = min(100, self.hunger + 2)

        # 精力自然恢復（緩慢）
        if self.energy < 100:
            self.energy = min(100, self.energy + 1)

        # 如果太餓或太不快樂，健康度下降
        if self.hunger > 80:
            self.health = max(0, self.health - 5)
        if self.happiness < 20:
            self.health = max(0, self.health - 3)

        # 健康度為0時死亡
        if self.health <= 0:
            self.is_alive = False

    def get_status(self):
        """獲取當前狀態"""
        status = f"""
╔══════════════════════════════════════╗
║     {self.name} 的狀態
╚══════════════════════════════════════╝

【基本資訊】
  等級: {self.level}  |  經驗: {self.experience}/{self.level * 100}
  年齡: {self.get_age_in_hours():.1f} 小時

【六大屬性】
  🏋️  體質: {self._get_bar(self.constitution)} {self.constitution}/100
  💪 力量: {self._get_bar(self.strength)} {self.strength}/100
  ⚡ 敏捷: {self._get_bar(self.agility)} {self.agility}/100
  🧠 智力: {self._get_bar(self.intelligence)} {self.intelligence}/100
  ✨ 精神: {self._get_bar(self.spirit)} {self.spirit}/100
  🍀 運氣: {self._get_bar(self.luck)} {self.luck}/100

【當前狀態】
  ❤️  健康: {self._get_bar(self.health)} {self.health}/100
  😊 快樂: {self._get_bar(self.happiness)} {self.happiness}/100
  ⚡ 精力: {self._get_bar(self.energy)} {self.energy}/100
  🍖 飢餓: {self._get_bar(self.hunger)} {self.hunger}/100

【狀態】: {self._get_mood()}
"""
        return status

    def _get_bar(self, value):
        """生成進度條"""
        filled = int(value / 10)
        empty = 10 - filled
        return "█" * filled + "░" * empty

    def _get_mood(self):
        """獲取心情描述"""
        if not self.is_alive:
            return "💀 已死亡"

        if self.health < 30:
            return "🤒 病懨懨的"
        elif self.hunger > 70:
            return "😫 餓壞了"
        elif self.energy < 20:
            return "😴 筋疲力盡"
        elif self.happiness > 80:
            return "😄 非常開心"
        elif self.happiness < 30:
            return "😢 悶悶不樂"
        else:
            return "😊 狀態良好"


def main():
    """主程式"""
    print("╔══════════════════════════════════════╗")
    print("║      歡迎來到電子雞遊戲！            ║")
    print("╚══════════════════════════════════════╝")
    print()

    name = input("請為你的電子雞取個名字: ").strip()
    if not name:
        name = "小雞"

    pet = Tamagotchi(name)
    print(f"\n恭喜！{name} 誕生了！")

    while pet.is_alive:
        print("\n" + "="*40)
        print(pet.get_status())
        print("\n【操作選單】")
        print("1. 餵食")
        print("2. 力量訓練")
        print("3. 敏捷訓練")
        print("4. 學習 (智力)")
        print("5. 冥想 (精神)")
        print("6. 玩耍")
        print("7. 休息")
        print("8. 查看狀態")
        print("9. 離開遊戲")

        choice = input("\n請選擇操作 (1-9): ").strip()

        if choice == "1":
            print(pet.feed())
        elif choice == "2":
            print(pet.train_strength())
        elif choice == "3":
            print(pet.train_agility())
        elif choice == "4":
            print(pet.study())
        elif choice == "5":
            print(pet.meditate())
        elif choice == "6":
            print(pet.play())
        elif choice == "7":
            print(pet.rest())
        elif choice == "8":
            continue
        elif choice == "9":
            print(f"\n再見！記得常回來照顧 {name} 喔！")
            break
        else:
            print("無效的選擇，請重新輸入。")

        # 檢查升級
        if pet.level > 1 and pet.experience == 0:
            print(f"\n🎉 恭喜！{pet.name} 升級到 Lv.{pet.level}！所有屬性 +2！")

        # 更新狀態
        pet.update_status()

        if not pet.is_alive:
            print(f"\n😢 很遺憾，{pet.name} 因為健康度歸零而離開了...")
            print(f"   {pet.name} 活了 {pet.get_age_in_hours():.1f} 小時，達到了 Lv.{pet.level}")
            break


if __name__ == "__main__":
    main()
