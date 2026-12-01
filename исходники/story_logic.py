"""Логика истории: флаги, подстановка значений и выбор финала."""

import re

from story import DEFAULT_ENDING, ENDING_RULES

# {если:флаг|да|нет} и {если:флаг>=2|да|нет}
PLACEHOLDER = re.compile(r"\{если:([a-z_]+)(?:([><]=?)(\d+))?\|([^|{}]*)\|([^|{}]*)\}")


class StoryState:
    def __init__(self, script, start_node):
        self.script = script
        self.node_id = start_node
        self.flags = {}
        self.visited = []

    # --- флаги ---

    def apply(self, effects):
        for effect in effects or []:
            name, _, delta = effect.partition("+")
            if delta:
                self.flags[name] = self.flags.get(name, 0) + int(delta)
            else:
                self.flags[name] = True

    def value(self, name):
        return self.flags.get(name, 0)

    def check(self, condition):
        if " OR " in condition:
            return any(self.check(part) for part in condition.split(" OR "))
        for part in condition.split(" AND "):
            for op in (">=", "<=", "=="):
                if op in part:
                    name, _, number = part.partition(op)
                    current, target = self.value(name), int(number)
                    ok = {
                        ">=": current >= target,
                        "<=": current <= target,
                        "==": current == target,
                    }[op]
                    if not ok:
                        return False
                    break
            else:
                if not self.value(part):
                    return False
        return True

    # --- переходы ---

    def advance(self):
        target = self.node().get("next")
        return self.go(target) if target else False

    def go(self, target):
        if target not in self.script:
            return False
        node = self.script[target]
        if node.get("ending_by_flags"):
            target = self.pick_ending()
        self.node_id = target
        self.visited.append(target)
        return True

    def pick_ending(self):
        for ending, condition in ENDING_RULES:
            if self.check(condition):
                return ending
        return DEFAULT_ENDING

    def node(self):
        return self.script[self.node_id]

    def is_ending(self):
        return not self.node()["choices"] and not self.node().get("next")

    def is_narration(self):
        return bool(self.node().get("narration"))

    def text(self):
        return PLACEHOLDER.sub(self._substitute, self.node()["text"])

    def _substitute(self, match):
        name, op, number, yes, no = match.groups()
        if op:
            return yes if self.check(f"{name}{op}{number}") else no
        return yes if self.value(name) else no
