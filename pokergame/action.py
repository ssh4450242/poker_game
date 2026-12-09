# 파일: action.py
import random
import pokerkit
# 가져옴: 팀 노트 [1]번 셀
a = open('poker_suit.txt', 'r', encoding = 'UTF-8')
poker_suit = a.readline()
cl = poker_suit[0]
he = poker_suit[1]
di = poker_suit[2]
sp = poker_suit[3]

def change_to_pk(origin):
    suit_pk={cl:'c' , he:'h', di:'d',sp:'s'}
    pk=[]
    for card in origin:
        rank = card[:-1]
        suit = suit_pk[card[-1]]
            
        if rank == '10':
            rank = 'T'

        pk.append(rank + suit)

    return ''.join(pk)
    
class PlayerAction:
    def __init__(self,player_money = 200000):
        self.player_money = player_money
        self.bet_money = 0
        self.computer_bet = 0
        self.pot_money = 0
        self.folded = False
        
    def ShowMoney(self):
        print(f"보유: {self.player_money}원")
        print(f'내 베팅: {self.bet_money}원')
        print(f'컴퓨터 베팅: {self.computer_bet}원')
        print(f'판돈: {self.pot_money}원')

    def Bet(self):
        while True:

            try:
                amount = int(input('베팅 금액을 입력해주세요:'))
                             
            except ValueError:
                print('숫자를 입력해주세요')
                continue
                                
            if amount > self.player_money:
                print('베팅 금액이 보유 금액보다 큽니다')
                continue
                             
            if amount <= 0:
                print('0원 보다 큰 금액을 베팅해야 합니다') 
                continue
                                 
            if amount % 1000 != 0:
                print('1000 단위의 금액을 베팅해주세요')
                continue
                             
            self.player_money -= amount
            self.bet_money += amount
            self.pot_money += amount
                             
            print(f'{amount}원을 베팅했습니다')
            return True
            
                             
    def Check(self):
        if self.bet_money != self.computer_bet:
            print('베팅 금액이 달라 체크할 수 없습니다.')
            return False
        
        print('체크를 완료했습니다')
        return True
                             
    def Call(self):
        amount = self.computer_bet - self.bet_money
                             
        if amount <= 0:
            print('콜 할 금액이 없습니다')
            return False
        
        if amount > self.player_money:
            print('보유 금액이 부족합니다.')
            return False
                             
        self.player_money -= amount
        self.bet_money += amount
        self.pot_money += amount
        
        print(f'{amount}원을 콜 했습니다')
        return True
                                                      
    def Fold(self):
        self.player_money -= 10000
        self.pot_money += 10000
        self.folded = True
        
        print('플레이어가 폴드 했습니다')
        return True
                             
    def ResetRound(self):
        self.bet_money = 0
        self.computer_bet = 0
                             
    def ResetGame(self):
        self.bet_money = 0
        self.pot_money = 0
        self.computer_bet = 0
        self.folded = False                     
                             
    def Settle(self, winner):
        if winner == 'player':
            self.player_money += self.pot_money
            print(f'플레이어 승리 {self.pot_money}원을 획득했습니다')
                             
        elif winner == 'computer':
            print('컴퓨터가 승리했습니다')
                            
        self.pot_money = 0                     
                             
class ComputerAction:
    def __init__ (self, player):
        self.player = player      
        self.win_rate = 0.0
        
    # 가져옴: 심규형 [1]번 셀 34~52번째 줄
    def winrate(self,com,dealer):
        com_pk = change_to_pk(com)
        dealer_pk = change_to_pk(dealer)

        equities=pokerkit.calculate_equities(
            (
                pokerkit.parse_range(dealer_pk), #내 카드
                pokerkit.parse_range('22+,A2+,K2+,Q2+,J2+,T2+,92+,82+,72+,62+,52+,42+,32'),
        ),#상대가 가능한 경우의 수, 2장으로 만들 수 있는 모든 경우

            pokerkit.Card.parse(com_pk), # 공통 카드
            2,
            5,
            pokerkit.Deck.STANDARD,
            (pokerkit.StandardHighHand,),
            sample_count=10000,
        )
        self.win_rate=equities[0]*100
        return self.win_rate
        
                             
    def Call(self):
        amount = self.player.bet_money - self.player.computer_bet
                             
        if amount <= 0:
            return False
                             
        self.player.computer_bet += amount
        self.player.pot_money += amount
                             
        print(f'컴퓨터가 {amount}원을 콜 했습니다')
        return True
                             
    def Raise(self):
        ratio = random.uniform(1.5, 3.0)
              
        raise_total = int(self.player.bet_money * ratio / 1000) * 1000
              
        max_raise = (self.player.bet_money + self.player.player_money)
              
        max_raise = (max_raise // 1000) * 1000
              
        raise_total = min(raise_total, max_raise)
              
        if raise_total <= self.player.bet_money:
            print('레이즈할 수 없어 콜합니다.')
            return self.Call()
                        
        amount = raise_total - self.player.computer_bet
        
        self.player.computer_bet += amount
        self.player.pot_money += amount
              
        print(f'컴퓨터가 {amount}원을 레이즈 했습니다')
        return True
                            
    def Fold(self):
        print('컴퓨터가 폴드했습니다')
        return True
              
    # 가져옴: 심규형 [1]번 셀 59~81번째 줄
    def DecideAction(self, win_rate = None):
        
        if win_rate is not None:
            self.win_rate = win_rate        
        if self.win_rate<=10 :
            weights=[30,90,100]
        elif self.win_rate<=30 :
            weights=[5,65,100]
        elif self.win_rate<=70 :
            weights=[0,50,100]
        elif self.win_rate<=90 :
            weights=[0,35,100]
        else:
            weights=[0,20,100]
            
        action = random.choices(['Fold','Call','Raise'],
                                weights = weights,
                                k=1)[0]
        
        print(f'{'-'* 30 } \n컴퓨터 행동 : {action}')
        
        if action == 'Fold':
            self.Fold()
        elif action == 'Call':
            self.Call()
        elif action == 'Raise':
            self.Raise()
        return action
                           
        
def betting_round(player, computer, com_cards=None ,dealer_cards = None , win_rate = None):
    
    print('\n===== 베팅 라운드 시작 =====')

    while True:
        player.ShowMoney()
        
        choice = input('행동을 선택해주세요 (Bet / Check / Fold)').lower()
        
        if choice == 'bet':
            if player.Bet():
                break
                
        elif choice == 'check':
            if player.Check():
                break
            
        elif choice == 'fold':
            player.Fold()
            return 'player_fold'
        
        else:
            print('옳은 선택을 입력해주세요')
    
    if player.bet_money == 0:
        print('컴퓨터도 체크했습니다.\n')
        player.ResetRound()
        return 'continue'
    # 가져옴: 서승환 [2]번 셀 253~261번째 줄
    if isinstance(com_cards, (int,float)) and dealer_cards is None and win_rate is None:
        win_rate = com_cards
        com_cards = None

    if win_rate is None and com_cards is not None and dealer_cards is not None:
        win_rate = computer.winrate(com_cards, dealer_cards)

    if win_rate is None:
        raise ValueError('win_rate 또는 com_cards/dealer_cards가 필요합니다')
        
   # if com_cards is not None and dealer_cards is not None:
    #    computer.winrate(com_cards , dealer_cards)
    
    action = computer.DecideAction(win_rate)
              
    if action == 'Fold':
        return 'computer_fold'
        
    elif action == "Call":
        player.ResetRound()
        return 'continue'
              
    elif action == "Raise":
        if player.computer_bet <= player.bet_money:
            player.ResetRound()
            return 'continue'
            
        while True:
            player.ShowMoney()
              
            choice = input(f"컴퓨터가 레이즈했습니다(Call / Fold)").lower()
             
            if choice == "call":
                if player.Call():
                    player.ResetRound()
                    return 'continue'
              
            elif choice == "fold":
                player.Fold()
                return 'player_fold'
              
            else:
                print('Call 또는 Fold를 입력해주세요')
