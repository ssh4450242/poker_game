# 파일: deckdata.py
import random
RankScore = {'HighCard':1 , 'OnePair':2 , 'TwoPair':3,'Threeple':4,'Straight':5,'BackStraight':6,'Mountain':7,'Flush':8,'FullHouse':9,'FourCard':10,'StraightFlush':11,'BackStraight':12,'RoyalStraightFlush':13}

a = open('poker_suit.txt', 'r', encoding = 'UTF-8')
poker_suit = a.readline()
cl = poker_suit[0]
he = poker_suit[1]
di = poker_suit[2]
sp = poker_suit[3]
# 가져옴: 윤태영 [3]번 셀
Deck = list(range(1,53))

class extract :
    @staticmethod
    def RANKreturn(N) :
        ResNum = (N-1)//4 + 2
        if ResNum <= 10 :
            return str(ResNum)            
        elif ResNum == 11 :
            return 'J'
        elif ResNum == 12 :
            return 'Q'
        elif ResNum == 13 :
            return 'K'
        else :
            return 'A'
    @staticmethod
    def Suitreturn(M):
        ResSuit = (M-1) % 4
        if ResSuit == 0 :
            return cl
        if ResSuit == 1 :
            return he
        if ResSuit == 2 :
            return di
        if ResSuit == 3 :
            return sp
    @staticmethod
    def Screen(P) :
        return extract.RANKreturn(P) + extract.Suitreturn(P)
            
# 가져옴: 윤태영 [5]번 셀
def SuitSuit(R) :
    Numlist = []
    Suitlist = []
    NumDict = {i : 0 for i in range(1,15)}
    SuitDict = {i :0 for i in range(1,5)}

    for i in R :
        Numlist.append((i-1)//4 + 2)
        Suitlist.append(extract.Suitreturn(i))

    for i in Numlist :
        NumDict[i] += 1

    for i in Suitlist :
        if i == cl :
            SuitDict[1] += 1
        if i == he :
            SuitDict[2] += 1
        if i == di :
            SuitDict[3] += 1
        if i == sp :
            SuitDict[4] += 1
    ResFlush = max(SuitDict.values()) >= 5
    ResStraight = sum([(min(list(NumDict.values())[A:A+5]) != 0 ) for A in range(0,9)]) >=1


    if ResFlush and NumDict[10] >= 1 and NumDict[11] >= 1 and NumDict[12] >= 1 and NumDict[13] >= 1 and NumDict[14] >= 1:
        return 'RoyalStraightFlush'

    elif ResFlush and NumDict[14] >=1 and NumDict[2] >= 1 and NumDict[3] >= 1 and NumDict[4] >= 1 and NumDict[5] >=1:
        return 'BackStraightFlush'

    elif ResFlush and ResStraight :
        return 'StraightFlush'

    elif list(NumDict.values()).count(5) >= 1 :
        return 'FourCard'

    elif list(NumDict.values()).count(3)>=1 and list(NumDict.values()).count(2) >= 1 :
        return 'FullHouse'

    elif NumDict[10] >= 1 and NumDict[11] >= 1 and NumDict[12] >= 1 and NumDict[13] >= 1 and NumDict[14] >= 1 :
        return 'Mountain'

    elif NumDict[14] >= 1 and NumDict[2] >= 1 and NumDict[3] >= 1 and NumDict[4] >= 1 and NumDict[5] >= 1 :
        return 'BackStraight'

    elif ResStraight :
        return 'Straight'

    elif list(NumDict.values()).count(3) >= 1 :
        return 'ThreePle'

    elif list(NumDict.values()).count(2) >= 2 :
        return 'TwoPair'

    elif list(NumDict.values()).count(2) >= 1 :
        return 'OnePair'

    else :
        return 'HighCard'

# 가져옴: 윤태영 [3]번 셀
class Player :
    def __init__(self):
        self.hand = []
        self.Com = []
        self.money = 200000
        self.turn = 0
        self.bet = 0

    def PlusCardHand(self):
        self.hand.append(Deck.pop(random.randrange(len(Deck))))
        self.hand.sort()

    def PlusCardCom(self) :
        self.Com.append(Deck.pop(random.randrange(len(Deck))))
        
    def WinLose(self , oppo) :
        PL = SuitSuit(self.hand + self.Com)
        CO = SuitSuit(oppo.hand + oppo.Com)
        
        if RankScore[PL] > RankScore[CO] :
            return 'PLAYER'
        elif RankScore[PL] < RankScore[CO] :
            return 'COMPUTER'
        else:
            PLtop = max(((c-1) // 4 + 2) for c in (self.hand + self.Com))
            COtop = max(((c-1) // 4 + 2) for c in (oppo.hand + oppo.Com))
                        
            if PLtop > COtop :
                 return 'PLAYER'
                        
            elif PLtop < COtop :
                 return 'COMPUTER'
            else :
                 return 'DRAW'
