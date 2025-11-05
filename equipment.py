#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
裝備系統 (Equipment System)
包含武器和防具，具備隨機屬性
"""

import random
from enum import Enum


class EquipmentQuality(Enum):
    """裝備品質"""
    COMMON = ("普通", 1.0, "⚪")      # 白色
    UNCOMMON = ("優秀", 1.3, "🟢")   # 綠色
    RARE = ("稀有", 1.6, "🔵")       # 藍色
    EPIC = ("史詩", 2.0, "🟣")       # 紫色
    LEGENDARY = ("傳說", 2.5, "🟡")  # 金色
    MYTHIC = ("神話", 3.0, "🔴")     # 紅色


class WeaponType(Enum):
    """武器類型"""
    BOW = ("弓箭", 1, 15, 25, 1.0)
    TWO_HAND_SWORD = ("雙手劍", 2, 25, 40, 1.2)
    ONE_HAND_SWORD = ("單手劍", 1, 12, 22, 0.9)
    AXE = ("斧頭", 1, 18, 30, 1.0)
    HAMMER = ("槌子", 1, 20, 35, 1.1)
    KNIFE = ("小刀", 1, 8, 15, 0.7)
    GREAT_SWORD = ("大刀", 2, 28, 45, 1.3)

    def __init__(self, name, hands, min_dmg, max_dmg, weight):
        self.weapon_name = name
        self.hands = hands  # 需要的手數
        self.min_damage = min_dmg
        self.max_damage = max_dmg
        self.weight = weight


class ArmorType(Enum):
    """防具類型"""
    HELMET = ("頭盔", 5, 15)
    ARMOR = ("盔甲", 15, 35)
    CLOAK = ("披風", 3, 10)
    GLOVES = ("手套", 2, 8)
    BOOTS = ("鞋子", 3, 10)
    BELT = ("腰帶", 2, 8)
    SHIELD = ("盾牌", 8, 20)

    def __init__(self, name, min_def, max_def):
        self.armor_name = name
        self.min_defense = min_def
        self.max_defense = max_def


class Equipment:
    """裝備基類"""

    def __init__(self, level=1, quality=None):
        self.level = level
        self.quality = quality or self._generate_quality()
        self.bonus_attributes = self._generate_bonus_attributes()

    def _generate_quality(self):
        """隨機生成品質"""
        rand = random.random()
        if rand < 0.40:  # 40% 普通
            return EquipmentQuality.COMMON
        elif rand < 0.65:  # 25% 優秀
            return EquipmentQuality.UNCOMMON
        elif rand < 0.82:  # 17% 稀有
            return EquipmentQuality.RARE
        elif rand < 0.93:  # 11% 史詩
            return EquipmentQuality.EPIC
        elif rand < 0.98:  # 5% 傳說
            return EquipmentQuality.LEGENDARY
        else:  # 2% 神話
            return EquipmentQuality.MYTHIC

    def _generate_bonus_attributes(self):
        """生成附加屬性"""
        attributes = {}
        quality_value = self.quality.value[1]

        # 根據品質決定附加屬性數量
        num_bonuses = 0
        if self.quality == EquipmentQuality.UNCOMMON:
            num_bonuses = 1
        elif self.quality == EquipmentQuality.RARE:
            num_bonuses = random.randint(1, 2)
        elif self.quality == EquipmentQuality.EPIC:
            num_bonuses = random.randint(2, 3)
        elif self.quality == EquipmentQuality.LEGENDARY:
            num_bonuses = random.randint(3, 4)
        elif self.quality == EquipmentQuality.MYTHIC:
            num_bonuses = random.randint(4, 6)

        # 可能的附加屬性
        possible_attributes = [
            'constitution', 'strength', 'agility',
            'intelligence', 'spirit', 'luck'
        ]

        # 隨機選擇屬性
        if num_bonuses > 0:
            selected = random.sample(possible_attributes, min(num_bonuses, len(possible_attributes)))
            for attr in selected:
                # 附加值受等級和品質影響
                base_bonus = random.randint(1, 5)
                level_bonus = self.level // 10
                attributes[attr] = int((base_bonus + level_bonus) * quality_value)

        return attributes

    def get_attribute_display(self):
        """獲取屬性顯示文本"""
        if not self.bonus_attributes:
            return ""

        attr_names = {
            'constitution': '體質',
            'strength': '力量',
            'agility': '敏捷',
            'intelligence': '智力',
            'spirit': '精神',
            'luck': '運氣'
        }

        lines = []
        for attr, value in self.bonus_attributes.items():
            lines.append(f"    +{value} {attr_names.get(attr, attr)}")

        return "\n".join(lines)


class Weapon(Equipment):
    """武器類"""

    def __init__(self, weapon_type, level=1, quality=None):
        super().__init__(level, quality)
        self.weapon_type = weapon_type
        self.damage = self._calculate_damage()

    def _calculate_damage(self):
        """計算武器傷害"""
        base_dmg = random.randint(
            self.weapon_type.min_damage,
            self.weapon_type.max_damage
        )

        # 等級加成
        level_bonus = self.level * 2

        # 品質加成
        quality_multiplier = self.quality.value[1]

        total_damage = int((base_dmg + level_bonus) * quality_multiplier)

        # 隨機浮動 ±10%
        variation = random.uniform(0.9, 1.1)

        return int(total_damage * variation)

    def __str__(self):
        quality_name, _, quality_icon = self.quality.value
        hands_text = "【雙手】" if self.weapon_type.hands == 2 else ""

        result = f"{quality_icon} {self.weapon_type.weapon_name} {hands_text}[Lv.{self.level}] ({quality_name})\n"
        result += f"  攻擊力: {self.damage}\n"

        attr_display = self.get_attribute_display()
        if attr_display:
            result += attr_display

        return result


class Armor(Equipment):
    """防具類"""

    def __init__(self, armor_type, level=1, quality=None):
        super().__init__(level, quality)
        self.armor_type = armor_type
        self.defense = self._calculate_defense()

    def _calculate_defense(self):
        """計算防禦力"""
        base_def = random.randint(
            self.armor_type.min_defense,
            self.armor_type.max_defense
        )

        # 等級加成
        level_bonus = self.level * 1

        # 品質加成
        quality_multiplier = self.quality.value[1]

        total_defense = int((base_def + level_bonus) * quality_multiplier)

        # 隨機浮動 ±10%
        variation = random.uniform(0.9, 1.1)

        return int(total_defense * variation)

    def __str__(self):
        quality_name, _, quality_icon = self.quality.value

        result = f"{quality_icon} {self.armor_type.armor_name} [Lv.{self.level}] ({quality_name})\n"
        result += f"  防禦力: {self.defense}\n"

        attr_display = self.get_attribute_display()
        if attr_display:
            result += attr_display

        return result


class EquipmentInventory:
    """裝備背包"""

    def __init__(self):
        # 裝備欄位
        self.equipped_weapon = None
        self.equipped_helmet = None
        self.equipped_armor = None
        self.equipped_cloak = None
        self.equipped_gloves = None
        self.equipped_boots = None
        self.equipped_belt = None
        self.equipped_shield = None

        # 背包
        self.inventory = []
        self.max_inventory_size = 50

    def add_to_inventory(self, equipment):
        """添加裝備到背包"""
        if len(self.inventory) < self.max_inventory_size:
            self.inventory.append(equipment)
            return True
        return False

    def equip_weapon(self, weapon):
        """裝備武器"""
        if not isinstance(weapon, Weapon):
            return False

        # 如果是雙手武器，需要卸下盾牌
        if weapon.weapon_type.hands == 2 and self.equipped_shield:
            self.add_to_inventory(self.equipped_shield)
            self.equipped_shield = None

        # 卸下舊武器
        if self.equipped_weapon:
            self.add_to_inventory(self.equipped_weapon)

        self.equipped_weapon = weapon
        return True

    def equip_armor(self, armor):
        """裝備防具"""
        if not isinstance(armor, Armor):
            return False

        # 根據防具類型裝備到對應欄位
        slot_map = {
            ArmorType.HELMET: 'equipped_helmet',
            ArmorType.ARMOR: 'equipped_armor',
            ArmorType.CLOAK: 'equipped_cloak',
            ArmorType.GLOVES: 'equipped_gloves',
            ArmorType.BOOTS: 'equipped_boots',
            ArmorType.BELT: 'equipped_belt',
            ArmorType.SHIELD: 'equipped_shield',
        }

        slot_name = slot_map.get(armor.armor_type)
        if not slot_name:
            return False

        # 如果要裝備盾牌，但手上是雙手武器，則不能裝備
        if armor.armor_type == ArmorType.SHIELD:
            if self.equipped_weapon and self.equipped_weapon.weapon_type.hands == 2:
                return False

        # 卸下舊防具
        old_armor = getattr(self, slot_name)
        if old_armor:
            self.add_to_inventory(old_armor)

        setattr(self, slot_name, armor)
        return True

    def get_total_attack(self):
        """獲取總攻擊力"""
        if self.equipped_weapon:
            return self.equipped_weapon.damage
        return 0

    def get_total_defense(self):
        """獲取總防禦力"""
        total = 0
        armor_slots = [
            self.equipped_helmet,
            self.equipped_armor,
            self.equipped_cloak,
            self.equipped_gloves,
            self.equipped_boots,
            self.equipped_belt,
            self.equipped_shield
        ]

        for armor in armor_slots:
            if armor:
                total += armor.defense

        return total

    def get_total_bonus_attributes(self):
        """獲取所有裝備的附加屬性總和"""
        total_bonuses = {
            'constitution': 0,
            'strength': 0,
            'agility': 0,
            'intelligence': 0,
            'spirit': 0,
            'luck': 0
        }

        # 收集所有已裝備的裝備
        all_equipped = [
            self.equipped_weapon,
            self.equipped_helmet,
            self.equipped_armor,
            self.equipped_cloak,
            self.equipped_gloves,
            self.equipped_boots,
            self.equipped_belt,
            self.equipped_shield
        ]

        for equipment in all_equipped:
            if equipment and hasattr(equipment, 'bonus_attributes'):
                for attr, value in equipment.bonus_attributes.items():
                    total_bonuses[attr] += value

        return total_bonuses

    def display_equipment(self):
        """顯示當前裝備"""
        result = "\n╔══════════════════════════════════════╗\n"
        result += "║           當前裝備                    ║\n"
        result += "╚══════════════════════════════════════╝\n\n"

        result += f"武器: {self._display_item(self.equipped_weapon)}\n"
        result += f"頭盔: {self._display_item(self.equipped_helmet)}\n"
        result += f"盔甲: {self._display_item(self.equipped_armor)}\n"
        result += f"披風: {self._display_item(self.equipped_cloak)}\n"
        result += f"手套: {self._display_item(self.equipped_gloves)}\n"
        result += f"鞋子: {self._display_item(self.equipped_boots)}\n"
        result += f"腰帶: {self._display_item(self.equipped_belt)}\n"
        result += f"盾牌: {self._display_item(self.equipped_shield)}\n"

        result += f"\n總攻擊力: {self.get_total_attack()}\n"
        result += f"總防禦力: {self.get_total_defense()}\n"

        bonuses = self.get_total_bonus_attributes()
        if any(bonuses.values()):
            result += "\n【裝備加成】\n"
            attr_names = {
                'constitution': '體質',
                'strength': '力量',
                'agility': '敏捷',
                'intelligence': '智力',
                'spirit': '精神',
                'luck': '運氣'
            }
            for attr, value in bonuses.items():
                if value > 0:
                    result += f"  +{value} {attr_names[attr]}\n"

        return result

    def _display_item(self, item):
        """顯示單個裝備"""
        if item is None:
            return "無"

        if isinstance(item, Weapon):
            quality_icon = item.quality.value[2]
            return f"{quality_icon} {item.weapon_type.weapon_name} (攻擊:{item.damage})"
        elif isinstance(item, Armor):
            quality_icon = item.quality.value[2]
            return f"{quality_icon} {item.armor_type.armor_name} (防禦:{item.defense})"

        return str(item)


# 裝備生成器
def generate_random_weapon(level=1):
    """生成隨機武器"""
    weapon_type = random.choice(list(WeaponType))
    return Weapon(weapon_type, level)


def generate_random_armor(level=1, armor_type=None):
    """生成隨機防具"""
    if armor_type is None:
        armor_type = random.choice(list(ArmorType))
    return Armor(armor_type, level)


def generate_equipment_drop(level=1):
    """生成裝備掉落（可能是武器或防具）"""
    if random.random() < 0.4:  # 40% 武器
        return generate_random_weapon(level)
    else:  # 60% 防具
        return generate_random_armor(level)


if __name__ == "__main__":
    # 測試裝備系統
    print("=== 裝備系統測試 ===\n")

    # 生成一些武器
    print("【武器測試】")
    for _ in range(3):
        weapon = generate_random_weapon(level=10)
        print(weapon)

    # 生成一些防具
    print("\n【防具測試】")
    for _ in range(3):
        armor = generate_random_armor(level=10)
        print(armor)

    # 測試裝備背包
    print("\n【裝備背包測試】")
    inventory = EquipmentInventory()

    # 裝備一些物品
    sword = Weapon(WeaponType.TWO_HAND_SWORD, level=15, quality=EquipmentQuality.EPIC)
    helmet = Armor(ArmorType.HELMET, level=15, quality=EquipmentQuality.RARE)
    armor = Armor(ArmorType.ARMOR, level=15, quality=EquipmentQuality.LEGENDARY)

    inventory.equip_weapon(sword)
    inventory.equip_armor(helmet)
    inventory.equip_armor(armor)

    print(inventory.display_equipment())
