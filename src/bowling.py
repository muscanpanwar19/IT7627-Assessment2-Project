class BowlingGame:

    """

    Bowling scoring engine with strict validation for frames 1–9 and 10th-frame rules.
 
    This class supports:

    - Recording rolls with validation (`roll`).

    - Detecting when the game is complete (`is_game_complete`).

    - Computing the total score (`score`).

    """
 
    def __init__(self):

        """Initialize a new game with an empty roll list."""

        self.rolls = []
 
    # ---------- Validation helpers ----------
 
    def is_game_complete(self) -> bool:

        """

        Detect if 10 frames are already complete based on current rolls.
 
        Returns:

            bool: True if the game has 10 complete frames, False otherwise.

        """

        i = 0

        for frame in range(10):

            if i >= len(self.rolls):

                return False

            if self.rolls[i] == 10:  # strike

                i += 1

            else:

                if i + 1 >= len(self.rolls):

                    return False

                i += 2

            if frame == 9:

                return self._tenth_is_complete()

        return True
 
    def _split_frames(self, rolls):

        """

        Build the first 9 frames from the roll list.
 
        Args:

            rolls (list[int]): List of all rolls.
 
        Returns:

            tuple: (frames, tenth_remainder)

                - frames (list[list[int]]): First 9 frames.

                - tenth_remainder (list[int]): Remaining rolls in the 10th frame.

        """

        frames = []

        i = 0

        for _ in range(9):

            if i >= len(rolls):

                return frames, []

            if rolls[i] == 10:

                frames.append([10])

                i += 1

                continue

            if i + 1 < len(rolls):

                frames.append([rolls[i], rolls[i + 1]])

                i += 2

            else:

                frames.append([rolls[i]])

                i += 1

        tenth = rolls[i:]

        return frames, tenth
 
    def _tenth_is_complete(self) -> bool:

        """

        Return True if the 10th frame is complete under current rolls.
 
        Returns:

            bool: True if the 10th frame is complete, False otherwise.

        """

        frames, tenth = self._split_frames(self.rolls)

        if len(frames) < 9:

            return False

        r = list(tenth)

        if len(r) < 2:

            return False

        first = r[0]

        second = r[1]

        if first == 10:

            return len(r) >= 3

        if first + second < 10:

            return True

        if first + second == 10:

            return len(r) >= 3

        return False
 
    def _game_over(self, rolls):

        """

        Check if the game is complete given a custom list of rolls.
 
        Args:

            rolls (list[int]): Roll sequence to evaluate.
 
        Returns:

            bool: True if the game is over, False otherwise.

        """

        frames, tenth = self._split_frames(rolls)

        if len(frames) < 9:

            return False

        r = list(tenth)

        if len(r) < 2:

            return False

        first = r[0]

        second = r[1]

        if first == 10:

            return len(r) >= 3

        if first + second < 10:

            return True

        if first + second == 10:

            return len(r) >= 3

        return False
 
    def _validate_current_state(self):

        """

        Validate the current roll sequence.
 
        Rules:

        - Frames 1–9: second roll cannot make sum > 10 (unless strike).

        - 10th frame:

            * First two cannot exceed 10 unless the first is a strike.

            * Third roll allowed only if spare/strike achieved.

            * If strike then non-strike second, enforce second+third ≤ 10.
 
        Raises:

            ValueError: If any roll combination violates rules.

        """

        i = 0

        for frame in range(1, 11):

            if i >= len(self.rolls):

                return

            if frame < 10:

                if self.rolls[i] == 10:

                    i += 1

                else:

                    if i + 1 < len(self.rolls):

                        if self.rolls[i] + self.rolls[i + 1] > 10:

                            raise ValueError("Frame total cannot exceed 10")

                        i += 2

                    else:

                        return

            else:

                r1 = self.rolls[i] if i < len(self.rolls) else None

                r2 = self.rolls[i + 1] if i + 1 < len(self.rolls) else None

                r3 = self.rolls[i + 2] if i + 2 < len(self.rolls) else None
 
                if r1 is None:

                    return

                if r2 is not None and r1 != 10 and r1 + r2 > 10:

                    raise ValueError("Tenth frame first two rolls cannot exceed 10")
 
                allow_third = (r1 == 10) or (r2 is not None and r1 + r2 == 10)

                if r3 is not None and not allow_third:

                    raise ValueError("No third roll allowed in 10th frame")
 
                if r1 == 10 and r2 is not None and r2 != 10 and r3 is not None:

                    if r2 + r3 > 10:

                        raise ValueError("In 10th: after strike, second+third cannot exceed 10")

                return
 
    # ---------- Public API ----------
 
    def roll(self, pins: int):

        """

        Record a roll with validation.
 
        Args:

            pins (int): Number of pins knocked down (0–10).
 
        Raises:

            ValueError: If input is invalid or game is already complete.

        """

        if not isinstance(pins, int):

            raise ValueError("Pins must be an integer")

        if pins < 0 or pins > 10:

            raise ValueError("Pins must be between 0 and 10")
 
        if self._game_over(self.rolls):

            raise ValueError("Game already complete")
 
        self.rolls.append(pins)

        self._validate_current_state()
 
    def score(self) -> int:

        """

        Compute the total score for the game (up to 10 frames).
 
        Returns:

            int: Total score across all frames.

        """

        score = 0

        i = 0

        for frame in range(10):

            r0 = self.rolls[i]

            if r0 == 10:  # strike

                score += 10 + self.rolls[i + 1] + self.rolls[i + 2]

                i += 1

            else:

                r1 = self.rolls[i + 1]

                s = r0 + r1

                if s == 10:  # spare

                    score += 10 + self.rolls[i + 2]

                else:  # open frame

                    score += s

                i += 2

        return score

 