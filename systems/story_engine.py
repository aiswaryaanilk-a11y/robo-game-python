"""
Story Engine - tracks narrative state, flags, and progression
"""


class StoryEngine:
    def __init__(self):
        self.flags = {}
        self.current_level = 0
        self.completed_levels = []
        self.puzzle_solves = []
        self.events_triggered = set()

        # Story data
        self.level_intros = {
            0: {
                "title": "Level 1: The Slum",
                "text": "You wake in the ruins of what was once a city.\nA strange robot hovers nearby, watching you.\n\"I am ARIA,\" it says. \"I will not harm you.\"\n\"We must find the others. Follow me.\"",
                "speaker": "ARIA",
            },
            1: {
                "title": "Level 2: The Desert",
                "text": "Beyond the slum lies a vast desert of broken metal.\nHeat shimmers over rusted hulks of old machines.\nARIA: \"Life signs detected, 4 kilometers east.\"\n\"We must cross. Watch for patrols.\"",
                "speaker": "ARIA",
            },
            2: {
                "title": "Level 3: The Beach",
                "text": "The coast. Once a resort. Now a graveyard of ships.\nARIA: \"I detect a signal... broadcasting.\"\n\"Someone is alive out there. A radio transmitter.\"\n\"We must power it up to find them.\"",
                "speaker": "ARIA",
            },
            3: {
                "title": "Level 4: The Battlefield",
                "text": "The final frontier. The original battleground.\nWhere robots first turned on their creators.\nARIA: \"My sensors are... disturbed. Something large.\"\n\"The command unit is here. BOVINUS-9000.\"\n\"If we destroy it, the other robots go offline.\"",
                "speaker": "ARIA",
            },
        }

        self.level_outros = {
            0: "The path opens. The slum falls behind.\nYou survived. ARIA stayed by your side.\n\"Your kind is more resilient than my data suggested,\" she notes.",
            1: "The desert crossing complete.\nIn the distance, the sound of waves.\nARIA: \"The life signs are stronger now. We are close.\"",
            2: "The radio crackles to life.\nA voice — human — from somewhere inland.\n\"Is anyone out there? We are alive. We are waiting.\"\nARIA: \"Coordinates locked. But... something blocks the way.\"",
            3: "BOVINUS-9000 falls.\nThe sky goes quiet. The robots stop moving.\nThen: a beam of light from above. The cow hovers upward.\nARIA: \"I... did not anticipate this outcome.\"\nThe humans emerge from their shelters, blinking in the light.\nYou did it. Humanity survives.",
        }

    def set_flag(self, flag, value=True):
        self.flags[flag] = value

    def get_flag(self, flag, default=False):
        return self.flags.get(flag, default)

    def trigger_event(self, event_id):
        if event_id not in self.events_triggered:
            self.events_triggered.add(event_id)
            return True
        return False

    def complete_level(self, level_id):
        if level_id not in self.completed_levels:
            self.completed_levels.append(level_id)

    def solve_puzzle(self, puzzle_id):
        if puzzle_id not in self.puzzle_solves:
            self.puzzle_solves.append(puzzle_id)

    def get_intro(self, level):
        return self.level_intros.get(level, {})

    def get_outro(self, level):
        return self.level_outros.get(level, "")
