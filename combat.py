#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
戰鬥系統 (Combat System)
基於六大屬性和裝備的戰鬥機制
"""

import random
import time
from equipment import generate_equipment_drop


class Monster:
    """怪物類"""

    def __init__(self, name, level, rebirth=0):
        self.name = name
        self.level = level
        self.rebirth = rebirth

        # 根據等級和轉生計算屬性
        self._generate_attributes()

        # 當前HP
        self.current_hp = self.max_hp

    def _generate_attributes(self):
        """生成怪物屬性"""
        # 基礎屬性隨等級增長
        level_multiplier = 1 + (self.level - 1) * 0.1
        rebirth_multiplier = 1 + self.rebirth * 0.5

        base_constitution = random.randint(30, 60)
        base_strength = random.randint(25, 55)
        base_agility = random.randint(20, 50)

        self.constitution = int(base_constitution * level_multiplier * rebirth_multiplier)
        self.strength = int(base_strength * level_multiplier * rebirth_multiplier)
        self.agility = int(base_agility * level_multiplier * rebirth_multiplier)

        # HP基於體質
        self.max_hp = int(100 + self.constitution * 5)

        # 攻擊力基於力量
        self.attack = int(10 + self.strength * 0.8)

        # 防禦力基於體質
        self.defense = int(5 + self.constitution * 0.3)

    def is_alive(self):
        """是否存活"""
        return self.current_hp > 0

    def take_damage(self, damage):
        """承受傷害"""
        self.current_hp = max(0, self.current_hp - damage)

    def get_display(self):
        """獲取顯示信息"""
        hp_percentage = (self.current_hp / self.max_hp) * 100
        hp_bar = self._get_hp_bar(hp_percentage)

        rebirth_text = f" [轉生{self.rebirth}]" if self.rebirth > 0 else ""

        return f"{self.name} Lv.{self.level}{rebirth_text}\n  HP: {hp_bar} {self.current_hp}/{self.max_hp}"

    def _get_hp_bar(self, percentage):
        """生成HP條"""
        filled = int(percentage / 10)
        empty = 10 - filled

        if percentage > 60:
            color = "🟩"
        elif percentage > 30:
            color = "🟨"
        else:
            color = "🟥"

        return color * filled + "⬜" * empty


class CombatSystem:
    """戰鬥系統"""

    def __init__(self, player, monster):
        self.player = player
        self.monster = monster
        self.turn = 0
        self.combat_log = []

    def calculate_damage(self, attacker, defender, is_player_attacking):
        """計算傷害"""
        # 基礎傷害
        if is_player_attacking:
            # 玩家攻擊：武器傷害 + 力量加成
            base_damage = self.player.equipment.get_total_attack()
            strength_bonus = self.player.get_effective_attribute('strength') * 0.5
            total_base = base_damage + strength_bonus
        else:
            # 怪物攻擊
            total_base = self.monster.attack

        # 防禦減免
        if is_player_attacking:
            defense = self.monster.defense
        else:
            defense = self.player.equipment.get_total_defense()
            constitution_bonus = self.player.get_effective_attribute('constitution') * 0.3
            defense += constitution_bonus

        # 傷害計算：攻擊 - 防禦 * 0.5
        damage = max(1, int(total_base - defense * 0.5))

        # 隨機浮動 ±20%
        damage = int(damage * random.uniform(0.8, 1.2))

        # 暴擊檢查（基於運氣和敏捷）
        is_critical = False
        if is_player_attacking:
            luck = self.player.get_effective_attribute('luck')
            agility = self.player.get_effective_attribute('agility')
            crit_chance = min(50, (luck + agility) / 4)  # 最高50%暴擊率
        else:
            crit_chance = min(30, self.monster.agility / 5)  # 怪物暴擊率較低

        if random.randint(1, 100) <= crit_chance:
            damage = int(damage * 1.5)
            is_critical = True

        return damage, is_critical

    def check_dodge(self, defender_agility):
        """檢查閃避"""
        dodge_chance = min(40, defender_agility / 5)  # 最高40%閃避率
        return random.randint(1, 100) <= dodge_chance

    def player_turn(self):
        """玩家回合"""
        self.turn += 1

        # 檢查怪物閃避
        if self.check_dodge(self.monster.agility):
            msg = f"💨 {self.monster.name} 閃避了攻擊！"
            self.combat_log.append(msg)
            return msg

        # 計算傷害
        damage, is_critical = self.calculate_damage(self.player, self.monster, True)

        # 造成傷害
        self.monster.take_damage(damage)

        crit_text = " ⚡暴擊！" if is_critical else ""
        msg = f"⚔️  你攻擊了 {self.monster.name}，造成 {damage} 點傷害{crit_text}"
        self.combat_log.append(msg)

        return msg

    def monster_turn(self):
        """怪物回合"""
        if not self.monster.is_alive():
            return ""

        # 檢查玩家閃避
        player_agility = self.player.get_effective_attribute('agility')
        if self.check_dodge(player_agility):
            msg = f"💨 你閃避了 {self.monster.name} 的攻擊！"
            self.combat_log.append(msg)
            return msg

        # 計算傷害
        damage, is_critical = self.calculate_damage(self.monster, self.player, False)

        # 造成傷害
        self.player.take_damage(damage)

        crit_text = " ⚡暴擊！" if is_critical else ""
        msg = f"🗡️  {self.monster.name} 攻擊了你，造成 {damage} 點傷害{crit_text}"
        self.combat_log.append(msg)

        return msg

    def auto_battle(self):
        """自動戰鬥（快速模式）"""
        print(f"\n{'='*40}")
        print(f"⚔️  戰鬥開始！")
        print(f"{'='*40}\n")

        print(f"你 Lv.{self.player.level} [轉生{self.player.rebirth}]")
        print(f"  HP: {self.player.current_hp}/{self.player.max_hp}")
        print(f"  攻擊: {self.player.equipment.get_total_attack()} | 防禦: {self.player.equipment.get_total_defense()}\n")

        print(self.monster.get_display())
        print()

        while self.player.is_alive() and self.monster.is_alive():
            self.turn += 1
            print(f"\n--- 回合 {self.turn} ---")

            # 根據敏捷決定先手
            player_agility = self.player.get_effective_attribute('agility')
            player_first = player_agility >= self.monster.agility

            if player_first:
                # 玩家先攻
                print(self.player_turn())
                if self.monster.is_alive():
                    print(self.monster_turn())
            else:
                # 怪物先攻
                print(self.monster_turn())
                if self.player.is_alive():
                    print(self.player_turn())

            # 顯示當前狀態
            print(f"\n你的HP: {self.player.current_hp}/{self.player.max_hp}")
            print(f"{self.monster.name}的HP: {self.monster.current_hp}/{self.monster.max_hp}")

            # 短暫延遲（可選）
            time.sleep(0.3)

        print(f"\n{'='*40}")

        # 戰鬥結果
        if self.player.is_alive():
            print("🎉 勝利！")
            return self._handle_victory()
        else:
            print("💀 戰敗...")
            return self._handle_defeat()

    def _handle_victory(self):
        """處理勝利"""
        # 計算經驗值獎勵
        base_exp = self.monster.level * 20
        rebirth_bonus = self.monster.rebirth * 50
        total_exp = base_exp + rebirth_bonus

        self.player.gain_experience(total_exp)

        print(f"獲得經驗值: {total_exp}")

        # 裝備掉落機率（基於運氣）
        luck = self.player.get_effective_attribute('luck')
        drop_chance = min(70, 30 + luck / 2)  # 基礎30%，運氣影響，最高70%

        rewards = []

        if random.randint(1, 100) <= drop_chance:
            # 掉落裝備
            num_drops = 1
            # 高運氣可能掉落多件
            if luck > 80 and random.random() < 0.3:
                num_drops = 2

            for _ in range(num_drops):
                equipment = generate_equipment_drop(self.monster.level)
                if self.player.equipment.add_to_inventory(equipment):
                    rewards.append(equipment)
                    print(f"\n獲得裝備：")
                    print(equipment)

        return {
            'victory': True,
            'exp_gained': total_exp,
            'equipment_drops': rewards
        }

    def _handle_defeat(self):
        """處理戰敗"""
        # 戰敗懲罰：失去一些經驗值
        exp_loss = int(self.player.experience * 0.1)
        self.player.experience = max(0, self.player.experience - exp_loss)

        print(f"失去經驗值: {exp_loss}")

        return {
            'victory': False,
            'exp_lost': exp_loss
        }


# 怪物生成器
def generate_monster(player_level, rebirth=0):
    """根據玩家等級生成怪物"""
    # 怪物名稱列表
    monster_names = [
        "史萊姆", "哥布林", "獸人", "骷髏戰士", "野狼",
        "巨魔", "暗影刺客", "石頭人", "炎魔", "冰霜巨人",
        "雙頭犬", "毒蠍", "地獄騎士", "惡魔", "龍",
        "不死騎士", "吸血鬼", "狼人", "幽靈", "魔像"
    ]

    # 根據等級選擇合適的怪物
    index = min(len(monster_names) - 1, player_level // 5)
    name = random.choice(monster_names[max(0, index-2):index+3])

    # 怪物等級略微浮動
    level_variation = random.randint(-2, 2)
    monster_level = max(1, min(99, player_level + level_variation))

    return Monster(name, monster_level, rebirth)


if __name__ == "__main__":
    # 測試戰鬥系統
    print("=== 戰鬥系統測試 ===\n")

    # 需要先導入玩家類進行完整測試
    print("戰鬥系統已就緒，需要與玩家類整合才能完整測試。")
