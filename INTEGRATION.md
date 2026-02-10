# Topic Manager v2 Integration Guide

## OpenClaw Gateway Integration

### 1. Add to Gateway Configuration

Add this to your `gateway.json` configuration:

```json
{
  "commands": {
    "topic": {
      "command": ["python3", "skills/topic-manager-v2/handler.py"],
      "description": "Topic management with context isolation",
      "telegram": true,
      "aliases": ["/topic", "/topics"]
    }
  }
}
```

### 2. Telegram Bot Setup

The skill automatically handles Telegram commands in the format `/topic <action> [parameters]`.

Available Telegram commands:
```
/topic new <name>           # Create simple topic
/topic project <name>       # Create project with War Room
/topic switch <name>        # Switch active topic
/topic list                 # List all topics
/topic status [name]        # Show topic details
/topic note <text>          # Add note to active topic
/topic promote <name>       # Convert simple → project
/topic close <name>         # Mark topic complete
/topic delete <name>        # Remove topic (archives first)
```

### 3. War Room Integration

When creating projects, the system is designed to integrate with OpenClaw's War Room system:

```python
# TODO: Implement War Room spawning
# This should call the War Room creation API when a project is created
# and track the War Room ID in the topic data
```

Current implementation includes placeholders for:
- War Room ID tracking
- Session ID management
- Project directory creation
- Repository association

### 4. Memory System Integration

The Topic Manager integrates with OpenClaw's memory system:

- **Current Status**: `memory/topic-{name}.md` (loaded on topic switch)
- **Session Archives**: `memory/topic-{name}-session-{timestamp}.md`
- **Context Isolation**: Only current topic status is loaded into context

### 5. File Structure Integration

```
workspace/
├── topics/
│   └── topics.json                    # Central state file
├── memory/
│   ├── topic-{name}.md               # Current status files
│   └── topic-{name}-session-*.md     # Archived sessions
├── projects/
│   └── {project-name}/               # Project directories
└── skills/
    └── topic-manager-v2/             # Skill implementation
```

## Usage Patterns

### Daily Workflow

```bash
# Morning: Check active work
/topic status

# Start new investigation
/topic new "performance-issue"

# Add findings as you work
/topic note "Found bottleneck in database queries"
/topic note "Need to check indexing strategy"

# Switch to different work
/topic switch "feature-planning"

# End of day: Close completed work
/topic close "performance-issue"
```

### Project Development

```bash
# Start new project
/topic project "user-dashboard"  # Auto-creates War Room

# Work in iterations
/topic note "Sprint 1: Basic layout complete"
/topic note "Sprint 2: Adding data integration"

# Track repository
# (TODO: Implement repo tracking)

# Complete project
/topic close "user-dashboard"
```

### Context Switching

The system automatically:
1. Archives your current session when switching topics
2. Loads the target topic's current status
3. Maintains clean separation between topics
4. Preserves historical context in archives

## API Integration Points

### War Room System
```python
# When creating a project topic:
war_room_id = spawn_war_room(project_name, project_description)
topic_data["warRoomId"] = war_room_id
```

### Repository Tracking
```python
# Add repository to project:
def add_repo(topic_id, repo_url):
    topic = self.topics_data["topics"][topic_id]
    if topic["type"] == "project":
        topic["repos"].append(repo_url)
        self.save_topics()
```

### Session Management
```python
# Track War Room sessions:
def add_session(topic_id, session_id):
    topic = self.topics_data["topics"][topic_id]
    if topic["type"] == "project":
        topic["sessions"].append(session_id)
        self.save_topics()
```

## Configuration

### Environment Variables

- `OPENCLAW_WORKSPACE`: Workspace root directory
- `DEBUG`: Enable debug output for troubleshooting

### File Permissions

Ensure the skill has write access to:
- `topics/topics.json`
- `memory/` directory
- `projects/` directory

### Dependencies

- Python 3.6+
- JSON module (standard library)
- pathlib (standard library)
- subprocess (for Telegram relay)

## Troubleshooting

### Common Issues

**Permission denied**
```bash
chmod +x skills/topic-manager-v2/handler.py
chmod +x skills/topic-manager-v2/telegram_relay.py
```

**JSON corruption**
```bash
# Backup and reinitialize
cp topics/topics.json topics.json.backup
python3 skills/topic-manager-v2/handler.py init
```

**Memory files not loading**
- Check file permissions in `memory/` directory
- Verify topic names match (kebab-case conversion)

### Debug Mode

```bash
DEBUG=1 python3 skills/topic-manager-v2/handler.py status
```

### Testing

```bash
# Run full test suite
python3 skills/topic-manager-v2/test.py

# Test specific commands
python3 skills/topic-manager-v2/handler.py list
python3 skills/topic-manager-v2/handler.py status
```

## Security Considerations

- All topic data is stored locally in JSON format
- Memory files contain topic-specific information only
- No external network calls (except War Room integration)
- File system access limited to workspace directories

## Performance

- JSON operations are atomic (load/modify/save)
- Memory files are loaded only during topic switches
- Minimal overhead for topic operations
- Scales well with hundreds of topics

## Extension Points

The system is designed to be extended with:
- Custom topic types
- Additional metadata fields
- External integrations (Git, Calendar, etc.)
- Advanced search and filtering
- Analytics and reporting