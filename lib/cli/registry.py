#!/usr/bin/env python3
from dataclasses import dataclass, field
from typing import List, Optional, Callable, Dict

@dataclass
class CommandDef:
    name: str
    description: str
    aliases: List[str] = field(default_factory=list)
    required_args: List[str] = field(default_factory=list)
    script_path: Optional[str] = None  # Relative to lib/cli/
    is_builtin: bool = False

class CommandRegistry:
    def __init__(self):
        self._commands: Dict[str, CommandDef] = {}
        self._alias_map: Dict[str, str] = {}

    def register(self, cmd_def: CommandDef):
        self._commands[cmd_def.name] = cmd_def
        for alias in cmd_def.aliases:
            self._alias_map[alias] = cmd_def.name

    def get_command(self, name: str) -> Optional[CommandDef]:
        # Resolve alias first
        actual_name = self._alias_map.get(name, name)
        return self._commands.get(actual_name)

    def list_commands(self) -> List[CommandDef]:
        return list(self._commands.values())

def get_openfraime_registry() -> CommandRegistry:
    """
    Returns the master registry of valid CLI commands for OpenFrAIme.
    """
    registry = CommandRegistry()

    # Registry Definition
    commands = [
        CommandDef(
            name="help",
            description="Display this help message and available commands",
            aliases=["-h", "--help"],
            is_builtin=True
        ),
        CommandDef(
            name="run",
            description="Run a specific OpenFrAIme process or task",
            aliases=["start"],
            script_path="run.py"
        ),
        CommandDef(
            name="status",
            description="Check the status of the current instance",
            script_path="status.py"
        ),
        CommandDef(
            name="config",
            description="Manage instance configuration",
            script_path="config.py"
        ),
        CommandDef(
            name="shell",
            description="Open an interactive shell within the instance context",
            script_path="shell.py"
        ),
        CommandDef(
            name="update",
            description="Update the installation (stable or dev)",
            aliases=["sync"],
            script_path="update.py"
        ),
        CommandDef(
            name="test",
            description="Run a CLI connectivity test",
            script_path="test_cmd.py"
        ),
    ]

    for cmd in commands:
        registry.register(cmd)

    return registry
