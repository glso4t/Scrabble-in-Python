# -*- coding: utf-8 -*-
# classes.py
import random
import itertools
import json
from collections import Counter

DICT_PATH = "greek7.txt"
SAVE_PATH = "game_data.json"

# Ένας κοινός πίνακας πόντων για όλους (Game/Player/Computer)
LETTER_POINTS = {
    'Α': 1, 'Ε': 1, 'Η': 1, 'Ι': 1, 'Ν': 1, 'Ο': 1, 'Σ': 1, 'Τ': 1,
    'Κ': 2, 'Π': 2, 'Ρ': 2, 'Υ': 2,
    'Λ': 3, 'Μ': 3, 'Ω': 3,
    'Γ': 4, 'Δ': 4,
    'Β': 8, 'Φ': 8, 'Χ': 8,
    'Ζ': 10, 'Θ': 10, 'Ξ': 10, 'Ψ': 10,
    ' ': 0,  # blank
}

def load_valid_words(path=DICT_PATH):
    with open(path, "r", encoding="utf-8") as f:
        # set για O(1) lookup
        return set(line.strip().upper() for line in f if line.strip())

VALID_WORDS = load_valid_words()

def can_form_word(word: str, rack_letters: list[str]) -> bool:
    """
    Ελέγχει ΠΛΗΘΟΣ γραμμάτων και επιτρέπει blanks (' ') σαν wildcard.
    """
    word = word.strip().upper()
    rack = Counter(rack_letters)
    needed = Counter(word)

    blanks = rack.get(' ', 0)

    for ch, cnt in needed.items():
        have = rack.get(ch, 0)
        if have >= cnt:
            continue
        # λείπουν (cnt - have) γράμματα -> κάλυψε με blanks
        missing = cnt - have
        blanks -= missing
        if blanks < 0:
            return False

    return True


class GameEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Game):
            return {'players': obj.players, 'num_letters': obj.num_letters}
        if isinstance(obj, Human):
            return {'name': obj.name, 'score': obj.score, 'letters': obj.letters}
        if isinstance(obj, Computer):
            return {'name': obj.name, 'score': obj.score, 'letters': obj.letters, 'mode': obj.mode}
        return super().default(obj)


class SakClass:
    def __init__(self):
        # Προσοχή: είχες 2 blanks με συχνότητα 0 -> δεν εμφανίζονταν ποτέ.
        # Επίσης είχες διπλό 'Ο'. Αν ήθελες 'Ω', το διορθώνω εδώ.
        self.letters = [
            ('Α', 12), ('Ε', 8), ('Η', 7), ('Ι', 8), ('Ν', 6), ('Ο', 9), ('Σ', 7), ('Τ', 8),
            ('Κ', 4), ('Π', 4), ('Ρ', 5), ('Υ', 4),
            ('Λ', 3), ('Μ', 3), ('Ω', 3),
            ('Γ', 2), ('Δ', 2),
            ('Β', 1), ('Φ', 1), ('Χ', 1),
            ('Ζ', 1), ('Θ', 1), ('Ξ', 1), ('Ψ', 1),
            (' ', 2),  # 2 blanks
        ]
        self.bag = self.randomize_sak()

    def randomize_sak(self):
        sak = []
        for letter, frequency in self.letters:
            sak.extend([letter] * frequency)
        random.shuffle(sak)
        return sak

    def getletters(self, num):
        num = max(0, int(num))
        letters = self.bag[:num]
        self.bag = self.bag[num:]
        return letters

    def putbackletters(self, letters):
        self.bag.extend(letters)
        random.shuffle(self.bag)

    def get_remaining_letters(self):
        return len(self.bag)


class Player:
    def __init__(self, name):
        self.name = name
        self.score = 0
        self.letters = []

    def __repr__(self):
        return f"Παίκτης: {self.name}   Σκορ: {self.score}"

    def calculate_score(self, word):
        word = word.strip().upper()
        return sum(LETTER_POINTS.get(ch, 0) for ch in word)


class Human(Player):
    def __init__(self, name):
        super().__init__(name)
        self.previous_letters = []

    def play(self):
        word = input("Εισαγωγή λέξης (p=pass, q=quit): ").strip()
        if word.lower() == "p":
            self.previous_letters = self.letters.copy()
            self.letters = []
            return "p"
        return word


class Computer(Player):
    def __init__(self, name, mode):
        super().__init__(name)
        self.mode = mode
        self.word_played = ""

    def __repr__(self):
        return f"Παίκτης: {self.name} (PC)   Σκορ: {self.score}"

    def is_valid_word(self, word, letters):
        w = word.strip().upper()
        if w not in VALID_WORDS:
            return False
        return can_form_word(w, letters)

    def play(self, letters):
        if self.mode == "MIN Letters":
            return self.play_min_letters(letters)
        elif self.mode == "MAX Letters":
            return self.play_max_letters(letters)
        elif self.mode == "SMART":
            return self.play_smart(letters)
        return "p"

    def play_min_letters(self, letters):
        for num_letters in range(2, 8):
            for permutation in itertools.permutations(letters, num_letters):
                word = "".join(permutation)
                if self.is_valid_word(word, letters):
                    return word
        return "p"

    def play_max_letters(self, letters):
        for num_letters in range(7, 1, -1):
            for permutation in itertools.permutations(letters, num_letters):
                word = "".join(permutation)
                if self.is_valid_word(word, letters):
                    return word
        return "p"

    def play_smart(self, letters):
        max_score = -1
        best = "p"
        for num_letters in range(2, 8):
            for permutation in itertools.permutations(letters, num_letters):
                word = "".join(permutation)
                if self.is_valid_word(word, letters):
                    score = self.calculate_score(word)
                    if score > max_score:
                        max_score = score
                        best = word
        return best


class Game:
    def __init__(self, players, num_letters):
        self.players = players
        self.num_letters = num_letters
        self.sak = SakClass()

    def setup(self):
        for player in self.players:
            player.letters = self.sak.getletters(self.num_letters)

    def end(self):
        print("\nΛήξη παιχνιδιού.")
        print("Τελικά σκορ:")
        for player in self.players:
            print(player)

    def save_game_data(self, path=SAVE_PATH):
        with open(path, "w", encoding="utf-8") as file:
            json.dump(self, file, ensure_ascii=False, cls=GameEncoder, indent=2)

    def is_valid_word(self, word, letters):
        w = word.strip().upper()
        if w not in VALID_WORDS:
            return False
        return can_form_word(w, letters)

    def calculate_score(self, word):
        w = word.strip().upper()
        return sum(LETTER_POINTS.get(ch, 0) for ch in w)

    def _consume_letters_and_refill(self, player, word):
        # αφαιρεί letters (με σωστό πλήθος) και συμπληρώνει από το σακουλάκι
        word = word.strip().upper()

        # Χειρισμός blanks: αν λείπει γράμμα, “καίμε” ένα blank.
        rack = Counter(player.letters)
        used = []

        for ch in word:
            if rack.get(ch, 0) > 0:
                rack[ch] -= 1
                used.append(ch)
            else:
                rack[' '] -= 1
                used.append(' ')  # κάηκε blank

        # ξαναφτιάχνουμε τη λίστα γραμμάτων του παίκτη από το Counter
        new_letters_list = []
        for ch, cnt in rack.items():
            new_letters_list.extend([ch] * cnt)
        player.letters = new_letters_list

        # refill
        drawn = self.sak.getletters(len(used))
        player.letters.extend(drawn)

    def run(self):
        while self.sak.get_remaining_letters() >= self.num_letters:
            for player in self.players:
                print("*******************************************")
                print(f"\n***  Παίκτης: {player.name}  ***  Σκορ: {player.score} ***")
                print(f">>>Γράμματα: {player.letters}")

                if isinstance(player, Human):
                    word = player.play()

                    if word.lower() == "q":
                        self.end()
                        return

                    if word.lower() == "p":
                        print(f"{player.name} έκανε pass.")
                        self.sak.putbackletters(player.previous_letters)
                        player.letters = self.sak.getletters(self.num_letters)
                        continue

                    if self.is_valid_word(word, player.letters):
                        score = self.calculate_score(word)
                        player.score += score
                        print(f"Έγκυρη λέξη. +{score} πόντοι!")
                        self._consume_letters_and_refill(player, word)
                    else:
                        print("Εσφαλμένη λέξη (είτε δεν υπάρχει στο λεξικό είτε δεν φτιάχνεται από τα γράμματα).")

                else:
                    word = player.play(player.letters)

                    if word.lower() == "p":
                        print(f"{player.name} έκανε pass.")
                        self.sak.putbackletters(player.letters)
                        player.letters = self.sak.getletters(self.num_letters)
                        continue

                    if self.is_valid_word(word, player.letters):
                        score = self.calculate_score(word)
                        player.score += score
                        player.word_played = word.strip().upper()
                        print(f"{player.name} διάλεξε: {player.word_played}")
                        print(f"+{score} πόντοι!")
                        self._consume_letters_and_refill(player, word)
                    else:
                        # αν για κάποιο λόγο δεν βγαίνει έγκυρη, κάνε pass
                        print(f"{player.name} δεν βρήκε έγκυρη λέξη -> pass.")
                        self.sak.putbackletters(player.letters)
                        player.letters = self.sak.getletters(self.num_letters)
