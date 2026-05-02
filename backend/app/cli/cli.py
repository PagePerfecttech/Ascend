"""Main CLI interface for the AI SEO Agent platform."""

import sys
from typing import Optional, List

from app.cli.command_parser import CommandParser, CommandBuilder


def create_parser() -> CommandParser:
    """
    Create and configure the command parser.
    
    Returns:
        Configured CommandParser instance
    """
    parser = CommandParser(prog="seo-agent")
    builder = CommandBuilder(parser)
    return builder.build()


def main(args: Optional[List[str]] = None) -> int:
    """
    Main entry point for CLI.
    
    Args:
        args: Command line arguments (defaults to sys.argv[1:])
        
    Returns:
        Exit code
    """
    try:
        parser = create_parser()
        result = parser.execute(args)
        
        if result is None:
            return 0
        
        if isinstance(result, str):
            print(result)
            return 0
        
        return 0
    
    except KeyboardInterrupt:
        print("\nInterrupted by user")
        return 130
    
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
