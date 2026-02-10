#!/usr/bin/env python3
"""
Topic Manager v2 Handler
Handles all topic management operations with context isolation.
"""

import json
import os
import sys
import argparse
from datetime import datetime, timezone
import shutil
from pathlib import Path

# Base paths
WORKSPACE = Path.cwd()
TOPICS_DIR = WORKSPACE / "topics"
MEMORY_DIR = WORKSPACE / "memory"
PROJECTS_DIR = WORKSPACE / "projects"
TOPICS_JSON = TOPICS_DIR / "topics.json"

class TopicManager:
    def __init__(self):
        self.ensure_directories()
        self.topics_data = self.load_topics()
    
    def ensure_directories(self):
        """Create required directories if they don't exist."""
        TOPICS_DIR.mkdir(exist_ok=True)
        MEMORY_DIR.mkdir(exist_ok=True)
        PROJECTS_DIR.mkdir(exist_ok=True)
    
    def load_topics(self):
        """Load topics from JSON file."""
        if not TOPICS_JSON.exists():
            return {"active": None, "topics": {}}
        
        try:
            with open(TOPICS_JSON, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            print("Warning: Invalid topics.json, initializing new file")
            return {"active": None, "topics": {}}
    
    def save_topics(self):
        """Save topics to JSON file."""
        with open(TOPICS_JSON, 'w') as f:
            json.dump(self.topics_data, f, indent=2)
    
    def get_current_timestamp(self):
        """Get current timestamp in ISO format."""
        return datetime.now(timezone.utc).isoformat()
    
    def sanitize_name(self, name):
        """Convert name to kebab-case for filesystem safety."""
        import re
        return re.sub(r'[^a-zA-Z0-9]+', '-', name.lower()).strip('-')
    
    def create_topic(self, name, topic_type="simple"):
        """Create a new topic."""
        sanitized_name = self.sanitize_name(name)
        
        if sanitized_name in self.topics_data["topics"]:
            return f"Error: Topic '{sanitized_name}' already exists"
        
        topic = {
            "type": topic_type,
            "created": self.get_current_timestamp(),
            "status": "in-progress" if topic_type == "simple" else "planning",
            "notes": []
        }
        
        # Add project-specific fields
        if topic_type == "project":
            topic.update({
                "warRoomId": None,  # Will be set when War Room is spawned
                "projectDir": f"projects/{sanitized_name}/",
                "repos": [],
                "sessions": []
            })
            
            # Create project directory
            project_dir = PROJECTS_DIR / sanitized_name
            project_dir.mkdir(exist_ok=True)
            
            # TODO: Integrate with War Room system
            print(f"TODO: Spawn War Room for project '{name}'")
        
        self.topics_data["topics"][sanitized_name] = topic
        
        # Set as active if no active topic
        if not self.topics_data["active"]:
            self.topics_data["active"] = sanitized_name
        
        self.save_topics()
        
        # Create initial status file
        self.create_status_file(sanitized_name, name)
        
        return f"Created {topic_type} topic: {name} ({sanitized_name})"
    
    def create_status_file(self, topic_id, display_name):
        """Create initial status file for a topic."""
        status_file = MEMORY_DIR / f"topic-{topic_id}.md"
        topic = self.topics_data["topics"][topic_id]
        
        content = f"""# {display_name}

**Type:** {topic['type']}
**Status:** {topic['status']}
**Created:** {topic['created']}

## Current Status

Topic created. Add your work progress here.

## Next Steps

- Define initial objectives
- Outline approach
- Begin implementation

## Notes

{chr(10).join(f"- {note}" for note in topic['notes'])}

## Context

This file contains the current status of the topic. It's loaded automatically when switching to this topic.
"""
        
        with open(status_file, 'w') as f:
            f.write(content)
    
    def switch_topic(self, name):
        """Switch to a different topic."""
        sanitized_name = self.sanitize_name(name)
        
        if sanitized_name not in self.topics_data["topics"]:
            return f"Error: Topic '{sanitized_name}' not found"
        
        current_active = self.topics_data["active"]
        
        # Archive current topic if switching
        if current_active and current_active != sanitized_name:
            self.archive_current_session(current_active)
        
        # Set new active topic
        self.topics_data["active"] = sanitized_name
        self.save_topics()
        
        # Load target topic status
        status_file = MEMORY_DIR / f"topic-{sanitized_name}.md"
        if status_file.exists():
            print(f"Switched to topic: {name}")
            print(f"Status file: {status_file}")
            return f"Context loaded for topic: {name}"
        else:
            # Create status file if it doesn't exist
            topic_display_name = name
            self.create_status_file(sanitized_name, topic_display_name)
            return f"Switched to topic: {name} (created new status file)"
    
    def archive_current_session(self, topic_id):
        """Archive the current session for a topic."""
        status_file = MEMORY_DIR / f"topic-{topic_id}.md"
        
        if not status_file.exists():
            return
        
        # Create archive with timestamp
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        archive_file = MEMORY_DIR / f"topic-{topic_id}-session-{timestamp}.md"
        
        # Copy current status to archive
        shutil.copy2(status_file, archive_file)
        
        print(f"Archived session: {archive_file}")
    
    def list_topics(self):
        """List all topics."""
        if not self.topics_data["topics"]:
            return "No topics found. Create one with: topic new <name>"
        
        result = ["Topics:"]
        active = self.topics_data["active"]
        
        for topic_id, topic in self.topics_data["topics"].items():
            active_marker = " (active)" if topic_id == active else ""
            status_icon = "🔸" if topic["type"] == "simple" else "📁"
            result.append(f"{status_icon} {topic_id}{active_marker} - {topic['status']}")
        
        return "\\n".join(result)
    
    def show_status(self, name=None):
        """Show detailed status for a topic."""
        if name:
            topic_id = self.sanitize_name(name)
        else:
            topic_id = self.topics_data["active"]
            
        if not topic_id or topic_id not in self.topics_data["topics"]:
            return "Error: No active topic or topic not found"
        
        topic = self.topics_data["topics"][topic_id]
        
        result = [
            f"Topic: {topic_id}",
            f"Type: {topic['type']}",
            f"Status: {topic['status']}",
            f"Created: {topic['created']}",
            f"Notes: {len(topic['notes'])}"
        ]
        
        if topic["type"] == "project":
            result.extend([
                f"War Room ID: {topic.get('warRoomId', 'None')}",
                f"Project Dir: {topic.get('projectDir', 'None')}",
                f"Repos: {len(topic.get('repos', []))}",
                f"Sessions: {len(topic.get('sessions', []))}"
            ])
        
        # Show recent notes
        if topic['notes']:
            result.append("\\nRecent notes:")
            for note in topic['notes'][-3:]:  # Last 3 notes
                result.append(f"  - {note}")
        
        # Show status file location
        status_file = MEMORY_DIR / f"topic-{topic_id}.md"
        result.append(f"\\nStatus file: {status_file}")
        result.append(f"Exists: {'Yes' if status_file.exists() else 'No'}")
        
        return "\\n".join(result)
    
    def add_note(self, text):
        """Add a note to the active topic."""
        active = self.topics_data["active"]
        if not active:
            return "Error: No active topic"
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        note = f"[{timestamp}] {text}"
        
        self.topics_data["topics"][active]["notes"].append(note)
        self.save_topics()
        
        return f"Added note to {active}: {text}"
    
    def promote_topic(self, name):
        """Promote a simple topic to a project."""
        sanitized_name = self.sanitize_name(name)
        
        if sanitized_name not in self.topics_data["topics"]:
            return f"Error: Topic '{sanitized_name}' not found"
        
        topic = self.topics_data["topics"][sanitized_name]
        
        if topic["type"] == "project":
            return f"Topic '{sanitized_name}' is already a project"
        
        # Convert to project
        topic["type"] = "project"
        topic["status"] = "planning"
        topic.update({
            "warRoomId": None,
            "projectDir": f"projects/{sanitized_name}/",
            "repos": [],
            "sessions": []
        })
        
        # Create project directory
        project_dir = PROJECTS_DIR / sanitized_name
        project_dir.mkdir(exist_ok=True)
        
        self.save_topics()
        
        # TODO: Integrate with War Room system
        print(f"TODO: Spawn War Room for promoted project '{name}'")
        
        return f"Promoted '{sanitized_name}' to project"
    
    def close_topic(self, name):
        """Close a topic (mark as complete)."""
        sanitized_name = self.sanitize_name(name)
        
        if sanitized_name not in self.topics_data["topics"]:
            return f"Error: Topic '{sanitized_name}' not found"
        
        topic = self.topics_data["topics"][sanitized_name]
        topic["status"] = "closed" if topic["type"] == "simple" else "complete"
        topic["closed"] = self.get_current_timestamp()
        
        self.save_topics()
        
        # If this was the active topic, clear active
        if self.topics_data["active"] == sanitized_name:
            self.topics_data["active"] = None
            self.save_topics()
        
        return f"Closed topic: {sanitized_name}"
    
    def delete_topic(self, name):
        """Delete a topic (archive first)."""
        sanitized_name = self.sanitize_name(name)
        
        if sanitized_name not in self.topics_data["topics"]:
            return f"Error: Topic '{sanitized_name}' not found"
        
        # Archive session first
        self.archive_current_session(sanitized_name)
        
        # Remove from topics
        del self.topics_data["topics"][sanitized_name]
        
        # Clear active if this was active
        if self.topics_data["active"] == sanitized_name:
            self.topics_data["active"] = None
        
        self.save_topics()
        
        return f"Deleted topic: {sanitized_name} (archived first)"
    
    def init_workspace(self):
        """Initialize the workspace with required structure."""
        self.ensure_directories()
        
        if not TOPICS_JSON.exists():
            initial_data = {"active": None, "topics": {}}
            with open(TOPICS_JSON, 'w') as f:
                json.dump(initial_data, f, indent=2)
        
        return "Workspace initialized successfully"

def main():
    """Main CLI handler."""
    parser = argparse.ArgumentParser(description='Topic Manager v2')
    
    # Handle Telegram command format
    if len(sys.argv) > 1 and sys.argv[1].startswith('/topic'):
        # Convert /topic command to regular args
        telegram_cmd = sys.argv[1][6:].strip()  # Remove '/topic'
        if telegram_cmd:
            args = telegram_cmd.split()
        else:
            args = sys.argv[2:] if len(sys.argv) > 2 else []
        sys.argv = [sys.argv[0]] + args
    
    parser.add_argument('action', choices=[
        'new', 'project', 'switch', 'list', 'status', 'note', 
        'promote', 'close', 'delete', 'init'
    ], help='Action to perform')
    parser.add_argument('name', nargs='?', help='Topic name')
    parser.add_argument('text', nargs='*', help='Additional text (for notes)')
    
    try:
        args = parser.parse_args()
    except SystemExit:
        print("Usage: handler.py <action> [name] [text...]")
        print("Actions: new, project, switch, list, status, note, promote, close, delete, init")
        return
    
    tm = TopicManager()
    
    try:
        if args.action == 'init':
            result = tm.init_workspace()
        elif args.action == 'new':
            if not args.name:
                result = "Error: Topic name required"
            else:
                result = tm.create_topic(args.name, "simple")
        elif args.action == 'project':
            if not args.name:
                result = "Error: Project name required"
            else:
                result = tm.create_topic(args.name, "project")
        elif args.action == 'switch':
            if not args.name:
                result = "Error: Topic name required"
            else:
                result = tm.switch_topic(args.name)
        elif args.action == 'list':
            result = tm.list_topics()
        elif args.action == 'status':
            result = tm.show_status(args.name)
        elif args.action == 'note':
            if args.name:
                # If name is provided, it's part of the note text
                note_text = args.name
                if args.text:
                    note_text += ' ' + ' '.join(args.text)
                result = tm.add_note(note_text)
            elif args.text:
                note_text = ' '.join(args.text)
                result = tm.add_note(note_text)
            else:
                result = "Error: Note text required"
        elif args.action == 'promote':
            if not args.name:
                result = "Error: Topic name required"
            else:
                result = tm.promote_topic(args.name)
        elif args.action == 'close':
            if not args.name:
                result = "Error: Topic name required"
            else:
                result = tm.close_topic(args.name)
        elif args.action == 'delete':
            if not args.name:
                result = "Error: Topic name required"
            else:
                result = tm.delete_topic(args.name)
        else:
            result = f"Unknown action: {args.action}"
        
        print(result)
        
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()