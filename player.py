from typing import Type
import random

#define globals for cards based on classic stack
SUITS = ('C', 'S', 'H', 'D')
RANKS = ('A', '2', '3', '4', '5', '6', '7', '8', '9', 'T', 'J', 'Q', 'K')
VALUES = {'A':1, '2':2, '3':3, '4':4, '5':5, '6':6, '7':7, '8':8, '9':9, 'T':10, 'J':10, 'Q':10, 'K':10}

# define card class
class Card:
    def __init__(self, suit, rank):
        if (suit in SUITS) and (rank in RANKS):
            self.suit = suit
            self.rank = rank
        else:
            self.suit = None
            self.rank = None
            print(f'Invalid card: {suit} {rank}')

    def __str__(self):
        return self.suit + self.rank

    def get_suit(self):
        return self.suit

    def get_rank(self):
        return self.rank

    def get_value(self):
        return VALUES[self.rank]

# define hand class
class Hand:
    def __init__(self):
        self.cards = []

    def __str__(self):
        ans = "Hand contains "
        for i in range(len(self.cards)):
            ans += str(self.cards[i]) + " "
        return ans
        # return a string representation of a hand

    def add_card(self, card):
        self.cards.append(card)
        # add a card object to a hand

    def get_value(self):
        value = 0
        aces = False
        for c in self.cards:
            rank = c.get_rank()
            v = VALUES[rank]
            if rank == 'A': aces = True
            value += v
        if aces and value < 12: value += 10
        return value
        # count aces as 1, if the hand has an ace, then add 10 to hand value if it doesn't bust
        # compute the value of the hand, see Blackjack video

# define deck class
class Deck:
    def __init__(self):
        self.deck = []
        for s in SUITS:
            for r in RANKS:
                self.deck.append(Card(s, r))
        # create a Deck object

    def shuffle(self):
        random.shuffle(self.deck)
        # shuffle the deck

    def deal_card(self):
        return self.deck.pop()
        # deal a card object from the deck

    def __str__(self):
        ans = "The deck: "
        for c in self.deck:
            ans += str(c) + " "
        return ans
        # return a string representing the deck


import random

#cards: 1 = Ace, 2..10 
DEALER_CARDS = list(range(1, 11))
MIN_PLAYER_TOTAL = 4
MAX_PLAYER_TOTAL = 21
HIT_TABLE = [[False] * 11 for i in range(MAX_PLAYER_TOTAL+1)] #sim with [player_total][dealer face]


# define player class
class Player:

    def __init__(self):
        self.matrix = HIT_TABLE # to define

    def dealer_play(self, deck, dealer_hand):
        while dealer_hand.get_value() < 17:
            dealer_hand.add_card(deck.deal_card())

    def outcome(self, player_hand, dealer_hand):
        #determine outcome of player hand vs dealer hand
        pv = player_hand.get_value()
        dv = dealer_hand.get_value()
        if pv>21: 
            return -1
        if dv > 21:
            return +1
        if pv>dv:
            return +1
        if pv<dv:
            return -1
        return 0

    def base_player_policy(self, deck, player_hand):
        #base continuation policy used in sim(): hit until 17
        while player_hand.get_value() < 17:
            player_hand.add_card(deck.deal_card())

    def sim(self, trials: int) -> None:
        #Monte Carlo to fill probability estimates and derive hit table with (player_total, dealer_face) -< hti or stand
        #focus on hit wins and hit total vs stand wins vs stand total; set hit ttable based on a hit_rate threshold
        hit_wins = [[0] * 11 for i in range(MAX_PLAYER_TOTAL+1)]
        hit_cnt = [[0] * 11 for i in range(MAX_PLAYER_TOTAL+1)]
        st_wins = [[0] * 11 for i in range(MAX_PLAYER_TOTAL+1)]
        st_cnt = [[0] * 11 for i in range(MAX_PLAYER_TOTAL+1)]

        for i in range(trials):
            deck = Deck()
            deck.shuffle()

            player = Hand()
            dealer = Hand()
            player.add_card(deck.deal_card())
            player.add_card(deck.deal_card())
            dealer.add_card(deck.deal_card())
            dealer.add_card(deck.deal_card())

            dc = dealer.cards[0].get_value()
            pt = player.get_value()

            if pt<4 or pt> 21:
                continue

            deck_s = Deck()
            deck_s.deck = deck.deck[:]
            player_s = Hand()
            player_s.cards = player.cards[:]
            dealer_s = Hand()
            dealer_s.cards = dealer.cards[:]

            self.dealer_play(deck_s, dealer_s)
            res_s = self.outcome(player_s, dealer_s)
            st_cnt[pt][dc]+=1
            if res_s == 1:
                st_wins[pt][dc]+=1

            deck_h = Deck()
            deck_h.deck = deck.deck[:]
            player_h = Hand()
            player_h.cards = player.cards[:]
            dealer_h = Hand()
            dealer_h.cards = dealer.cards[:]

            player_h.add_card(deck_h.deal_card())
            if player_h.get_value() <= 21:
                self.base_player_policy(deck_h, player_h)
            if player_h.get_value() <= 21:
                self.dealer_play(deck_h, dealer_h)

            res_h = self.outcome(player_h, dealer_h)
            hit_cnt[pt][dc]+=1
            if res_h == 1:
                hit_wins[pt][dc]+=1

        MIN_COUNT = 30 #estimation control tag
        for pt in range(4, 22):
            for dc in range(1, 11):
                if hit_cnt[pt][dc] < MIN_COUNT or st_cnt[pt][dc] < MIN_COUNT:
                    self.matrix[pt][dc] = (pt < 17) #for default decision
                else:
                    hr = hit_wins[pt][dc]/hit_cnt[pt][dc]
                    sr = st_wins[pt][dc]/st_cnt[pt][dc]
                    self.matrix[pt][dc] = hr>sr

        return None

    def hitme(self, playerhand: Type[Hand], dealerfacecard: Type[Card]) -> bool:
        #retun True to hit, False to stand
        playerhand = playerhand.get_value()
        dealerfacecard = dealerfacecard.get_value()
        if playerhand<=11:
            return True
        if playerhand>=21:
            return False
        return self.matrix[playerhand][dealerfacecard] #table default path

    def play(self, trials: int) -> float:
        #play trials hands using hit me and return win percentage of wins/trials
        #returns win rate (in float)
        wins = 0
        for i in range(trials):
            deck = Deck()
            deck.shuffle()

            player = Hand()
            dealer = Hand()
            player.add_card(deck.deal_card())
            player.add_card(deck.deal_card())
            dealer.add_card(deck.deal_card())
            dealer.add_card(deck.deal_card())

            upcard = dealer.cards[0]

            while True:
                pt = player.get_value()
                if pt>21:
                    break
                if self.hitme(player, upcard):
                    player.add_card(deck.deal_card())
                else:
                    break

            if player.get_value() <= 21:
                self.dealer_play(deck, dealer)

            if self.outcome(player, dealer) == 1:
                wins += 1

        return wins/trials


if __name__ == "__main__":
    random.seed(0)
    p = Player()
    p.sim(100000)

    # sample strategy matrix for pt 12..20, dealer A..10
    print("Dealer: A 2 3 4 5 6 7 8 9 10")
    for pt in range(12, 21):
        row = []
        for dc in range(1, 11):
            row.append("H" if p.matrix[pt][dc] else "S")
        print(f"{pt}: " + " ".join(row))

    # example decisions (construct hands that actually have those totals)
    h12 = Hand()
    h12.add_card(Card('S','A'))
    h12.add_card(Card('D','A'))  # total 12
    print("hitme(12, 1) =", p.hitme(h12, Card('C','A')))

    h18 = Hand()
    h18.add_card(Card('S','T'))
    h18.add_card(Card('D','8'))  # total 18
    print("hitme(18, 4) =", p.hitme(h18, Card('C','4')))

    # compute wins for transcript (without changing play())
    trials = 100000
    wins = 0
    for _ in range(trials):
        deck = Deck()
        deck.shuffle()

        player = Hand()
        dealer = Hand()
        player.add_card(deck.deal_card())
        player.add_card(deck.deal_card())
        dealer.add_card(deck.deal_card())
        dealer.add_card(deck.deal_card())

        upcard = dealer.cards[0]

        while player.get_value() <= 21 and p.hitme(player, upcard):
            player.add_card(deck.deal_card())

        if player.get_value() <= 21:
            p.dealer_play(deck, dealer)

        if p.outcome(player, dealer) == 1:
            wins += 1

    print("Games played:", trials)
    print("Wins:", wins)
    print("Win rate:", wins / trials)



