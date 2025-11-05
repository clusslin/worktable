#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
探索世界系統 (Exploration System)
包含隨機事件、戰鬥、寶箱等
"""

import random
from combat import generate_monster, CombatSystem
from equipment import generate_equipment_drop, EquipmentQuality


class Location:
    """地點類"""

    def __init__(self, name, description, min_level, max_level, danger_level):
        self.name = name
        self.description = description
        self.min_level = min_level  # 推薦最低等級
        self.max_level = max_level  # 推薦最高等級
        self.danger_level = danger_level  # 危險等級 (1-10)

    def __str__(self):
        return f"{self.name} (Lv.{self.min_level}-{self.max_level}) [危險度: {'⚔️ ' * self.danger_level}]"


class ExplorationEvent:
    """探索事件類"""

    def __init__(self, event_type, description, data=None):
        self.event_type = event_type  # 'combat', 'treasure', 'rest', 'special'
        self.description = description
        self.data = data or {}


class World:
    """遊戲世界"""

    def __init__(self):
        self.locations = self._create_locations()

    def _create_locations(self):
        """創建所有地點"""
        return [
            Location("新手村莊", "安全的起始地點，適合初學者", 1, 10, 1),
            Location("綠野森林", "充滿生機的森林，有溫和的生物", 5, 20, 2),
            Location("黑暗洞穴", "陰暗潮濕的洞穴，棲息著危險生物", 15, 30, 4),
            Location("荒涼沙漠", "炎熱的沙漠，藏有古代遺跡", 25, 40, 5),
            Location("冰封雪原", "極寒之地，只有強者才能生存", 35, 50, 6),
            Location("火山熔岩", "岩漿翻滾的危險地帶", 45, 60, 7),
            Location("幽暗沼澤", "瘴氣瀰漫的沼澤地", 55, 70, 8),
            Location("天空之城", "漂浮在雲端的神秘城市", 65, 80, 9),
            Location("深淵裂谷", "通往地獄的入口", 75, 90, 10),
            Location("世界之巔", "只有最強者才能到達的地方", 85, 99, 10),
        ]

    def get_location_by_level(self, player_level):
        """根據玩家等級獲取合適的地點"""
        suitable = []
        for loc in self.locations:
            if loc.min_level <= player_level <= loc.max_level + 10:
                suitable.append(loc)

        if not suitable:
            # 如果沒有合適的，返回最高級的
            return self.locations[-1]

        return random.choice(suitable)

    def display_locations(self, player_level):
        """顯示所有地點"""
        result = "\n╔══════════════════════════════════════╗\n"
        result += "║           探索地點                    ║\n"
        result += "╚══════════════════════════════════════╝\n\n"

        for i, loc in enumerate(self.locations, 1):
            # 判斷是否推薦
            if loc.min_level <= player_level <= loc.max_level + 5:
                recommend = " ⭐推薦"
            elif player_level < loc.min_level:
                recommend = " ⚠️ 危險"
            else:
                recommend = " ✓ 可探索"

            result += f"{i}. {loc}{recommend}\n"
            result += f"   {loc.description}\n\n"

        return result


class ExplorationSystem:
    """探索系統"""

    def __init__(self, player, location):
        self.player = player
        self.location = location

    def explore(self):
        """執行一次探索"""
        # 消耗精力
        if self.player.energy < 10:
            return ExplorationEvent('no_energy', '你太累了，無法繼續探索！')

        self.player.energy = max(0, self.player.energy - 10)

        # 根據地點危險等級決定事件機率
        event = self._generate_event()

        return event

    def _generate_event(self):
        """生成隨機事件"""
        # 事件機率
        rand = random.random()

        # 基礎機率
        combat_chance = 0.5 + (self.location.danger_level * 0.03)  # 50%-80%
        treasure_chance = 0.15  # 15%
        rest_chance = 0.10  # 10%
        # 剩餘為特殊事件

        if rand < combat_chance:
            return self._generate_combat_event()
        elif rand < combat_chance + treasure_chance:
            return self._generate_treasure_event()
        elif rand < combat_chance + treasure_chance + rest_chance:
            return self._generate_rest_event()
        else:
            return self._generate_special_event()

    def _generate_combat_event(self):
        """生成戰鬥事件"""
        # 根據地點和玩家等級生成怪物
        monster = generate_monster(self.player.level, self.player.rebirth)

        description = f"遭遇了 {monster.name} Lv.{monster.level}！"

        return ExplorationEvent('combat', description, {'monster': monster})

    def _generate_treasure_event(self):
        """生成寶箱事件"""
        # 寶箱品質受運氣影響
        luck = self.player.get_effective_attribute('luck')

        # 根據運氣決定寶箱品質
        rand = random.randint(1, 100)
        if rand <= luck / 2:  # 運氣影響
            quality = random.choice([EquipmentQuality.RARE, EquipmentQuality.EPIC, EquipmentQuality.LEGENDARY])
            chest_type = "✨ 稀有"
        else:
            quality = random.choice([EquipmentQuality.COMMON, EquipmentQuality.UNCOMMON])
            chest_type = "📦 普通"

        description = f"發現了一個{chest_type}寶箱！"

        # 寶箱內容
        rewards = []

        # 1-3件裝備
        num_equipment = random.randint(1, 3)
        for _ in range(num_equipment):
            equip = generate_equipment_drop(self.player.level)
            # 如果是稀有寶箱，提升品質
            if chest_type == "✨ 稀有":
                equip.quality = quality
                equip.damage = int(equip.damage * quality.value[1]) if hasattr(equip, 'damage') else None
                equip.defense = int(equip.defense * quality.value[1]) if hasattr(equip, 'defense') else None

            rewards.append(('equipment', equip))

        # 經驗值
        exp_reward = random.randint(50, 150) * self.player.level
        rewards.append(('exp', exp_reward))

        return ExplorationEvent('treasure', description, {'rewards': rewards})

    def _generate_rest_event(self):
        """生成休息事件"""
        locations_rest = [
            "你發現了一處清澈的泉水，休息恢復了精力。",
            "你在樹蔭下小憩了一會兒。",
            "你找到了一個安全的營地。",
            "溫暖的陽光讓你感到舒適。",
            "你發現了一些可食用的野果。"
        ]

        description = random.choice(locations_rest)

        # 恢復精力和HP
        energy_restore = random.randint(20, 40)
        hp_restore = random.randint(30, 60)

        return ExplorationEvent('rest', description, {
            'energy_restore': energy_restore,
            'hp_restore': hp_restore
        })

    def _generate_special_event(self):
        """生成特殊事件"""
        special_events = [
            {
                'desc': '你遇到了一位神秘商人，他願意用寶物換取你的經驗值。',
                'type': 'merchant',
                'cost_exp': 500,
                'reward': 'equipment'
            },
            {
                'desc': '你發現了一座古老的神殿，神殿中的雕像祝福了你。',
                'type': 'blessing',
                'attribute_boost': random.choice(['constitution', 'strength', 'agility', 'intelligence', 'spirit', 'luck'])
            },
            {
                'desc': '你觸發了一個古老的陷阱！',
                'type': 'trap',
                'damage': random.randint(20, 50)
            },
            {
                'desc': '你找到了一本古老的秘籍，仔細研讀後獲得了啟發。',
                'type': 'book',
                'exp_gain': random.randint(200, 500)
            },
            {
                'desc': '你遇到了一位隱士，他傳授了你一些技巧。',
                'type': 'training',
                'random_attributes': True
            }
        ]

        event = random.choice(special_events)

        return ExplorationEvent('special', event['desc'], event)

    def handle_event(self, event):
        """處理事件結果"""
        if event.event_type == 'combat':
            return self._handle_combat(event)
        elif event.event_type == 'treasure':
            return self._handle_treasure(event)
        elif event.event_type == 'rest':
            return self._handle_rest(event)
        elif event.event_type == 'special':
            return self._handle_special(event)
        elif event.event_type == 'no_energy':
            print(event.description)
            return None

    def _handle_combat(self, event):
        """處理戰鬥事件"""
        monster = event.data['monster']
        combat = CombatSystem(self.player, monster)
        result = combat.auto_battle()
        return result

    def _handle_treasure(self, event):
        """處理寶箱事件"""
        print(f"\n{event.description}")

        rewards = event.data['rewards']
        obtained_items = []

        for reward_type, reward_value in rewards:
            if reward_type == 'equipment':
                if self.player.equipment.add_to_inventory(reward_value):
                    print(f"\n獲得裝備：")
                    print(reward_value)
                    obtained_items.append(reward_value)
                else:
                    print("背包已滿，無法獲得裝備！")

            elif reward_type == 'exp':
                self.player.gain_experience(reward_value)
                print(f"\n獲得經驗值：{reward_value}")

        return {'event': 'treasure', 'items': obtained_items}

    def _handle_rest(self, event):
        """處理休息事件"""
        print(f"\n{event.description}")

        energy = event.data['energy_restore']
        hp = event.data['hp_restore']

        self.player.energy = min(100, self.player.energy + energy)
        self.player.current_hp = min(self.player.max_hp, self.player.current_hp + hp)

        print(f"恢復了 {energy} 精力和 {hp} HP")

        return {'event': 'rest'}

    def _handle_special(self, event):
        """處理特殊事件"""
        print(f"\n{event.description}")

        event_type = event.data.get('type')

        if event_type == 'merchant':
            choice = input("\n是否接受交易？(y/n): ").strip().lower()
            if choice == 'y':
                cost = event.data['cost_exp']
                if self.player.experience >= cost:
                    self.player.experience -= cost
                    equip = generate_equipment_drop(self.player.level)
                    self.player.equipment.add_to_inventory(equip)
                    print(f"\n交易成功！失去 {cost} 經驗值")
                    print(f"獲得裝備：\n{equip}")
                else:
                    print("經驗值不足！")

        elif event_type == 'blessing':
            attr = event.data['attribute_boost']
            boost = random.randint(3, 8)
            setattr(self.player, attr, min(100, getattr(self.player, attr) + boost))

            attr_names = {
                'constitution': '體質',
                'strength': '力量',
                'agility': '敏捷',
                'intelligence': '智力',
                'spirit': '精神',
                'luck': '運氣'
            }
            print(f"✨ {attr_names[attr]} +{boost}!")

        elif event_type == 'trap':
            damage = event.data['damage']
            self.player.take_damage(damage)
            print(f"💥 受到了 {damage} 點傷害！")
            print(f"當前HP: {self.player.current_hp}/{self.player.max_hp}")

        elif event_type == 'book':
            exp = event.data['exp_gain']
            self.player.gain_experience(exp)
            print(f"📖 獲得 {exp} 經驗值！")

        elif event_type == 'training':
            attrs = ['constitution', 'strength', 'agility', 'intelligence', 'spirit', 'luck']
            chosen = random.sample(attrs, 3)
            for attr in chosen:
                boost = random.randint(1, 3)
                setattr(self.player, attr, min(100, getattr(self.player, attr) + boost))

            print(f"🎓 獲得了訓練，多項屬性提升！")

        return {'event': 'special', 'type': event_type}


if __name__ == "__main__":
    # 測試探索系統
    print("=== 探索系統測試 ===\n")

    world = World()
    print(world.display_locations(25))
