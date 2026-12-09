#파일:game.py
import action
import deckdata

class Game:
    DECK=list(range(1,53))
    ANTE=10000
    MIN_BET=10000
    JOCKBO=('----------------족보----------------\n하이 카드: 가장 높은 숫자 1장\n원 페어:같은 숫자 1쌍\n투 페어: 같은 숫자2쌍\n쓰리 오브 어 카인드: 같은 숫자 3장\n스트레이트 : 이어지는 숫자 5장\n플러시: 같은 무늬 5장\n풀 하우스: 쓰리 오브 어 카인드 + 페어\n포 오브 어 카인드 : 같은 숫자 4장\n스트레이트 플러시: 이어지는 같은 무늬 5장\n-----------------------------------')
    HELP='--------------------\nmoney: 자신의 돈 확인 | jockbo: 족보 목록 확인 | cards: 자신의 카드 확인 | pot: 팟 확인 | call: 상대 베팅따라가기 | fold: 폴드(경기포기) | quit: 게임 종료 | raise: 베팅 금액 인상 | bet 0: 0원 베팅\n--------------------'
    # 가져옴: 윤태영 [1]번 셀
    def __init__(self, max_rounds=10) :
        self.max_rounds = max_rounds
        self.player = deckdata.Player()
        self.player_action = action.PlayerAction(self.player.money)
        self.initial_money = self.player.money
        self.computer = deckdata.Player()
        self.computer.folded = False
        self.computer_action = action.ComputerAction(self.player_action)
        self.deck = list(self.DECK)
        self.community_cards = []
        self.round_count = 0
        self.pot = 0
        self.quit_game = False
        self.history = []
        
    @classmethod
    def show_jockbo(cls):
        print(cls.JOCKBO)
        
    @classmethod
    def show_help(cls):
        print(cls.HELP)
    
    
    def _sync_money_to_player(self):
        self.player.money = self.player_action.player_money
        self.player.bet = self.player_action.bet_money
        self.pot = self.player_action.pot_money

    def _sync_money_to_action(self):
        self.player_action.player_money = self.player.money
        self.player_action.bet_money = self.player.bet
        self.player_action.pot_money = self.pot


    def reset_round(self):
        self.computer.Com = []
        self.player.hand = []
        self.player.Com = []
        self.player.bet = 0
        self.computer.hand = []
        self.computer.bet = 0
        self.computer.folded = False

        deckdata.Deck.clear()
        deckdata.Deck.extend(range(1,53))
        self.deck = deckdata.Deck
        self.community_cards = []
        self.pot = 0

        self.player_action.ResetGame()
        self.player_action.player_money = self.player.money
        
    # 가져옴: 윤태영 [2]번 셀
    def pay(self,who,amount):
        actual = min(amount,who.money)
        who.money -= actual
        who.bet += actual
        self.pot += actual

        if who is self.player:
            self.player_action.player_money = who.money
            self.player_action.bet_money = who.bet
            self.player_action.pot_money = self.pot

        else :
            self.player_action.computer_bet += actual
            self.player_action.pot_money = self.pot

        return actual

    def _format_cards(self , cards):
        return [deckdata.extract.Screen(c) for c in cards]

    def show_cards(self):
        print(f'{'='*50}\n\n내 카드 : {self._format_cards(self.player.hand)} , 현재 랭크 : {deckdata.SuitSuit(self.player.hand + self.community_cards)}')

        print(f'\n커뮤니티 카드 :   {self._format_cards(self.community_cards)} \n\n {'='* 49}')
              
    # 가져옴: 윤소혜 [12]번 셀
    def get_input(self, to_call, can_raise):
        while True:
            try:
                parts=input(f'콜 {to_call}원 (help로 명령어 확인) >>').lower().split()
            except (KeyboardInterrupt, EOFError):
                print('\n게임을 종료합니다.')
                self.quit_game=True
                return 'quit',0
            if not parts:
                print('명령어를 입력해주세요')
                continue

            if parts == ['money']:
                self.player_action.ShowMoney()
            elif parts == ['jockbo']:
                self.show_jockbo()
            elif parts == ['cards']:
                self.show_cards()
            elif parts == ['pot'] :
                print(f'팟 {self.pot}원')
            elif parts == ['quit']:
                self.quit_game=True
                return 'quit', 0
            elif parts==['check']:
                if not to_call:
                    return 'check',0
                print('체크할 수 없습니다')
            elif parts ==['call']:
                if to_call :
                    return 'call', min(to_call, self.player.money)
                print('bet이나 check를 사용해주세요')
            elif parts==['allin']:
                if self.player.money>0:
                    return 'allin',self.player.money
                print('베팅할 금액이 없습니다.')

            elif parts == ['help']:
                self.show_help()
            elif parts == ['fold']:
                return 'fold',0
            elif parts[0] in ['bet','raise']:
                if len(parts) != 2:
                    print('예시처럼 "bet 10000" 또는 "raise 10000" 형태로 입력해주세요')
                    continue
                cmd, number= parts
                if not number.isdigit():
                    print('금액을 숫자로 입력해주세요.')
                    continue
                amount1=int(number)
                if cmd=='raise'and not can_raise:
                    print('첫 베팅은 bet, 상대 베팅 인상은 raise를 사용하세요')
                elif cmd =='bet' and to_call>0:
                    print('이미 상대 베팅이 있으므로 call 또는 raise를 사용하세요')
                elif amount1 <self.MIN_BET:
                    print(f'최소 베팅 금액은 {self.MIN_BET:,}원입니다.')
                elif to_call + amount1 > self.player.money :
                    print(f'소지금보다 더 많은 금액을 베팅할 수 없습니다.')
                    
                else:
                    return cmd,to_call+amount1
            else:
                print('잘못된 명령어입니다. 예) check, bet 10000, help')
              # 가져옴: 윤소혜 [13]번 셀
    def betting_round(self):
        self._sync_money_to_action()

        while True:
            to_call=max(0, self.player_action.computer_bet-self.player_action.bet_money)
            can_raise=to_call>0
            cmd, amount =self.get_input(to_call, can_raise)
            
            if cmd=='quit':
                return

            if cmd=='fold':
                self.player_action.folded=True
                print('플레이어가 폴드했습니다')
                self._sync_money_to_player()
                return

            if cmd=='check':
                if self.player_action.Check():
                    break

            elif cmd=='call':
                pay_amt=min(amount,self.player.money)
                self.player.money-=pay_amt
                self.player.bet+=pay_amt
                self.pot+=pay_amt
                self.player_action.player_money=self.player.money
                self.player_action.bet_money=self.player.bet
                self.player_action.pot_money=self.pot
                print(f'{pay_amt:,}원을 콜했습니다')
                break

            elif cmd in('bet','raise','allin'):
                pay_amt=min(amount,self.player.money)
                self.player.money-=pay_amt
                self.player.bet+=pay_amt
                self.pot+=pay_amt
                self.player_action.player_money=self.player.money
                self.player_action.bet_money=self.player.bet
                self.player_action.pot_money=self.pot
                print(f'{pay_amt:,}원을 베팅했습니다')
                break
                
            elif cmd in ('bet' , 'raise' , 'allin'):
                pay_amt = min(amount , self.player.money)
                self.player.money -= pay_amt
                self.player.bet += pay_amt
                self.pot += pay_amt
                self.player_action.player_money = self.player.money
                self.player_action.bet_money = self.player.bet
                self.player_action.pot_money = self.pot
                print(f'{pay_amt}원을 베팅했습니다.')
                break
            
        self._sync_money_to_player()
        
        if self.player_action.bet_money == 0 and self.player_action.computer_bet == 0:
            print('컴퓨터초 체크했습니다.')
            self.player_action.ResetRound()
            return
        
        com_screen = self._format_cards(self.computer.hand)
        dealer_screen = self._format_cards(self.community_cards)
        if com_screen:
            try :
                self.computer_action.winrate(com_screen,dealer_screen)
            except Exception :
                self.computer_action.win_rate = 50.0
                
        comp_action = self.computer_action.DecideAction()
        self.pot = self.player_action.pot_money
        self.computer.bet = self.player_action.computer_bet
        
        if comp_action == 'Fold' :
            self.computer.folded = True
            return
        
        if comp_action == 'Raise' and self.player_action.computer_bet > self.player_action.bet_money :
            while True :
                to_call = self.player_action.computer_bet - self.player_action.bet_money
                cmd, _ = self.get_input(to_call = to_call , can_raise = False)
                if cmd == 'quit' :
                    return
                if cmd == 'call':
                    self.player_action.Call()
                    self._sync_money_to_player()
                    return
                
        self.player_action.ResetRound()
        self.player.bet = 0
        self.computer.bet = 0
                
                
                
                
              # 가져옴: 심규형 [7]번 셀
    def showdown(self):
        print('==쇼다운==')
        print('컴퓨터의 카드는',self._format_cards(self.computer.hand))
        self.show_cards()
        self.player.Com=list(self.community_cards)
        self.computer.Com=list(self.community_cards)
        mine=deckdata.SuitSuit(self.player.hand +self.community_cards)

        theirs=deckdata.SuitSuit(self.computer.hand+self.community_cards)

        print(f'당신의 패:{mine},컴퓨터의 패 {theirs}')

        res=self.player.WinLose(self.computer)
        if res=='PLAYER' :
            return 1
        elif res=='COMPUTER' :
            return -1
        return 0
       

    def settle_round(self,result) :
        if result>0 :
            outcome,award='승리',self.pot
            self.player.money+=award
        elif result<0 :
            outcome,award ='패배',0
        else:
            outcome,award='무승부',self.pot//2
            self.player.money+= award
        self.player_action.player_money =self.player.money
        self.player_action.pot_money=0
        self.history.append((outcome, self.pot, award,self.player.money))
        print(f'{outcome}| 팟{self.pot:,}원 |상금 {award:,}원 |현재 소지금{self.player.money:,}원')
        self.pot=0
        
    # 가져옴: 서승환 [4]번 셀
    def play_round(self):
        self.reset_round()
        self.round_count += 1
        ante = min(self.ANTE, self.player.money)
        self.pay(self.player,ante)
        self.pay(self.computer,ante)

        for _ in range(2):
            self.player.PlusCardHand()
            self.computer.PlusCardHand()

        print(f'{self.round_count} / {self.max_rounds}판')
        for stage, count in (('프리플롭', 0), ('플롭',3), ('턴',1),('리버',1)):
            for _ in range(count):
                self.player.PlusCardCom()
                self.community_cards.append(self.player.Com[-1])
                self.computer.Com = list(self.community_cards)

            self.show_cards()
            if self.player.money and not self.quit_game:
                self.betting_round()
            if self.quit_game:
                return
            if self.player_action.folded or self.computer.folded:
                if self.player_action.folded:
                    self.settle_round(-1)
                else:
                    self.settle_round(1)
                return
            if self.player.money == 0:
                while len(self.community_cards) < 5:
                    self.player.PlusCardCom()
                    self.community_cards.append(self.player.Com[-1])
                    self.computer.Com = list(self.community_cards)
                break
        self.settle_round(self.showdown())
        
    # 가져옴: 서승환 [3]번 셀
    def show_result(self):
        outcomes = [entry[0] for entry in self.history]
        wins = outcomes.count('승리')
        profit = self.player.money - self.initial_money
        win_rate = 100 * wins  / len(self.history) if self.history else 0
        lines = [
            '텍사스 홀덤 최종 결과',
            f'승리 {wins}회 / 패배 {outcomes.count('패배')}회 / 무승부 {outcomes.count('무승부')}회',
            f'승률:{win_rate:.2f}%',
            f'초기 자금 {self.initial_money:,}원',
            f'최종 자금 {self.player.money:,}원',
            f'수익 {profit:,}원',
        ]
        number = 1
        for data in self.history:
            result = data[0]
            pot = data[1]
            award = data[2]
            balace = data[3]

            lines.append(f'{number}판: {result} | 팟 {pot:,}원 | 상금 {award:,}원 | 현재 소지금 {balance:,}원')
            number += 1
            report = "\n".join(lines)
            print(report)
            return report

    def save_result(self,report):
            with open('result.txt', 'a', encoding='utf-8') as f:
                f.write(report)

    def start(self):
            print('텍사스 홀덤 시작')
            while self.round_count < self.max_rounds and self.player.money > 0 and self.quit_game == False:
                self.play_round()
            if self.player.money == 0:
                print('파산하였습니다')
            self.save_result(self.show_result())
