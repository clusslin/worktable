#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
線上對戰系統 (Online Battle System)
支持玩家vs玩家的網絡對戰
"""

import socket
import json
import threading
import time
from combat import CombatSystem


class PlayerData:
    """玩家數據（用於網絡傳輸）"""

    def __init__(self, tamagotchi):
        self.name = tamagotchi.name
        self.level = tamagotchi.level
        self.rebirth = tamagotchi.rebirth

        # 屬性
        self.constitution = tamagotchi.get_effective_attribute('constitution')
        self.strength = tamagotchi.get_effective_attribute('strength')
        self.agility = tamagotchi.get_effective_attribute('agility')
        self.intelligence = tamagotchi.get_effective_attribute('intelligence')
        self.spirit = tamagotchi.get_effective_attribute('spirit')
        self.luck = tamagotchi.get_effective_attribute('luck')

        # 戰鬥數據
        self.max_hp = tamagotchi.max_hp
        self.current_hp = tamagotchi.current_hp
        self.attack = tamagotchi.equipment.get_total_attack()
        self.defense = tamagotchi.equipment.get_total_defense()

    def to_dict(self):
        """轉換為字典"""
        return self.__dict__

    @classmethod
    def from_dict(cls, data):
        """從字典創建"""
        player = object.__new__(cls)
        player.__dict__.update(data)
        return player


class OnlineBattleServer:
    """線上對戰服務器"""

    def __init__(self, host='localhost', port=5555):
        self.host = host
        self.port = port
        self.server_socket = None
        self.waiting_players = []
        self.active_battles = []
        self.running = False

    def start(self):
        """啟動服務器"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.running = True

            print(f"🌐 對戰服務器啟動於 {self.host}:{self.port}")

            while self.running:
                try:
                    self.server_socket.settimeout(1.0)
                    client_socket, address = self.server_socket.accept()
                    print(f"新玩家連接：{address}")

                    # 為每個客戶端創建處理線程
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, address)
                    )
                    client_thread.daemon = True
                    client_thread.start()

                except socket.timeout:
                    continue
                except Exception as e:
                    if self.running:
                        print(f"服務器錯誤：{e}")

        except Exception as e:
            print(f"無法啟動服務器：{e}")
        finally:
            self.stop()

    def stop(self):
        """停止服務器"""
        self.running = False
        if self.server_socket:
            self.server_socket.close()
        print("服務器已關閉")

    def handle_client(self, client_socket, address):
        """處理客戶端連接"""
        try:
            # 接收玩家數據
            data = client_socket.recv(4096).decode('utf-8')
            player_data = json.loads(data)

            player_info = {
                'socket': client_socket,
                'address': address,
                'data': PlayerData.from_dict(player_data)
            }

            # 添加到等待列表
            self.waiting_players.append(player_info)

            # 發送等待確認
            response = {'status': 'waiting', 'message': '等待對手...'}
            client_socket.send(json.dumps(response).encode('utf-8'))

            # 嘗試匹配
            self.match_players()

        except Exception as e:
            print(f"處理客戶端錯誤：{e}")
            try:
                client_socket.close()
            except:
                pass

    def match_players(self):
        """匹配玩家"""
        if len(self.waiting_players) >= 2:
            # 取出兩個玩家
            player1 = self.waiting_players.pop(0)
            player2 = self.waiting_players.pop(0)

            print(f"匹配成功：{player1['data'].name} vs {player2['data'].name}")

            # 通知雙方
            try:
                # 通知玩家1
                msg1 = {
                    'status': 'matched',
                    'opponent': player2['data'].to_dict(),
                    'you_are': 'player1'
                }
                player1['socket'].send(json.dumps(msg1).encode('utf-8'))

                # 通知玩家2
                msg2 = {
                    'status': 'matched',
                    'opponent': player1['data'].to_dict(),
                    'you_are': 'player2'
                }
                player2['socket'].send(json.dumps(msg2).encode('utf-8'))

                # 創建對戰
                battle_thread = threading.Thread(
                    target=self.run_battle,
                    args=(player1, player2)
                )
                battle_thread.daemon = True
                battle_thread.start()

            except Exception as e:
                print(f"匹配錯誤：{e}")

    def run_battle(self, player1_info, player2_info):
        """運行對戰"""
        try:
            # 這裡可以實現實際的對戰邏輯
            # 暫時發送簡單的結果

            time.sleep(2)  # 模擬戰鬥時間

            # 隨機決定勝負（簡化版）
            import random
            winner = random.choice([1, 2])

            # 發送結果
            result1 = {
                'status': 'battle_end',
                'result': 'win' if winner == 1 else 'lose'
            }
            result2 = {
                'status': 'battle_end',
                'result': 'win' if winner == 2 else 'lose'
            }

            player1_info['socket'].send(json.dumps(result1).encode('utf-8'))
            player2_info['socket'].send(json.dumps(result2).encode('utf-8'))

        except Exception as e:
            print(f"對戰錯誤：{e}")
        finally:
            # 關閉連接
            try:
                player1_info['socket'].close()
                player2_info['socket'].close()
            except:
                pass


class OnlineBattleClient:
    """線上對戰客戶端"""

    def __init__(self, tamagotchi, server_host='localhost', server_port=5555):
        self.tamagotchi = tamagotchi
        self.server_host = server_host
        self.server_port = server_port
        self.client_socket = None

    def connect_and_battle(self):
        """連接服務器並開始對戰"""
        try:
            print(f"\n正在連接對戰服務器 {self.server_host}:{self.server_port}...")

            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.settimeout(30)  # 30秒超時

            self.client_socket.connect((self.server_host, self.server_port))

            print("✓ 已連接到服務器")

            # 發送玩家數據
            player_data = PlayerData(self.tamagotchi)
            data_json = json.dumps(player_data.to_dict())
            self.client_socket.send(data_json.encode('utf-8'))

            # 等待匹配
            print("⏳ 等待對手匹配...")

            while True:
                response = self.client_socket.recv(4096).decode('utf-8')
                if not response:
                    break

                msg = json.loads(response)

                if msg['status'] == 'waiting':
                    print(msg['message'])

                elif msg['status'] == 'matched':
                    opponent = PlayerData.from_dict(msg['opponent'])
                    print(f"\n✓ 匹配成功！")
                    print(f"對手：{opponent.name} Lv.{opponent.level} [轉生{opponent.rebirth}]")
                    print(f"  HP: {opponent.current_hp}/{opponent.max_hp}")
                    print(f"  攻擊: {opponent.attack} | 防禦: {opponent.defense}")

                    print("\n⚔️  對戰開始！")

                elif msg['status'] == 'battle_end':
                    if msg['result'] == 'win':
                        print("\n🎉 勝利！")
                    else:
                        print("\n💀 戰敗！")
                    break

        except socket.timeout:
            print("\n⏱️  連接超時")
        except ConnectionRefusedError:
            print("\n❌ 無法連接到服務器，請確認服務器是否已啟動")
        except Exception as e:
            print(f"\n❌ 對戰錯誤：{e}")
        finally:
            if self.client_socket:
                self.client_socket.close()


def start_server(host='localhost', port=5555):
    """啟動對戰服務器（獨立進程）"""
    server = OnlineBattleServer(host, port)
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n正在關閉服務器...")
        server.stop()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == 'server':
        # 啟動服務器模式
        print("╔══════════════════════════════════════╗")
        print("║      電子雞對戰服務器                 ║")
        print("╚══════════════════════════════════════╝\n")

        host = sys.argv[2] if len(sys.argv) > 2 else 'localhost'
        port = int(sys.argv[3]) if len(sys.argv) > 3 else 5555

        start_server(host, port)
    else:
        print("使用方法：")
        print("  啟動服務器: python online_battle.py server [host] [port]")
        print("  默認: python online_battle.py server localhost 5555")
        print()
        print("在遊戲中選擇線上對戰即可連接到服務器")
