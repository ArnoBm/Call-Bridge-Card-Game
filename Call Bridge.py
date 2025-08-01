import tkinter as tk
from tkinter import messagebox, ttk
import random
from enum import Enum


class Suit(Enum):
    CLUBS = "♣"
    DIAMONDS = "♦"
    HEARTS = "♥"
    SPADES = "♠"


class Card:
    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank
        self.value = self.get_value()

    def get_value(self):
        values = {'2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8,
                  '9': 9, '10': 10, 'J': 11, 'Q': 12, 'K': 13, 'A': 14}
        return values[self.rank]

    def __str__(self):
        return f"{self.rank}{self.suit.value}"

    def get_color(self):
        return 'red' if self.suit in [Suit.HEARTS, Suit.DIAMONDS] else 'black'


class Deck:
    def __init__(self):
        self.cards = []
        self.build()

    def build(self):
        suits = [Suit.CLUBS, Suit.DIAMONDS, Suit.HEARTS, Suit.SPADES]
        ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
        self.cards = [Card(suit, rank) for suit in suits for rank in ranks]

    def shuffle(self):
        random.shuffle(self.cards)

    def deal(self, num_cards):
        return [self.cards.pop() for _ in range(num_cards)]


class Player:
    def __init__(self, name, position):
        self.name = name
        self.position = position
        self.hand = []
        self.tricks_won = 0
        self.bid = 0

    def add_card(self, card):
        self.hand.append(card)

    def sort_hand(self):
        self.hand.sort(key=lambda x: (x.suit.name, x.value))

    def play_card(self, card):
        if card in self.hand:
            self.hand.remove(card)
            return card
        return None

    def has_suit(self, suit):
        return any(card.suit == suit for card in self.hand)

    def get_valid_cards(self, lead_suit):
        if lead_suit is None:
            return self.hand[:]
        same_suit_cards = [card for card in self.hand if card.suit == lead_suit]
        return same_suit_cards if same_suit_cards else self.hand[:]


class BridgeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Call Bridge Card Game")
        self.root.geometry("1200x800")
        self.root.configure(bg='#0B5345')

        self.players = [
            Player("South (You)", 0),
            Player("West", 1),
            Player("North", 2),
            Player("East", 3)
        ]
        self.deck = Deck()
        self.current_dealer = 0
        self.current_player = 0
        self.trump_suit = Suit.SPADES
        self.bidding_complete = False
        self.current_trick = []
        self.lead_suit = None
        self.trick_winner = None
        self.round_number = 1
        self.scores = [0, 0]
        self.game_phase = "bidding"

        self.passes = 0
        self.bidding_history = []

        self.setup_gui()
        self.new_round()

    def setup_gui(self):
        title_frame = tk.Frame(self.root, bg='#0B5345')
        title_frame.pack(pady=10)

        tk.Label(title_frame, text="CALL BRIDGE",
                 font=('Arial', 24, 'bold'),
                 fg='gold', bg='#0B5345').pack()

        score_frame = tk.Frame(self.root, bg='#0B5345')
        score_frame.pack(pady=5)

        self.score_label = tk.Label(score_frame, text="North-South: 0 | East-West: 0",
                                    font=('Arial', 14, 'bold'),
                                    fg='white', bg='#0B5345')
        self.score_label.pack()

        info_frame = tk.Frame(self.root, bg='#0B5345')
        info_frame.pack(pady=5)

        self.game_info_label = tk.Label(info_frame, text="Round 1 - Bidding Phase",
                                        font=('Arial', 12),
                                        fg='yellow', bg='#0B5345')
        self.game_info_label.pack()

        self.game_frame = tk.Frame(self.root, bg='#0B5345')
        self.game_frame.pack(expand=True, fill='both', padx=20, pady=20)

        self.setup_card_areas()
        self.setup_bidding_panel()
        self.setup_control_panel()

    def setup_card_areas(self):
        self.north_frame = tk.Frame(self.game_frame, bg='#0B5345')
        self.north_frame.pack(side=tk.TOP, pady=10)

        tk.Label(self.north_frame, text="NORTH",
                 font=('Arial', 12, 'bold'),
                 fg='white', bg='#0B5345').pack()

        self.north_info = tk.Label(self.north_frame, text="Bid: 0 | Tricks: 0",
                                   font=('Arial', 10), fg='white', bg='#0B5345')
        self.north_info.pack()

        self.north_cards_frame = tk.Frame(self.north_frame, bg='#0B5345')
        self.north_cards_frame.pack()

        middle_frame = tk.Frame(self.game_frame, bg='#0B5345')
        middle_frame.pack(expand=True, fill='both')

        self.west_frame = tk.Frame(middle_frame, bg='#0B5345')
        self.west_frame.pack(side=tk.LEFT, fill='y', padx=20)

        tk.Label(self.west_frame, text="WEST",
                 font=('Arial', 12, 'bold'),
                 fg='white', bg='#0B5345').pack()

        self.west_info = tk.Label(self.west_frame, text="Bid: 0 | Tricks: 0",
                                  font=('Arial', 10), fg='white', bg='#0B5345')
        self.west_info.pack()

        self.west_cards_frame = tk.Frame(self.west_frame, bg='#0B5345')
        self.west_cards_frame.pack()

        center_frame = tk.Frame(middle_frame, bg='#0B5345')
        center_frame.pack(side=tk.LEFT, expand=True, fill='both')

        tk.Label(center_frame, text="CURRENT TRICK",
                 font=('Arial', 12, 'bold'),
                 fg='white', bg='#0B5345').pack()

        self.trick_frame = tk.Frame(center_frame, bg='#1B4F72',
                                    relief=tk.SUNKEN, bd=2)
        self.trick_frame.pack(expand=True, fill='both', padx=20, pady=20)

        self.east_frame = tk.Frame(middle_frame, bg='#0B5345')
        self.east_frame.pack(side=tk.RIGHT, fill='y', padx=20)

        tk.Label(self.east_frame, text="EAST",
                 font=('Arial', 12, 'bold'),
                 fg='white', bg='#0B5345').pack()

        self.east_info = tk.Label(self.east_frame, text="Bid: 0 | Tricks: 0",
                                  font=('Arial', 10), fg='white', bg='#0B5345')
        self.east_info.pack()

        self.east_cards_frame = tk.Frame(self.east_frame, bg='#0B5345')
        self.east_cards_frame.pack()

        self.south_frame = tk.Frame(self.game_frame, bg='#0B5345')
        self.south_frame.pack(side=tk.BOTTOM, pady=10)

        tk.Label(self.south_frame, text="SOUTH (YOU)",
                 font=('Arial', 12, 'bold'),
                 fg='white', bg='#0B5345').pack()

        self.south_info = tk.Label(self.south_frame, text="Bid: 0 | Tricks: 0",
                                   font=('Arial', 10), fg='white', bg='#0B5345')
        self.south_info.pack()

        self.south_cards_frame = tk.Frame(self.south_frame, bg='#0B5345')
        self.south_cards_frame.pack()

    def setup_bidding_panel(self):
        self.bidding_frame = tk.Frame(self.root, bg='#2C3E50', relief=tk.RAISED, bd=2)
        self.bidding_frame.pack(side=tk.BOTTOM, fill='x', padx=20, pady=10)

        tk.Label(self.bidding_frame, text="BIDDING",
                 font=('Arial', 14, 'bold'),
                 fg='white', bg='#2C3E50').pack()

        self.current_bid_label = tk.Label(self.bidding_frame, text="Current Player: None",
                                          font=('Arial', 12),
                                          fg='yellow', bg='#2C3E50')
        self.current_bid_label.pack()

        bid_controls = tk.Frame(self.bidding_frame, bg='#2C3E50')
        bid_controls.pack(pady=10)

        tk.Label(bid_controls, text="Tricks:",
                 font=('Arial', 10),
                 fg='white', bg='#2C3E50').grid(row=0, column=0, padx=5)

        self.bid_var = tk.StringVar(value="1")
        bid_combo = ttk.Combobox(bid_controls, textvariable=self.bid_var,
                                 values=["1", "2", "3", "4", "5", "6", "7", "8"],
                                 width=5, state="readonly")
        bid_combo.grid(row=0, column=1, padx=5)

        self.bid_button = tk.Button(bid_controls, text="BID",
                                    command=self.make_bid,
                                    font=('Arial', 10, 'bold'),
                                    bg='#27AE60', fg='white')
        self.bid_button.grid(row=0, column=2, padx=10)

        self.bidding_history_frame = tk.Frame(self.bidding_frame, bg='#2C3E50')
        self.bidding_history_frame.pack(pady=5)

        tk.Label(self.bidding_history_frame, text="Bidding History:",
                 font=('Arial', 10),
                 fg='white', bg='#2C3E50').pack()

        self.history_text = tk.Text(self.bidding_history_frame, height=3, width=60,
                                    font=('Arial', 9), bg='white')
        self.history_text.pack()

    def setup_control_panel(self):
        control_frame = tk.Frame(self.root, bg='#0B5345')
        control_frame.pack(side=tk.BOTTOM, pady=10)

        self.new_round_button = tk.Button(control_frame, text="New Round",
                                          command=self.new_round,
                                          font=('Arial', 12, 'bold'),
                                          bg='#8E44AD', fg='white')
        self.new_round_button.pack(side=tk.LEFT, padx=10)

        self.reset_game_button = tk.Button(control_frame, text="Reset Game",
                                           command=self.reset_game,
                                           font=('Arial', 12, 'bold'),
                                           bg='#C0392B', fg='white')
        self.reset_game_button.pack(side=tk.LEFT, padx=10)

    def new_round(self):
        self.deck = Deck()
        self.deck.shuffle()

        for player in self.players:
            player.hand = []
            player.tricks_won = 0
            player.bid = 0

        for _ in range(13):
            for player in self.players:
                player.add_card(self.deck.deal(1)[0])

        for player in self.players:
            player.sort_hand()

        self.current_player = (self.current_dealer + 1) % 4
        self.bidding_complete = False
        self.passes = 0
        self.bidding_history = []
        self.current_trick = []
        self.lead_suit = None
        self.game_phase = "bidding"

        self.update_display()
        self.update_game_info()
        self.update_bidding_controls()

        if self.current_player != 0:
            self.root.after(1000, self.ai_bid)

    def update_display(self):
        self.clear_card_displays()

        for i, card in enumerate(self.players[0].hand):
            self.create_card_button(card, self.south_cards_frame, i, clickable=True)

        for i in range(1, 4):
            player = self.players[i]
            frame = [None, self.west_cards_frame, self.north_cards_frame, self.east_cards_frame][i]
            for _ in range(len(player.hand)):
                self.create_card_back(frame)

        self.south_info.config(text=f"Bid: {self.players[0].bid} | Tricks: {self.players[0].tricks_won}")
        self.west_info.config(text=f"Bid: {self.players[1].bid} | Tricks: {self.players[1].tricks_won}")
        self.north_info.config(text=f"Bid: {self.players[2].bid} | Tricks: {self.players[2].tricks_won}")
        self.east_info.config(text=f"Bid: {self.players[3].bid} | Tricks: {self.players[3].tricks_won}")

        self.score_label.config(text=f"North-South: {self.scores[0]:.1f} | East-West: {self.scores[1]:.1f}")

    def clear_card_displays(self):
        for frame in [self.south_cards_frame, self.west_cards_frame,
                      self.north_cards_frame, self.east_cards_frame]:
            for widget in frame.winfo_children():
                widget.destroy()

    def create_card_button(self, card, parent, index, clickable=False):
        card_frame = tk.Frame(parent, width=50, height=70,
                              bg='white', relief=tk.RAISED, bd=1)
        card_frame.pack_propagate(False)
        card_frame.pack(side=tk.LEFT, padx=2)

        if clickable and self.game_phase == "playing":
            card_frame.bind("<Button-1>", lambda e, c=card: self.play_card(c))
            card_frame.config(cursor="hand2")

        label = tk.Label(card_frame, text=str(card),
                         font=('Arial', 8, 'bold'),
                         fg=card.get_color(), bg='white')
        label.pack(expand=True)

        if clickable and self.game_phase == "playing":
            label.bind("<Button-1>", lambda e, c=card: self.play_card(c))
            label.config(cursor="hand2")

    def create_card_back(self, parent):
        card_frame = tk.Frame(parent, width=50, height=70,
                              bg='#2C3E50', relief=tk.RAISED, bd=1)
        card_frame.pack_propagate(False)
        card_frame.pack(side=tk.LEFT, padx=2)

        tk.Label(card_frame, text="🂠",
                 font=('Arial', 20),
                 fg='white', bg='#2C3E50').pack(expand=True)

    def update_game_info(self):
        if self.game_phase == "bidding":
            info = f"Round {self.round_number} - Bidding Phase - {self.players[self.current_player].name}'s turn"
        elif self.game_phase == "playing":
            info = f"Round {self.round_number} - Playing Phase - Trump: {self.trump_suit.value}"
        else:
            info = f"Round {self.round_number} - Round Complete"
        self.game_info_label.config(text=info)

    def update_bidding_controls(self):
        if self.game_phase == "bidding" and self.current_player == 0:
            self.bid_button.config(state=tk.NORMAL)
        else:
            self.bid_button.config(state=tk.DISABLED)

    def make_bid(self):
        try:
            bid = int(self.bid_var.get())
            if bid < 1 or bid > 8:
                messagebox.showerror("Invalid Bid", "Bid must be between 1 and 8!")
                return

            self.players[0].bid = bid
            bid_text = f"{self.players[0].name}: {bid}"
            self.bidding_history.append(bid_text)
            self.update_bidding_history()
            self.current_bid_label.config(text=f"Current Player: {self.players[(self.current_player + 1) % 4].name}")

            self.current_player = (self.current_player + 1) % 4
            self.update_bidding_controls()
            self.update_game_info()

            if all(p.bid > 0 for p in self.players):
                self.complete_bidding()
            else:
                self.root.after(1000, self.ai_bid)

        except Exception as e:
            messagebox.showerror("Error", f"Invalid bid: {e}")

    def ai_bid(self):
        if self.bidding_complete:
            return

        player = self.players[self.current_player]
        high_cards = sum(1 for card in player.hand if card.value >= 11)
        spades = sum(1 for card in player.hand if card.suit == Suit.SPADES)
        bid = min(max(1, high_cards // 2 + spades // 3), 8)

        player.bid = bid
        bid_text = f"{player.name}: {bid}"
        self.bidding_history.append(bid_text)
        self.update_bidding_history()
        self.current_bid_label.config(text=f"Current Player: {self.players[(self.current_player + 1) % 4].name}")

        self.current_player = (self.current_player + 1) % 4
        self.update_bidding_controls()
        self.update_game_info()

        if all(p.bid > 0 for p in self.players):
            self.complete_bidding()
        else:
            self.root.after(1000, self.ai_bid)

    def update_bidding_history(self):
        self.history_text.delete(1.0, tk.END)
        for bid in self.bidding_history:
            self.history_text.insert(tk.END, bid + "\n")

    def complete_bidding(self):
        self.bidding_complete = True
        self.game_phase = "playing"
        self.current_player = (self.current_dealer + 1) % 4

        self.update_game_info()
        self.update_display()

        messagebox.showinfo("Bidding Complete",
                            "\n".join(f"{p.name}: {p.bid} tricks" for p in self.players))

        if self.current_player != 0:
            self.root.after(1000, self.ai_play_card)

    def play_card(self, card):
        if self.game_phase != "playing" or self.current_player != 0:
            return

        valid_cards = self.players[0].get_valid_cards(self.lead_suit)
        if card not in valid_cards:
            messagebox.showerror("Invalid Play", "You must follow suit if possible!")
            return

        played_card = self.players[0].play_card(card)
        if played_card:
            self.current_trick.append((0, played_card))
            if self.lead_suit is None:
                self.lead_suit = played_card.suit
            self.display_trick()
            self.update_display()

            if len(self.current_trick) == 4:
                self.root.after(2000, self.evaluate_trick)
            else:
                self.current_player = (self.current_player + 1) % 4
                self.root.after(1500, self.ai_play_card)

    def ai_play_card(self):
        if self.game_phase != "playing":
            return

        player = self.players[self.current_player]
        valid_cards = player.get_valid_cards(self.lead_suit)

        if self.lead_suit:
            same_suit = [c for c in valid_cards if c.suit == self.lead_suit]
            if same_suit:
                card = max(same_suit, key=lambda x: x.value) if random.random() < 0.7 else min(same_suit,
                                                                                               key=lambda x: x.value)
            else:
                spades = [c for c in valid_cards if c.suit == Suit.SPADES]
                card = max(spades, key=lambda x: x.value) if spades and random.random() < 0.6 else random.choice(
                    valid_cards)
        else:
            high_cards = [c for c in valid_cards if c.value >= 11]
            card = random.choice(high_cards) if high_cards and random.random() < 0.5 else random.choice(valid_cards)

        played_card = player.play_card(card)
        if played_card:
            self.current_trick.append((self.current_player, played_card))
            if self.lead_suit is None:
                self.lead_suit = played_card.suit
            self.display_trick()
            self.update_display()

            if len(self.current_trick) == 4:
                self.root.after(2000, self.evaluate_trick)
            else:
                self.current_player = (self.current_player + 1) % 4
                if self.current_player == 0:
                    return
                else:
                    self.root.after(1500, self.ai_play_card)

    def display_trick(self):
        """Display current trick in center with player positions"""
        for widget in self.trick_frame.winfo_children():
            widget.destroy()

        # Create a grid to position cards based on player positions
        positions = ["South", "West", "North", "East"]
        pos_map = {0: (2, 1), 1: (1, 0), 2: (0, 1), 3: (1, 2)}  # Grid positions: (row, col)

        for player_pos, card in self.current_trick:
            row, col = pos_map[player_pos]
            card_frame = tk.Frame(self.trick_frame, width=80, height=100,
                                  bg='white', relief=tk.RAISED, bd=2)
            card_frame.grid_propagate(False)
            card_frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

            tk.Label(card_frame, text=f"{positions[player_pos]}\n{str(card)}",
                     font=('Arial', 10, 'bold'),
                     fg=card.get_color(), bg='white').pack(expand=True)

        # Configure grid to center contents
        self.trick_frame.grid_rowconfigure(0, weight=1)
        self.trick_frame.grid_rowconfigure(1, weight=1)
        self.trick_frame.grid_rowconfigure(2, weight=1)
        self.trick_frame.grid_columnconfigure(0, weight=1)
        self.trick_frame.grid_columnconfigure(1, weight=1)
        self.trick_frame.grid_columnconfigure(2, weight=1)

    def evaluate_trick(self):
        if len(self.current_trick) != 4:
            return

        trump_cards = [(pos, card) for pos, card in self.current_trick if card.suit == self.trump_suit]
        if trump_cards:
            winner_pos, winner_card = max(trump_cards, key=lambda x: x[1].value)
        else:
            lead_cards = [(pos, card) for pos, card in self.current_trick if card.suit == self.lead_suit]
            winner_pos, winner_card = max(lead_cards, key=lambda x: x[1].value)

        self.players[winner_pos].tricks_won += 1
        self.trick_winner = winner_pos

        messagebox.showinfo("Trick Complete",
                            f"{self.players[winner_pos].name} wins the trick with {str(winner_card)}!")

        self.current_trick = []
        self.lead_suit = None
        self.current_player = winner_pos

        for widget in self.trick_frame.winfo_children():
            widget.destroy()

        self.update_display()

        if len(self.players[0].hand) == 0:
            self.root.after(2000, self.complete_round)
        else:
            if self.current_player == 0:
                return
            else:
                self.root.after(1500, self.ai_play_card)

    def complete_round(self):
        self.game_phase = "round_end"

        ns_tricks = self.players[0].tricks_won + self.players[2].tricks_won
        ew_tricks = self.players[1].tricks_won + self.players[3].tricks_won

        ns_score = 0
        ew_score = 0

        for i, player in enumerate(self.players):
            if player.tricks_won >= player.bid:
                score = player.tricks_won * 0.1
            else:
                score = -player.bid
            if i in [0, 2]:
                ns_score += score
            else:
                ew_score += score

        self.scores[0] += ns_score
        self.scores[1] += ew_score

        result_text = (f"Round {self.round_number} Complete!\n"
                       f"North-South: {ns_tricks} tricks, Score: {ns_score:.1f} (Total: {self.scores[0]:.1f})\n"
                       f"East-West: {ew_tricks} tricks, Score: {ew_score:.1f} (Total: {self.scores[1]:.1f})\n\n"
                       f"Bids vs Tricks:\n" +
                       "\n".join(f"{p.name}: Bid {p.bid}, Won {p.tricks_won}" for p in self.players))

        messagebox.showinfo("Round Complete", result_text)

        self.current_dealer = (self.current_dealer + 1) % 4
        self.round_number += 1
        self.update_game_info()
        self.update_display()
        self.new_round_button.config(state=tk.NORMAL)

    def reset_game(self):
        self.current_dealer = 0
        self.round_number = 1
        self.scores = [0, 0]
        self.new_round()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    root = tk.Tk()
    game = BridgeGame(root)
    game.run()