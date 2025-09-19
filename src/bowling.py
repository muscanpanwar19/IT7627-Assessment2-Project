
class BowlingGame:
    """Bowling scoring engine with strict validation for frames 1–9 and 10th-frame rules."""
 
    def __init__(self):
        self.rolls = []
 
    # ---------- Validation helpers ----------
    def is_game_complete(self) -> bool:
        """Detect if 10 frames are already complete based on current rolls."""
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
            if frame == 9:  # 10th frame reached
                # i now points to start of next frame (or end)
                # Figure out 10th rolls actually made:
                # last two indexes of 10th frame are i-1 and i-2 depending on strike/spare/open
                # We’ll compute from the tail instead using splitting logic in validator.
                # Fall back to validator logic by reconstructing a view:
                return self._tenth_is_complete()
        return True
 
    def _split_frames(self, rolls):
        """
        Build the first 9 frames from the roll list; return (frames, tenth_remainder).
        A frame is [10] for strike or [a,b] for open/spare; may be [] or [a] if incomplete.
        """
        frames = []
        i = 0
        for _ in range(9):
            if i >= len(rolls):
                return frames, []
            # strike
            if rolls[i] == 10:
                frames.append([10])
                i += 1
                continue
            # first roll present, maybe second
            if i + 1 < len(rolls):
                frames.append([rolls[i], rolls[i + 1]])
                i += 2
            else:
                frames.append([rolls[i]])
                i += 1
        tenth = rolls[i:]
        return frames, tenth
 
    def _tenth_is_complete(self) -> bool:
        """Return True if the 10th frame is complete under current rolls."""
        frames, tenth = self._split_frames(self.rolls)
        if len(frames) < 9:
            return False  # not even at the 10th yet
        r = list(tenth)
        if len(r) < 2:
            return False
        first = r[0]
        second = r[1]
        if first == 10:
            # strike on first ball: needs two bonus rolls
            return len(r) >= 3
        if first + second < 10:
            # open: exactly two rolls, no third
            return True
        if first + second == 10:
            # spare: needs exactly one bonus to complete
            return len(r) >= 3
        # invalid sums (blocked by validator), treat as incomplete here
        return False
 
    def _game_over(self, rolls):
        """Same as _tenth_is_complete but accepts a custom rolls list."""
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
        Validate current rolls:
        - Frames 1–9: second roll cannot make sum > 10 (if not strike).
        - 10th: first two cannot exceed 10 unless first is strike; allow third only on spare/strike;
                if first is strike and second not strike, then second+third ≤ 10.
        """
        i = 0
        for frame in range(1, 11):
            if i >= len(self.rolls):
                return
            if frame < 10:
                # frames 1..9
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
                # 10th frame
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
 
                # If first was strike and second isn't, enforce second+third ≤ 10
                if r1 == 10 and r2 is not None and r2 != 10 and r3 is not None:
                    if r2 + r3 > 10:
                        raise ValueError("In 10th: after strike, second+third cannot exceed 10")
                return  # end after 10th validation
 
    # ---------- Public API ----------
    def roll(self, pins: int):
        """Record a roll with validation; raises ValueError on illegal input/state."""
        if not isinstance(pins, int):
            raise ValueError("Pins must be an integer")
        if pins < 0 or pins > 10:
            raise ValueError("Pins must be between 0 and 10")
 
        if self._game_over(self.rolls):
            raise ValueError("Game already complete")
 
        self.rolls.append(pins)
        self._validate_current_state()
 
    def score(self) -> int:
        """Compute the total score for up to 10 frames."""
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
                else:        # open
                    score += s
                i += 2
        return score
