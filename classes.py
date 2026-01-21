import random
import itertools
import json


class GameEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Game):
            return {
                'players': obj.players,
                'num_letters': obj.num_letters,
            }
        if isinstance(obj, Human):
            return {
                'name': obj.name,
                'score': obj.score,
                'letters': obj.letters,
            }
        if isinstance(obj, Computer):
            return {
                'name': obj.name,
                'score': obj.score,
            }
        return super().default(obj)

class SakClass:
    def __init__(self):
        self.letters = [
            ('Α', 12), ('Ε', 8), ('Η', 7), ('Ι', 8), ('Ν', 6), ('Ο', 9), ('Σ', 7), ('Τ', 8),
            ('Κ', 4), ('Π', 4), ('Ρ', 5), ('Υ', 4),
            ('Λ', 3), ('Μ', 3), ('Ο', 3),
            ('Γ', 2), ('Δ', 2),
            ('Β', 1), ('Φ', 1), ('Χ', 1),
            ('Ζ', 1), ('Θ', 1), ('Ξ', 1), ('Ψ', 1),
            (' ', 0), (' ', 0)
        ]
        self.bag = self.randomize_sak()

    def randomize_sak(self):
        sak = []
        for letter, frequency in self.letters:
            for _ in range(frequency):
                sak.append(letter)
        random.shuffle(sak)
        return sak

    def getletters(self, num):
        if num <= len(self.bag):
            letters = self.bag[:num]
            self.bag = self.bag[num:]
            return letters
        else:
            return []

    def putbackletters(self, letters):
        self.bag.extend(letters)
        random.shuffle(self.bag)

    def get_remaining_letters(self):
        return len(self.bag)


class Player:
    def __init__(self, name):
        self.name = name
        self.score = 0

    def __repr__(self, letters):
        return f"Player: {self.name}   Score: {self.score}"

    def calculate_score(self, word):
        letter_points = {
            'Α': 1, 'Ε': 1, 'Η': 1, 'Ι': 1, 'Ν': 1, 'Ο': 1, 'Σ': 1, 'Τ': 1,
            'Κ': 2, 'Π': 2, 'Ρ': 2, 'Υ': 2,
            'Λ': 3, 'Μ': 3, 'Ο': 3,
            'Γ': 4, 'Δ': 4,
            'Β': 8, 'Φ': 8, 'Χ': 8,
            'Ζ': 10, 'Θ': 10, 'Ξ': 10, 'Ψ': 10,
            ' ': 0  # White (wildcard)
        }
        score = 0
        for letter in word:
            score += letter_points.get(letter, 0)
        return score



class Human(Player):
    def __init__(self, name):
        super().__init__(name)
        self.previous_letters = []

    def play(self):
        word = input("Εισαγωγή λέξης: ")
        return word

    def __repr__(self):
        return f"Παίκτης: {self.name}   Σκορ: {self.score}"

    def play(self):
        word = input("Εισαγωγή λέξης: ")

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
        return f"Παίκτης: PC     Σκορ: {self.score}"
    
    def is_valid_word(self, word, letters):
        with open("greek7.txt", "r", encoding="utf-8") as file:
            valid_words = file.read().splitlines()
        return word.upper() in valid_words and self.is_word_possible(word, letters)

    
    def is_word_possible(self, word, letters):
        letters_str = "".join(letters)  # Convert letters list to string
        for char in word:
            if char not in letters_str:
                return False
            letters_str = letters_str.replace(char, '', 1)
        return True
    
    def play(self, letters):
        if self.mode == "MIN Letters":
            return self.play_min_letters(letters)
        elif self.mode == "MAX Letters":
            return self.play_max_letters(letters)
        elif self.mode == "SMART":
            return self.play_smart(letters)

    def play_min_letters(self, letters):
        for num_letters in range(2, 8):
            permutations = itertools.permutations(letters, num_letters)
            for permutation in permutations:
                word = "".join(permutation)
                if self.is_valid_word(word, letters):
                    return word
        return ""

    def play_max_letters(self, letters):
        for num_letters in range(7, 1, -1):
            permutations = itertools.permutations(letters, num_letters)
            for permutation in permutations:
                word = "".join(permutation)
                if self.is_valid_word(word, letters):
                    return word
        return ""

    def play_smart(self, letters):
        max_score = 0
        smart_word = ""
        for num_letters in range(2, 8):
            permutations = itertools.permutations(letters, num_letters)
            for permutation in permutations:
                word = "".join(permutation)
                if self.is_valid_word(word, letters):
                    score = self.calculate_score(word)
                    if score > max_score:
                        max_score = score
                        smart_word = word
        return smart_word

class Game:
    def __init__(self, players, num_letters):
        self.players = players
        self.num_letters = num_letters
        self.sak = SakClass()

    def __repr__(self):
        return f"Game: Players - {', '.join([player.name for player in self.players])}, Number of Letters - {self.num_letters}"

    def setup(self):
        for player in self.players:
            letters = self.sak.getletters(self.num_letters)
            player.letters = letters

    def end(self):
        print("\nΛήξη παιχνιδιού.")
        print("Τελικά σκορ:")
        for player in self.players:
            print(player)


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
                        self.sak.putbackletters(player.previous_letters)  # βάζει τα προηγούμενα γράμματα στο σακουλάκι
                        player.letters = self.sak.getletters(self.num_letters)  # διαλέγει νέα γράμματα για τον παίκτη
                    else:
                        if self.is_valid_word(word, player.letters):
                            score = self.calculate_score(word)
                            player.score += score
                            print(f"Ανταμοίφθηκαν {score} πόντοι!")
                            used_letters = []
                            for letter in word:
                                if letter in player.letters:
                                    player.letters.remove(letter)
                                    used_letters.append(letter)
                            new_letters = self.sak.getletters(len(used_letters))
                            player.letters.extend(new_letters)
                        else:
                            print("Εσφαλμένη λέξη! Δεν ανταμοίφθηκαν πόντοι.")

                else:
                    word = player.play(player.letters)

                    if word.lower() == "p":
                        print(f"{player.name} έκανε pass.")
                        self.sak.putbackletters(player.letters)
                        player.letters = self.sak.getletters(self.num_letters)
                    else:
                        if self.is_valid_word(word, player.letters):
                            score = self.calculate_score(word)
                            player.score += score
                            player.word_played = word
                            print(f"{player.name} διάλεξε τη λέξη: {player.word_played}")
                            print(f"Ανταμοίφθηκαν {score} πόντοι!")
                            used_letters = []
                            for letter in word:
                                if letter in player.letters:
                                    player.letters.remove(letter)
                                    used_letters.append(letter)
                            new_letters = self.sak.getletters(len(used_letters))
                            player.letters.extend(new_letters)
                        else:
                            print("Εσφαλμένη λέξη! Δεν ανταμοίφθηκαν πόντοι.")

    def save_game_data(data):
        with open("game_data.json", "w") as file:
            json.dump(data, file, cls=GameEncoder)

    def is_valid_word(self, word, letters):
        word = word.upper()
        for letter in word:
            if letter not in letters:
                return False
        with open("greek7.txt", "r", encoding="utf-8") as file:
            valid_words = file.read().splitlines()
        return word in valid_words

    def calculate_score(self, word):
        letter_points = {
            'Α': 1, 'Ε': 1, 'Η': 1, 'Ι': 1, 'Ν': 1, 'Ο': 1, 'Σ': 1, 'Τ': 1,
            'Κ': 2, 'Π': 2, 'Ρ': 2, 'Υ': 2,
            'Λ': 3, 'Μ': 3, 'Γ': 3,
            'Δ': 4, 'Φ': 8, 'Χ': 8,
            'Ζ': 10, 'Θ': 10, 'Ξ': 10, 'Ψ': 10,
            ' ': 0  # White (wildcard)
        }
        score = 0
        for letter in word:
            score += letter_points.get(letter, 0)
        return score

    def __str__(self):
        return f"Game(players={self.players}, num_letters={self.num_letters})"
