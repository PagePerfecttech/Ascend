"""Command parser for CLI interface."""

import argparse
from typing import Dict, List, Any, Optional, Callable


class CommandParser:
    """
    Parser for CLI commands.
    
    Provides a structured way to parse and execute CLI commands
    with support for subcommands, arguments, and options.
    """
    
    def __init__(self, prog: str = "seo-agent"):
        """Initialize command parser."""
        self.prog = prog
        self.parser = argparse.ArgumentParser(
            prog=prog,
            description="AI SEO Agent - Command Line Interface",
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )
        self.subparsers = self.parser.add_subparsers(dest="command", help="Available commands")
        self.commands: Dict[str, Dict[str, Any]] = {}
    
    def register_command(
        self,
        name: str,
        handler: Callable,
        help_text: str,
        subcommands: Optional[Dict[str, Dict[str, Any]]] = None,
    ) -> None:
        """
        Register a command.
        
        Args:
            name: Command name
            handler: Command handler function
            help_text: Help text for command
            subcommands: Optional subcommands
        """
        self.commands[name] = {
            "handler": handler,
            "help": help_text,
            "subcommands": subcommands or {},
        }
        
        # Add to parser
        if subcommands:
            subparser = self.subparsers.add_parser(name, help=help_text)
            sub_subparsers = subparser.add_subparsers(dest="subcommand", help="Subcommands")
            
            for subname, subconfig in subcommands.items():
                sub_subparsers.add_parser(
                    subname,
                    help=subconfig.get("help", ""),
                )
        else:
            self.subparsers.add_parser(name, help=help_text)
    
    def add_argument(
        self,
        command: str,
        name: str,
        *args,
        **kwargs,
    ) -> None:
        """
        Add argument to a command.
        
        Args:
            command: Command name
            name: Argument name
            *args: Positional arguments for add_argument
            **kwargs: Keyword arguments for add_argument
        """
        # Get the subparser for this command
        for action in self.parser._subparsers._actions:
            if isinstance(action, argparse._SubParsersAction):
                if command in action.choices:
                    action.choices[command].add_argument(name, *args, **kwargs)
    
    def parse(self, args: Optional[List[str]] = None) -> argparse.Namespace:
        """
        Parse command line arguments.
        
        Args:
            args: Arguments to parse (defaults to sys.argv)
            
        Returns:
            Parsed arguments
        """
        return self.parser.parse_args(args)
    
    def execute(self, args: Optional[List[str]] = None) -> Any:
        """
        Parse and execute command.
        
        Args:
            args: Arguments to parse
            
        Returns:
            Command result
        """
        parsed = self.parse(args)
        
        if not hasattr(parsed, "command") or not parsed.command:
            self.parser.print_help()
            return None
        
        command_name = parsed.command
        if command_name not in self.commands:
            print(f"Unknown command: {command_name}")
            return None
        
        handler = self.commands[command_name]["handler"]
        return handler(parsed)
    
    def print_help(self) -> None:
        """Print help message."""
        self.parser.print_help()
    
    def print_version(self) -> None:
        """Print version information."""
        print("AI SEO Agent CLI v1.0.0")


class CommandBuilder:
    """Builder for creating commands."""
    
    def __init__(self, parser: CommandParser):
        """Initialize command builder."""
        self.parser = parser
    
    def add_entity_commands(self) -> None:
        """Add entity management commands."""
        def entity_handler(args):
            if hasattr(args, "subcommand"):
                return f"Entity {args.subcommand} command"
            return "Entity command"
        
        self.parser.register_command(
            "entity",
            entity_handler,
            "Manage entities",
            subcommands={
                "create": {"help": "Create a new entity"},
                "list": {"help": "List entities"},
                "get": {"help": "Get entity details"},
                "update": {"help": "Update entity"},
                "delete": {"help": "Delete entity"},
                "add-signal": {"help": "Add signal to entity"},
            },
        )
    
    def add_mention_commands(self) -> None:
        """Add mention tracking commands."""
        def mention_handler(args):
            if hasattr(args, "subcommand"):
                return f"Mention {args.subcommand} command"
            return "Mention command"
        
        self.parser.register_command(
            "mention",
            mention_handler,
            "Track mentions",
            subcommands={
                "track": {"help": "Start tracking mentions"},
                "list": {"help": "List mentions"},
                "analyze": {"help": "Analyze mentions"},
                "sentiment": {"help": "Get sentiment analysis"},
                "engagement": {"help": "Get engagement analysis"},
            },
        )
    
    def add_analysis_commands(self) -> None:
        """Add analysis commands."""
        def analysis_handler(args):
            if hasattr(args, "subcommand"):
                return f"Analysis {args.subcommand} command"
            return "Analysis command"
        
        self.parser.register_command(
            "analysis",
            analysis_handler,
            "Run analysis",
            subcommands={
                "run": {"help": "Run analysis"},
                "status": {"help": "Check analysis status"},
                "results": {"help": "Get analysis results"},
            },
        )
    
    def add_report_commands(self) -> None:
        """Add report commands."""
        def report_handler(args):
            if hasattr(args, "subcommand"):
                return f"Report {args.subcommand} command"
            return "Report command"
        
        self.parser.register_command(
            "report",
            report_handler,
            "Generate reports",
            subcommands={
                "generate": {"help": "Generate report"},
                "list": {"help": "List reports"},
                "export": {"help": "Export report"},
            },
        )
    
    def add_config_commands(self) -> None:
        """Add configuration commands."""
        def config_handler(args):
            if hasattr(args, "subcommand"):
                return f"Config {args.subcommand} command"
            return "Config command"
        
        self.parser.register_command(
            "config",
            config_handler,
            "Manage configuration",
            subcommands={
                "set": {"help": "Set configuration"},
                "get": {"help": "Get configuration"},
                "list": {"help": "List configuration"},
            },
        )
    
    def add_help_commands(self) -> None:
        """Add help commands."""
        def help_handler(args):
            self.parser.print_help()
            return None
        
        def version_handler(args):
            self.parser.print_version()
            return None
        
        self.parser.register_command(
            "help",
            help_handler,
            "Show help message",
        )
        
        self.parser.register_command(
            "version",
            version_handler,
            "Show version information",
        )
    
    def build(self) -> CommandParser:
        """Build and return the parser."""
        self.add_entity_commands()
        self.add_mention_commands()
        self.add_analysis_commands()
        self.add_report_commands()
        self.add_config_commands()
        self.add_help_commands()
        return self.parser
