"""
AI System - rule-based AI for enemies and companion
"""
import math
import random


class RuleBasedAI:
    """Simple rule-based AI with state machine."""

    STATES = ["idle", "patrol", "alert", "chase", "attack", "retreat", "stun"]

    def __init__(self, config=None):
        self.state = "patrol"
        self.config = config or {}
        self.detect_range = config.get("detect_range", 250)
        self.attack_range = config.get("attack_range", 60)
        self.retreat_hp_pct = config.get("retreat_hp_pct", 0.2)
        self.memory = {}  # Stores last known player position

    def decide(self, self_pos, self_hp, self_max_hp, player_pos, player_visible):
        """
        Returns a dict with:
          - state: new state
          - move_dir: -1, 0, 1
          - should_attack: bool
          - should_jump: bool
        """
        dist = math.dist(self_pos, player_pos)
        hp_ratio = self_hp / self_max_hp if self_max_hp > 0 else 1

        # Update memory
        if player_visible:
            self.memory["last_player_pos"] = player_pos
            self.memory["frames_since_seen"] = 0
        else:
            self.memory["frames_since_seen"] = self.memory.get("frames_since_seen", 0) + 1

        frames_lost = self.memory.get("frames_since_seen", 999)

        # State transitions
        if hp_ratio < self.retreat_hp_pct and self.config.get("can_retreat", False):
            self.state = "retreat"
        elif dist < self.attack_range and player_visible:
            self.state = "attack"
        elif dist < self.detect_range and player_visible:
            self.state = "chase"
        elif frames_lost < 120 and "last_player_pos" in self.memory:
            self.state = "alert"  # Go to last known position
        elif self.state not in ("patrol", "idle"):
            self.state = "patrol"

        # Decide movement
        move_dir = 0
        should_attack = False
        should_jump = False

        dx = player_pos[0] - self_pos[0]
        if "last_player_pos" in self.memory:
            ldx = self.memory["last_player_pos"][0] - self_pos[0]

        if self.state == "chase":
            move_dir = 1 if dx > 0 else -1
        elif self.state == "alert":
            if abs(ldx) > 20:
                move_dir = 1 if ldx > 0 else -1
        elif self.state == "patrol":
            move_dir = self.memory.get("patrol_dir", 1)
            # Reverse at interval
            self.memory["patrol_timer"] = self.memory.get("patrol_timer", 0) + 1
            if self.memory["patrol_timer"] > 120:
                self.memory["patrol_dir"] = -self.memory.get("patrol_dir", 1)
                self.memory["patrol_timer"] = 0
        elif self.state == "attack":
            should_attack = True
            if random.random() < 0.01:
                should_jump = True
        elif self.state == "retreat":
            move_dir = -1 if dx > 0 else 1  # Run away

        return {
            "state": self.state,
            "move_dir": move_dir,
            "should_attack": should_attack,
            "should_jump": should_jump,
        }


class CompanionAI:
    """ARIA's hint/reaction system."""

    def __init__(self):
        self.hints = {
            "slum_puzzle1": "The code panel needs a mathematical answer. Use the number keys!",
            "slum_puzzle2": "Get three in a row to beat the AI. Try to control the center!",
            "desert_puzzle1": "The pattern repeats! Look at the shapes AND colors together.",
            "desert_puzzle2": "Something is missing from the schematic. Look carefully!",
            "beach_puzzle1": "Connect the power nodes in order: source → switches → relay → targets.",
            "beach_puzzle2": "Drop your pieces to get four in a row. Block the AI first!",
            "battlefield_boss": "Attack when it recovers from a slam! Avoid the laser sweep!",
            "generic_enemy": "These robots patrol in set patterns. Watch their paths!",
            "low_health": "Your health is low! Avoid enemies until you find a health pack.",
            "stuck": "Check the walls - some have hidden panels. Press Z near them to interact!",
        }

    def get_context_hint(self, context):
        return self.hints.get(context, "Use Z to attack, SPACE to jump, arrow keys to move.")

    def generate_observation(self, player_hp_pct, nearby_enemies, puzzle_active):
        """Generate a relevant observation based on game state."""
        if player_hp_pct < 0.3:
            return "Warning: your biological unit is critically damaged!"
        if puzzle_active:
            return "Focus on the puzzle. I'll watch for threats."
        if nearby_enemies > 2:
            return "Multiple hostiles! Try to fight them one at a time."
        if nearby_enemies == 0:
            return "Area clear. Explore and look for interactive panels."
        return None
