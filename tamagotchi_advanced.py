#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
電子雞遊戲 - 進階版 (Tamagotchi Game - Advanced)
具備六大屬性、裝備系統、戰鬥系統、探索世界、轉生系統
"""

import random
import time
from datetime import datetime
from equipment import (
    EquipmentInventory, Weapon, Armor, WeaponType, ArmorType,
    generate_random_weapon, generate_random_armor, EquipmentQuality
)
from combat import CombatSystem, generate_monster
from exploration import World, ExplorationSystem
from online_battle import OnlineBattleClient


class Tamagotchi:
    """電子雞類別 - 進階版"""

    def __init__(self, name):
        """初始化電子雞"""
        self.name = name
        self.birthday = datetime.now()

        # 六大屬性 (範圍: 0-100)
        self.constitution = 50  # 體質
        self.strength = 50      # 力量
        self.agility = 50       # 敏捷
        self.intelligence = 50  # 智力
        self.spirit = 50        # 精神
        self.luck = 50          # 運氣

        # 基本狀態
        self.hunger = 50
        self.happiness = 50
        self.energy = 100
        self.health = 100

        # 等級系統 (1-99)
        self.level = 1
        self.experience = 0
        self.rebirth = 0  # 轉生階數 (0-10)

        # 戰鬥相關
        self.max_hp = 100
        self.current_hp = 100

        # 裝備系統
        self.equipment = EquipmentInventory()

        # 初始裝備
        self._give_starter_equipment()

        self.is_alive = True

    def _give_starter_equipment(self):
        """給予初始裝備"""
        starter_weapon = Weapon(WeaponType.ONE_HAND_SWORD, level=1, quality=EquipmentQuality.COMMON)
        starter_armor = Armor(ArmorType.ARMOR, level=1, quality=EquipmentQuality.COMMON)

        self.equipment.equip_weapon(starter_weapon)
        self.equipment.equip_armor(starter_armor)

    def get_effective_attribute(self, attr_name):
        """獲取有效屬性值（包含裝備加成）"""
        base_value = getattr(self, attr_name, 0)
        equipment_bonus = self.equipment.get_total_bonus_attributes().get(attr_name, 0)
        return base_value + equipment_bonus

    def calculate_max_hp(self):
        """計算最大HP"""
        base_hp = 100
        constitution = self.get_effective_attribute('constitution')
        level_bonus = self.level * 10
        rebirth_bonus = self.rebirth * 50

        self.max_hp = int(base_hp + constitution * 2 + level_bonus + rebirth_bonus)

    def take_damage(self, damage):
        """承受傷害"""
        self.current_hp = max(0, self.current_hp - damage)
        if self.current_hp == 0:
            self.is_alive = False

    def heal(self, amount):
        """治療"""
        self.current_hp = min(self.max_hp, self.current_hp + amount)
        if self.current_hp > 0:
            self.is_alive = True

    def gain_experience(self, exp):
        """獲得經驗值"""
        self.experience += exp

        # 檢查升級
        leveled_up = False
        while self.experience >= self.get_exp_for_next_level() and self.level < 99:
            self.experience -= self.get_exp_for_next_level()
            self._level_up()
            leveled_up = True

        return leveled_up

    def get_exp_for_next_level(self):
        """獲取升級所需經驗值"""
        # 等級越高需要的經驗越多
        if self.level < 10:
            return 100 * self.level
        elif self.level < 30:
            return 150 * self.level
        elif self.level < 60:
            return 200 * self.level
        else:
            return 300 * self.level

    def _level_up(self):
        """升級"""
        self.level += 1

        # 升級獎勵：所有屬性 +1~3
        attributes = ['constitution', 'strength', 'agility', 'intelligence', 'spirit', 'luck']
        for attr in attributes:
            bonus = random.randint(1, 3)
            current = getattr(self, attr)
            setattr(self, attr, min(100, current + bonus))

        # 恢復HP和精力
        self.calculate_max_hp()
        self.current_hp = self.max_hp
        self.energy = 100

        print(f"\n🎉 升級了！{self.name} 達到 Lv.{self.level}！")
        print(f"   所有屬性獲得提升！HP完全恢復！")

    def can_rebirth(self):
        """是否可以轉生"""
        return self.level >= 99 and self.rebirth < 10

    def rebirth_reset(self):
        """轉生"""
        if not self.can_rebirth():
            return False

        self.rebirth += 1
        self.level = 1
        self.experience = 0

        # 屬性保留50%，並獲得轉生加成
        for attr in ['constitution', 'strength', 'agility', 'intelligence', 'spirit', 'luck']:
            current = getattr(self, attr)
            new_value = min(100, int(current * 0.5) + self.rebirth * 5)
            setattr(self, attr, new_value)

        # 重置HP
        self.calculate_max_hp()
        self.current_hp = self.max_hp
        self.energy = 100
        self.is_alive = True

        print(f"\n✨ 轉生成功！{self.name} 進入第 {self.rebirth} 階轉生！")
        print(f"   等級重置為1，屬性獲得轉生加成！")

        return True

    # 基本訓練功能
    def feed(self):
        """餵食"""
        if self.hunger <= 10:
            return f"{self.name} 已經很飽了！"

        self.hunger = max(0, self.hunger - 30)
        self.happiness = min(100, self.happiness + 5)

        if random.random() < 0.3:
            self.constitution = min(100, self.constitution + 1)
            return f"餵食了 {self.name}！體質 +1!"

        return f"餵食了 {self.name}！"

    def rest(self):
        """休息"""
        self.energy = min(100, self.energy + 40)
        self.current_hp = min(self.max_hp, self.current_hp + 30)
        self.hunger = min(100, self.hunger + 15)
        return f"{self.name} 休息了一下，精力和HP恢復了！"

    def train_strength(self):
        """力量訓練"""
        if self.energy < 20:
            return f"{self.name} 太累了！"

        self.energy -= 20
        self.hunger = min(100, self.hunger + 10)

        gain = random.randint(1, 3)
        self.strength = min(100, self.strength + gain)

        self.gain_experience(10)

        return f"力量訓練！力量 +{gain}"

    def train_agility(self):
        """敏捷訓練"""
        if self.energy < 20:
            return f"{self.name} 太累了！"

        self.energy -= 20
        self.hunger = min(100, self.hunger + 10)

        gain = random.randint(1, 3)
        self.agility = min(100, self.agility + gain)

        self.gain_experience(10)

        return f"敏捷訓練！敏捷 +{gain}"

    def study(self):
        """學習"""
        if self.energy < 15:
            return f"{self.name} 太累了！"

        self.energy -= 15

        gain = random.randint(1, 3)
        self.intelligence = min(100, self.intelligence + gain)

        bonus_exp = self.intelligence // 25
        self.gain_experience(15 + bonus_exp)

        return f"認真學習！智力 +{gain}"

    def meditate(self):
        """冥想"""
        if self.energy < 10:
            return f"{self.name} 太累了！"

        self.energy -= 10

        gain = random.randint(1, 3)
        self.spirit = min(100, self.spirit + gain)

        self.health = min(100, self.health + 5)
        self.happiness = min(100, self.happiness + 5)

        self.gain_experience(12)

        return f"冥想修煉！精神 +{gain}"

    def play(self):
        """玩耍"""
        if self.energy < 15:
            return f"{self.name} 太累了！"

        self.energy -= 15
        self.hunger = min(100, self.hunger + 5)
        self.happiness = min(100, self.happiness + 20)

        msg = f"{self.name} 開心地玩耍！"

        if random.random() < 0.2:
            self.luck = min(100, self.luck + 1)
            msg += " 運氣 +1!"

        self.gain_experience(8)

        return msg

    def get_status(self):
        """獲取狀態顯示"""
        # 計算有效屬性
        eff_const = self.get_effective_attribute('constitution')
        eff_str = self.get_effective_attribute('strength')
        eff_agi = self.get_effective_attribute('agility')
        eff_int = self.get_effective_attribute('intelligence')
        eff_spr = self.get_effective_attribute('spirit')
        eff_luck = self.get_effective_attribute('luck')

        rebirth_text = f" [轉生 {self.rebirth}]" if self.rebirth > 0 else ""

        status = f"""
╔══════════════════════════════════════╗
║     {self.name} 的狀態{rebirth_text}
╚══════════════════════════════════════╝

【基本資訊】
  等級: {self.level}/99  |  經驗: {self.experience}/{self.get_exp_for_next_level()}
  轉生: {self.rebirth}/10

【六大屬性】 (基礎+裝備)
  🏋️  體質: {self._get_bar(self.constitution)} {self.constitution} (+{eff_const - self.constitution})
  💪 力量: {self._get_bar(self.strength)} {self.strength} (+{eff_str - self.strength})
  ⚡ 敏捷: {self._get_bar(self.agility)} {self.agility} (+{eff_agi - self.agility})
  🧠 智力: {self._get_bar(self.intelligence)} {self.intelligence} (+{eff_int - self.intelligence})
  ✨ 精神: {self._get_bar(self.spirit)} {self.spirit} (+{eff_spr - self.spirit})
  🍀 運氣: {self._get_bar(self.luck)} {self.luck} (+{eff_luck - self.luck})

【戰鬥能力】
  ❤️  HP: {self._get_bar(int(self.current_hp/self.max_hp*100))} {self.current_hp}/{self.max_hp}
  ⚔️  攻擊力: {self.equipment.get_total_attack()}
  🛡️  防禦力: {self.equipment.get_total_defense()}

【當前狀態】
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

        if self.current_hp < self.max_hp * 0.3:
            return "🤕 重傷"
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
    print("║    歡迎來到電子雞遊戲 - 進階版！      ║")
    print("║  Tamagotchi Game - Advanced Edition  ║")
    print("╚══════════════════════════════════════╝")
    print()

    name = input("請為你的電子雞取個名字: ").strip()
    if not name:
        name = "小雞"

    pet = Tamagotchi(name)
    world = World()

    print(f"\n恭喜！{name} 誕生了！")
    print("這是一個擁有裝備系統、戰鬥系統和探索世界的進階版電子雞遊戲！")

    while True:
        print("\n" + "="*50)
        print("\n【主選單】")
        print("1. 查看狀態")
        print("2. 基本照顧（餵食、休息、訓練）")
        print("3. 裝備管理")
        print("4. 探索世界")
        print("5. 對戰怪物")
        print("6. 轉生")
        print("7. 線上對戰（敬請期待）")
        print("9. 離開遊戲")

        choice = input("\n請選擇 (1-9): ").strip()

        if choice == "1":
            # 查看狀態
            print(pet.get_status())

        elif choice == "2":
            # 基本照顧
            while True:
                print("\n【基本照顧選單】")
                print("1. 餵食")
                print("2. 休息")
                print("3. 力量訓練")
                print("4. 敏捷訓練")
                print("5. 學習（智力）")
                print("6. 冥想（精神）")
                print("7. 玩耍（運氣）")
                print("0. 返回")

                sub_choice = input("\n請選擇: ").strip()

                if sub_choice == "1":
                    print(pet.feed())
                elif sub_choice == "2":
                    print(pet.rest())
                elif sub_choice == "3":
                    print(pet.train_strength())
                elif sub_choice == "4":
                    print(pet.train_agility())
                elif sub_choice == "5":
                    print(pet.study())
                elif sub_choice == "6":
                    print(pet.meditate())
                elif sub_choice == "7":
                    print(pet.play())
                elif sub_choice == "0":
                    break

        elif choice == "3":
            # 裝備管理
            while True:
                print(pet.equipment.display_equipment())
                print("\n【裝備管理】")
                print("1. 查看背包")
                print("2. 裝備武器")
                print("3. 裝備防具")
                print("0. 返回")

                sub_choice = input("\n請選擇: ").strip()

                if sub_choice == "1":
                    # 查看背包
                    if not pet.equipment.inventory:
                        print("\n背包是空的！")
                    else:
                        print(f"\n【背包】({len(pet.equipment.inventory)}/{pet.equipment.max_inventory_size})")
                        for i, item in enumerate(pet.equipment.inventory, 1):
                            print(f"\n{i}. {item}")

                elif sub_choice == "2":
                    # 裝備武器
                    weapons = [item for item in pet.equipment.inventory if isinstance(item, Weapon)]
                    if not weapons:
                        print("\n背包中沒有武器！")
                    else:
                        print("\n【可裝備的武器】")
                        for i, weapon in enumerate(weapons, 1):
                            print(f"{i}. {weapon}")

                        try:
                            idx = int(input("\n選擇要裝備的武器編號（0取消）: ")) - 1
                            if 0 <= idx < len(weapons):
                                weapon = weapons[idx]
                                pet.equipment.inventory.remove(weapon)
                                pet.equipment.equip_weapon(weapon)
                                print(f"\n已裝備: {weapon.weapon_type.weapon_name}")
                        except:
                            pass

                elif sub_choice == "3":
                    # 裝備防具
                    armors = [item for item in pet.equipment.inventory if isinstance(item, Armor)]
                    if not armors:
                        print("\n背包中沒有防具！")
                    else:
                        print("\n【可裝備的防具】")
                        for i, armor in enumerate(armors, 1):
                            print(f"{i}. {armor}")

                        try:
                            idx = int(input("\n選擇要裝備的防具編號（0取消）: ")) - 1
                            if 0 <= idx < len(armors):
                                armor = armors[idx]
                                pet.equipment.inventory.remove(armor)
                                if pet.equipment.equip_armor(armor):
                                    print(f"\n已裝備: {armor.armor_type.armor_name}")
                                else:
                                    pet.equipment.inventory.append(armor)
                                    print("\n無法裝備（可能是雙手武器衝突）")
                        except:
                            pass

                elif sub_choice == "0":
                    break

        elif choice == "4":
            # 探索世界
            print(world.display_locations(pet.level))

            try:
                loc_choice = int(input("選擇探索地點（0取消）: ")) - 1
                if 0 <= loc_choice < len(world.locations):
                    location = world.locations[loc_choice]
                    print(f"\n前往 {location.name}...")

                    # 探索次數
                    num_explorations = int(input("要探索幾次？(1-10): "))
                    num_explorations = max(1, min(10, num_explorations))

                    for i in range(num_explorations):
                        if pet.energy < 10:
                            print("\n精力不足，無法繼續探索！")
                            break

                        print(f"\n--- 第 {i+1} 次探索 ---")

                        explorer = ExplorationSystem(pet, location)
                        event = explorer.explore()

                        if event:
                            print(f"\n{event.description}")

                            if event.event_type == 'combat':
                                result = explorer.handle_event(event)
                                if not result['victory'] and not pet.is_alive():
                                    print("\n你在探索中死亡了！HP已恢復...")
                                    pet.current_hp = pet.max_hp
                                    pet.is_alive = True
                                    break
                            else:
                                explorer.handle_event(event)

                        time.sleep(0.5)

                    print(f"\n探索結束！當前狀態:")
                    print(f"HP: {pet.current_hp}/{pet.max_hp} | 精力: {pet.energy}/100")

            except:
                print("取消探索")

        elif choice == "5":
            # 對戰怪物
            monster = generate_monster(pet.level, pet.rebirth)
            print(f"\n準備與 {monster.name} Lv.{monster.level} 對戰！")

            proceed = input("確定要戰鬥嗎？(y/n): ").strip().lower()
            if proceed == 'y':
                combat = CombatSystem(pet, monster)
                result = combat.auto_battle()

                if not pet.is_alive():
                    print("\n戰敗了！HP已恢復...")
                    pet.current_hp = pet.max_hp
                    pet.is_alive = True

        elif choice == "6":
            # 轉生
            if pet.can_rebirth():
                print(f"\n🌟 你已達到轉生條件！")
                print(f"當前：Lv.{pet.level} 轉生{pet.rebirth}")
                print(f"轉生後：Lv.1 轉生{pet.rebirth + 1}")
                print("轉生將重置等級，但保留50%屬性並獲得轉生加成！")

                confirm = input("\n確定要轉生嗎？(y/n): ").strip().lower()
                if confirm == 'y':
                    pet.rebirth_reset()
            else:
                print(f"\n轉生條件：等級達到99且轉生階數小於10")
                print(f"當前：Lv.{pet.level} 轉生{pet.rebirth}")

        elif choice == "7":
            # 線上對戰
            print("\n╔══════════════════════════════════════╗")
            print("║         線上對戰系統                  ║")
            print("╚══════════════════════════════════════╝")
            print("\n請確保對戰服務器已啟動！")
            print("啟動服務器命令: python3 online_battle.py server")
            print()

            server_host = input("服務器地址 (默認: localhost): ").strip() or "localhost"
            server_port = input("服務器端口 (默認: 5555): ").strip()
            server_port = int(server_port) if server_port else 5555

            try:
                client = OnlineBattleClient(pet, server_host, server_port)
                client.connect_and_battle()
            except Exception as e:
                print(f"對戰連接失敗: {e}")

        elif choice == "9":
            print(f"\n再見！{name} 期待下次見面！")
            print(f"\n最終狀態：")
            print(f"  等級: Lv.{pet.level}")
            print(f"  轉生: {pet.rebirth}階")
            break

        else:
            print("\n無效的選擇！")

        # 更新狀態
        pet.calculate_max_hp()


if __name__ == "__main__":
    main()
