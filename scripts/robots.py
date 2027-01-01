"""Offline robots checks for OPBC collectors. No network requests."""
from dataclasses import dataclass
import re
from urllib.parse import unquote, urlsplit


@dataclass(frozen=True)
class Decision:
    allowed: bool
    delay: float
    rule: str = ""


def groups(text):
    agents, rules = [], []
    for raw in text.lstrip("\ufeff").splitlines():
        key, sep, value = raw.partition("#")[0].partition(":")
        if not sep:
            continue
        key, value = key.strip().lower(), value.strip()
        if key == "user-agent":
            if rules:
                yield agents, rules
                agents, rules = [], []
            agents.append(value.lower())
        elif agents and key in {"allow", "disallow", "crawl-delay", "request-rate", "content-signal"}:
            rules.append((key, value))
    if agents:
        yield agents, rules


def _matches(pattern, target):
    """Match literal segments without interpreting untrusted paths as regexes."""
    fixed_end = pattern.endswith("$")
    parts = pattern.removesuffix("$").split("*")
    if len(parts) == 1:
        return target == parts[0] if fixed_end else target.startswith(parts[0])
    if not target.startswith(parts[0]):
        return False
    pos = len(parts[0])
    for segment in parts[1:-1]:
        index = target.find(segment, pos)
        if index < 0:
            return False
        pos = index + len(segment)
    return target.endswith(parts[-1], pos) if fixed_end else parts[-1] in target[pos:]


def review(text, url, agents=("OPBCResearch", "OPBC", "ChatGPT-User", "GPTBot", "OAI-SearchBot")):
    """Check every applicable group for each agent. Return the longest delay in seconds."""
    if not agents or re.search(r"<(?:!doctype\s+html|html|body)\b", text, re.I):
        return Decision(False, 0, "invalid robots response or missing agent")
    parts = urlsplit(url)
    target = (parts.path or "/") + ("?" + parts.query if parts.query else "")
    parsed = list(groups(text))
    default = [rules for names, rules in parsed if "*" in names]
    # Some hosts put the delay above the first agent. Honor the longest
    # explicit pause anywhere in the file, even when groups are malformed.
    delay = max((float(value) for value in re.findall(
        r"(?im)^\s*crawl-delay\s*:\s*(\d+(?:\.\d+)?)", text
    )), default=0.0)
    for agent in agents:
        selected = [rules for names, rules in parsed if agent.lower() in names] or default
        matches = [(0, True, "")]
        for rules in selected:
            for key, value in rules:
                if not value:
                    continue
                if key == "content-signal":
                    if re.search(r"ai-input\s*=\s*no", value, re.I):
                        return Decision(False, delay, value)
                elif key == "crawl-delay":
                    continue
                elif key == "request-rate":
                    rate = re.fullmatch(r"(\d+)\s*/\s*(\d+)", value)
                    if rate and int(rate[1]):
                        delay = max(delay, int(rate[2]) / int(rate[1]))
                else:
                    path = value.removesuffix("$")
                    if _matches(value, target) or _matches(value, unquote(target)):
                        matches.append((len(path.replace("*", "").encode()), key == "allow", value))
        # Prefer the stricter rule on a tie, including a bare wildcard.
        _, allowed, rule = max(matches, key=lambda item: (item[0], not item[1]))
        if not allowed:
            return Decision(False, delay, agent + " disallowed by " + rule)
    return Decision(True, delay)
