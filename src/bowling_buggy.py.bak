class BowlingGame:
    def __init__(self):
        self.rolls = []

    def roll(self, pins):
        self.rolls.append(pins)

    def score(self):
        result = 0
        roll_index = 0
        for frame in range(10):
            if self.rolls[roll_index] == 10:
                result += 10 + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
                roll_index += 1
            elif self.rolls[roll_index] + self.rolls[roll_index + 1] == 10:
                result += 10 + self.rolls[roll_index + 2]
                roll_index += 2
            else:
                result += self.rolls[roll_index] + self.rolls[roll_index + 1]
                roll_index += 2
        return result
