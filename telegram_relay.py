#!/usr/bin/env python3
"""
Telegram relay for Topic Manager v2
Handles /topic commands from Telegram and routes them to the main handler.
"""

import sys
import subprocess
import re
from pathlib import Path

def parse_telegram_command(message_text):
    """Parse Telegram command and convert to handler arguments."""
    # Remove leading /topic and clean up
    if not message_text.startswith('/topic'):
        return None
    
    # Extract the command part after /topic
    command_part = message_text[6:].strip()
    
    if not command_part:
        return ['list']  # Default to list if just /topic
    
    # Parse different command patterns
    patterns = {
        r'^new\s+(.+)$': lambda m: ['new', m.group(1)],
        r'^project\s+(.+)$': lambda m: ['project', m.group(1)],
        r'^switch\s+(.+)$': lambda m: ['switch', m.group(1)],
        r'^list$': lambda m: ['list'],
        r'^status(?:\s+(.+))?$': lambda m: ['status'] + ([m.group(1)] if m.group(1) else []),
        r'^note\s+(.+)$': lambda m: ['note'] + m.group(1).split(),
        r'^promote\s+(.+)$': lambda m: ['promote', m.group(1)],
        r'^close\s+(.+)$': lambda m: ['close', m.group(1)],
        r'^delete\s+(.+)$': lambda m: ['delete', m.group(1)],
    }
    
    for pattern, converter in patterns.items():
        match = re.match(pattern, command_part, re.IGNORECASE)
        if match:
            return converter(match)
    
    # If no pattern matches, try to parse as space-separated args
    return command_part.split()

def execute_handler(args):
    """Execute the topic manager handler with the given arguments."""
    handler_path = Path(__file__).parent / "handler.py"
    cmd = ["python3", str(handler_path)] + args
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.stdout, result.stderr, result.returncode
    except Exception as e:
        return "", f"Execution error: {str(e)}", 1

def format_response(stdout, stderr, returncode):
    """Format the response for Telegram."""
    if returncode == 0:
        return stdout if stdout else "Command executed successfully"
    else:
        error_msg = stderr if stderr else "Unknown error"
        return f"Error: {error_msg}"

def main():
    """Main entry point for Telegram relay."""
    if len(sys.argv) < 2:
        print("Usage: telegram_relay.py <telegram_message>")
        sys.exit(1)
    
    # Get the full message text
    message_text = " ".join(sys.argv[1:])
    
    # Parse the command
    args = parse_telegram_command(message_text)
    
    if args is None:
        print("Invalid command. Use /topic <action> [parameters]")
        print("Available actions: new, project, switch, list, status, note, promote, close, delete")
        sys.exit(1)
    
    # Execute the handler
    stdout, stderr, returncode = execute_handler(args)
    
    # Format and output response
    response = format_response(stdout, stderr, returncode)
    print(response)

if __name__ == "__main__":
    main()