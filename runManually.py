#!/usr/bin/env python3
"""Manual Java/Python microservice architecture and design-pattern explorer."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from catalog import CatalogError, PatternCatalog
from latest_updates import check_latest_updates, format_latest_updates
from live_debugger import run_java, run_python
from snippets.languages import LANGUAGE_LABELS, LANGUAGE_SNIPPETS, snippet

BACK = "__back__"
EXIT = "__exit__"
USE_COLOR = bool(
    sys.stdout.isatty() and "NO_COLOR" not in os.environ
    and os.environ.get("TERM") != "dumb"
)
COLORS = {
    "reset": "\033[0m", "bold": "\033[1m", "dim": "\033[2m",
    "cyan": "\033[96m", "green": "\033[92m", "yellow": "\033[93m",
    "red": "\033[91m", "magenta": "\033[95m", "blue": "\033[94m",
}


def paint(text: str, *styles: str) -> str:
    if not USE_COLOR:
        return text
    return "".join(COLORS.get(style, "") for style in styles) + text + COLORS["reset"]


def heading(title: str) -> None:
    rule = "=" * min(92, max(52, len(title) + 8))
    print("\n" + paint(rule, "cyan", "dim"))
    print(paint(title, "cyan", "bold"))
    print(paint(rule, "cyan", "dim"))


def menu(title: str, choices: list[tuple[str, Any]], *, back: bool = True) -> Any:
    heading(title)
    for index, (label, _) in enumerate(choices, 1):
        print(f"{paint(str(index), 'green', 'bold')}. {label}")
    if back:
        print(f"{paint('B', 'yellow', 'bold')}. Back")
    print(f"{paint('0', 'red', 'bold')}. Exit")
    while True:
        try:
            selected = input(paint("Select: ", "bold")).strip()
        except (EOFError, KeyboardInterrupt):
            return EXIT
        if selected == "0":
            return EXIT
        if back and selected.lower() in {"b", "back"}:
            return BACK
        if selected.isdigit() and 1 <= int(selected) <= len(choices):
            return choices[int(selected) - 1][1]
        print(paint("Enter a listed number, B, or 0.", "yellow"))


def numbered(source: str) -> str:
    return "\n".join(
        f"{line_number:>4} | {line}"
        for line_number, line in enumerate(source.splitlines(), 1)
    )


def copy_to_clipboard(text: str) -> tuple[bool, str]:
    if os.name == "nt" and shutil.which("powershell.exe"):
        completed = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", "$input | Set-Clipboard"],
            input=text, text=True, capture_output=True, check=False,
        )
        if completed.returncode == 0:
            return True, "Windows clipboard"
    candidates = [
        (shutil.which("pbcopy"), []),
        (shutil.which("wl-copy"), []),
        (shutil.which("xclip"), ["-selection", "clipboard"]),
    ]
    for executable, arguments in candidates:
        if executable:
            completed = subprocess.run(
                [executable, *arguments],
                input=text, text=True, capture_output=True, check=False,
            )
            if completed.returncode == 0:
                return True, executable
    cache_root = (
        Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        if os.name == "nt"
        else Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    )
    path = cache_root / "microservices-design-patterns" / "last-snippet.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return False, f"Clipboard tool unavailable; saved to {path}"


class MicroservicesExplorer:
    def __init__(self) -> None:
        self.catalog = PatternCatalog()
        for language in LANGUAGE_LABELS:
            self.catalog.validate_keys(set(LANGUAGE_SNIPPETS[language]))

    def fundamentals(self, pattern: dict[str, Any]) -> None:
        heading(f"{pattern['name']} fundamentals")
        print(paint("Group", "magenta", "bold") + f": {pattern['group']}")
        print(paint("Intent", "magenta", "bold") + f": {pattern['intent']}")
        print(paint("Problem", "magenta", "bold") + f": {pattern['problem']}")
        print(paint("Participants", "cyan", "bold") + ":")
        for role in pattern["roles"]:
            print("  - " + role)
        print(paint("Flow", "cyan", "bold") + f": {pattern['flow']}")
        print(paint("Use cases", "green", "bold") + ":")
        for use_case in pattern["useCases"]:
            print("  - " + use_case)
        print(paint("Tradeoffs", "yellow", "bold") + ":")
        for tradeoff in pattern["tradeoffs"]:
            print("  - " + tradeoff)

    def show_snippet(
        self, pattern: dict[str, Any], language: str, save_to: Path | None = None
    ) -> str:
        source = snippet(language, pattern["id"])
        heading(f"{pattern['name']} - {LANGUAGE_LABELS[language]} snippet")
        self.fundamentals(pattern)
        print(paint("\nCOPYABLE SNIPPET", "cyan", "bold"))
        print(numbered(source))
        if save_to:
            save_to.parent.mkdir(parents=True, exist_ok=True)
            save_to.write_text(source, encoding="utf-8")
            print(paint(f"\nSaved to: {save_to}", "green"))
        return source

    def pause(self) -> str:
        try:
            selected = input(paint("\nEnter=continue  B=back  0=exit: ", "bold")).strip()
        except (EOFError, KeyboardInterrupt):
            return EXIT
        if selected == "0":
            return EXIT
        return BACK

    def show_live_event(self, event: dict[str, Any]) -> None:
        if USE_COLOR and sys.stdout.isatty():
            sys.stdout.write("\033[2J\033[H")
        heading(f"Live step {event['step']}: {event['kind'].upper()}")
        print(paint("Function", "cyan", "bold") + f": {event.get('function', '')}")
        print(paint("Line", "cyan", "bold") + f": {event.get('line', '')}")
        print(paint("Source", "magenta", "bold") + f": {event.get('source', '')}")
        print(paint("Call stack", "blue", "bold") + ":")
        for frame in event.get("stack", []):
            print("  " + frame)
        print(paint("Live locals / messages / state", "green", "bold") + ":")
        values = event.get("locals", {})
        if not values:
            print("  (none visible)")
        for key, value in values.items():
            print(f"  {key:<20} = {value}")

    def live(
        self,
        pattern: dict[str, Any],
        language: str,
        *,
        delay: float,
        manual: bool,
        raw: bool = False,
    ) -> dict[str, Any]:
        source = snippet(language, pattern["id"])
        auto = not manual
        visible = True

        def callback(event: dict[str, Any]) -> None:
            nonlocal auto, visible
            if not visible:
                return
            self.show_live_event(event)
            if not auto:
                try:
                    choice = input(
                        paint("Enter=next  A=auto  0=hide remaining: ", "bold")
                    ).strip().lower()
                except (EOFError, KeyboardInterrupt):
                    choice = "a"
                if choice == "a":
                    auto = True
                elif choice == "0":
                    visible = False
            elif delay:
                time.sleep(delay)

        heading(f"Live {LANGUAGE_LABELS[language]}: {pattern['name']}")
        print(f"Intent: {pattern['intent']}")
        result = run_python(source, callback) if language == "python" else run_java(source, callback)
        heading("Live result")
        print(paint("Success", "green" if result.get("ok") else "red", "bold")
              + f": {result.get('ok', False)}")
        print(paint("Tool", "cyan", "bold") + f": {result.get('tool', '')}")
        print(paint("Events", "cyan", "bold") + f": {len(result.get('events', []))}")
        output = result.get("program_output") or result.get("output")
        if output and (language == "python" or raw or not result.get("events")):
            print(paint("\nPROGRAM OUTPUT", "green", "bold"))
            print(output)
        if result.get("error"):
            print(paint("\nTOOL DIAGNOSTIC", "red", "bold"))
            print(result["error"])
        return result

    def pattern_menu(self, pattern: dict[str, Any], language: str) -> str:
        while True:
            selected = menu(
                f"{pattern['name']} [{LANGUAGE_LABELS[language]}]",
                [
                    ("Fundamentals and use cases", "fundamentals"),
                    ("View complete copyable snippet", "snippet"),
                    ("Copy snippet to clipboard", "copy"),
                    ("Live execute line-by-line", "live"),
                ],
            )
            if selected == BACK or selected == EXIT:
                return str(selected)
            if selected == "fundamentals":
                self.fundamentals(pattern)
                if self.pause() == EXIT:
                    return EXIT
            elif selected == "snippet":
                self.show_snippet(pattern, language)
                if self.pause() == EXIT:
                    return EXIT
            elif selected == "copy":
                copied, destination = copy_to_clipboard(snippet(language, pattern["id"]))
                print(
                    paint("Copied", "green", "bold") + f": {LANGUAGE_LABELS[language]} "
                    f"{pattern['name']} -> {destination}"
                    if copied else paint(destination, "yellow")
                )
                if self.pause() == EXIT:
                    return EXIT
            elif selected == "live":
                speed = menu(
                    "Live instruction speed",
                    [
                        ("One line at a time - press Enter", "manual"),
                        ("Slow - 0.8 seconds per instruction", 0.8),
                        ("Medium - 0.35 seconds per instruction", 0.35),
                        ("Fast - no delay", 0.0),
                    ],
                )
                if speed == EXIT:
                    return EXIT
                if speed == BACK:
                    continue
                self.live(
                    pattern, language,
                    delay=0.0 if speed == "manual" else float(speed),
                    manual=speed == "manual",
                )
                if self.pause() == EXIT:
                    return EXIT

    def group_menu(self, group: dict[str, Any], language: str) -> str:
        while True:
            pattern = menu(
                f"{LANGUAGE_LABELS[language]} / {group['name']} ({len(group['items'])})",
                [(item["name"], item) for item in group["items"]],
            )
            if pattern == BACK or pattern == EXIT:
                return str(pattern)
            result = self.pattern_menu({**pattern, "group": group["name"]}, language)
            if result == EXIT:
                return EXIT

    def language_menu(self, language: str) -> str:
        while True:
            group = menu(
                f"{LANGUAGE_LABELS[language]} Microservice Architecture Patterns",
                [
                    (f"{item['name']} ({len(item['items'])}) - {item['summary']}", item)
                    for item in self.catalog.groups
                ],
            )
            if group == BACK or group == EXIT:
                return str(group)
            result = self.group_menu(group, language)
            if result == EXIT:
                return EXIT

    def run(self) -> int:
        while True:
            language = menu(
                "Microservices Architecture and Design Patterns",
                [
                    ("Latest Updates - official docs and release notes", "latest"),
                    ("Java snippets", "java"),
                    ("Python snippets", "python"),
                ],
                back=False,
            )
            if language == EXIT:
                return 0
            if language == "latest":
                print(format_latest_updates(check_latest_updates()))
                input("\nEnter to return to the menu: ")
                continue
            if self.language_menu(str(language)) == EXIT:
                return 0

    def list_patterns(self, language: str) -> None:
        heading(f"All {LANGUAGE_LABELS[language]} microservice pattern snippets")
        for group in self.catalog.groups:
            print(paint(f"\n[{group['name']}]", "cyan", "bold"))
            for pattern in group["items"]:
                print(f"  {pattern['id']:<24} {pattern['name']}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", choices=sorted(LANGUAGE_LABELS), default="java")
    parser.add_argument("--pattern", help="Pattern ID for a direct action.")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--show-snippet", action="store_true")
    parser.add_argument("--copy-snippet", action="store_true")
    parser.add_argument("--save-snippet", type=Path)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--live-delay", type=float, default=0.75)
    parser.add_argument("--live-manual", action="store_true")
    parser.add_argument("--raw-debug", action="store_true")
    parser.add_argument("--doctor", action="store_true")
    parser.add_argument("--latest", action="store_true",
                        help="Check a bounded set of official updates with cache fallback.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        app = MicroservicesExplorer()
    except CatalogError as exc:
        print(paint(f"Catalog error: {exc}", "red"), file=sys.stderr)
        return 2
    if args.doctor:
        print(json.dumps({
            "python": sys.version.split()[0],
            "java": shutil.which("java"),
            "javac": shutil.which("javac"),
            "jdb": shutil.which("jdb"),
            "patterns": len(app.catalog.patterns),
            "groups": len(app.catalog.groups),
            "languages": sorted(LANGUAGE_LABELS),
            "clipboard": (
                "powershell Set-Clipboard" if os.name == "nt" else
                "pbcopy/wl-copy/xclip or cache-file fallback"
            ),
        }, indent=2))
        return 0
    if args.latest:
        print(format_latest_updates(check_latest_updates()))
        return 0
    if args.list:
        app.list_patterns(args.language)
        return 0
    if args.pattern:
        pattern = app.catalog.by_id.get(args.pattern)
        if not pattern:
            print(paint(f"Unknown pattern: {args.pattern}", "red"), file=sys.stderr)
            return 2
        if args.copy_snippet:
            copied, destination = copy_to_clipboard(snippet(args.language, pattern["id"]))
            print(
                f"Copied {args.language} {pattern['name']} snippet to {destination}."
                if copied else destination
            )
            return 0 if copied else 1
        if args.show_snippet or args.save_snippet:
            app.show_snippet(pattern, args.language, args.save_snippet)
            return 0
        if args.live:
            result = app.live(
                pattern, args.language,
                delay=max(0.0, args.live_delay),
                manual=args.live_manual,
                raw=args.raw_debug,
            )
            return 0 if result.get("ok") else 3
    if args.show_snippet or args.copy_snippet or args.save_snippet or args.live:
        print(paint("Direct snippet/live actions require --pattern.", "red"), file=sys.stderr)
        return 2
    return app.run()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\nGoodbye.")
        raise SystemExit(130)
