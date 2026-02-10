# Topic Manager v2

Context isolation and topic management for OpenClaw to prevent context rot.

## Quick Start

```bash
# Initialize the system
./handler.py init

# Create a simple topic
./handler.py new "api-discussion"

# Create a project (spawns War Room)
./handler.py project "user-authentication"

# Switch between topics
./handler.py switch "api-discussion"

# Add notes
./handler.py note "Reviewed the requirements"

# List all topics
./handler.py list

# Check status
./handler.py status

# Promote simple topic to project
./handler.py promote "api-discussion"

# Close topic
./handler.py close "api-discussion"
```

## Telegram Usage

```
/topic new api-discussion
/topic project user-auth
/topic switch api-discussion
/topic list
/topic status
/topic note Updated the requirements
/topic promote api-discussion
/topic close api-discussion
```

## File Structure

```
topics/
├── topics.json              # JSON state file
memory/
├── topic-{name}.md          # Current status (loaded on switch)
├── topic-{name}-session-*.md # Historical archives
projects/
├── {project-name}/          # Project directories
```

## Features

- **Context Isolation**: Zero pollution between topics
- **Simple vs Projects**: Different workflows for different needs
- **Memory Management**: Current status + historical archives  
- **Fast Switching**: Minimal context loading
- **War Room Integration**: Projects spawn War Rooms automatically

## Testing

### Comprehensive Test Suite

Run the full test suite to validate all functionality:

```bash
# Run complete test suite (takes ~3-5 seconds)
./test.py

# View test help and coverage info
./test.py --help
```

**What's Tested:**
- ✅ **All 9 Commands**: init, new, project, switch, list, status, note, promote, close, delete
- ✅ **Edge Cases**: special characters, long names, empty inputs, duplicates
- ✅ **Error Handling**: invalid commands, non-existent topics, missing parameters
- ✅ **State Persistence**: JSON file creation, updates, integrity
- ✅ **Memory Management**: file creation, archiving, content validation
- ✅ **Performance**: fast execution (< 5 seconds)

**Test Output Example:**
```
🧪 Topic Manager v2 Test Suite
==================================================
🚀 Setting up test environment...
✓ Test directory: /tmp/topic_manager_test_xyz

📂 Testing initialization...
✓ Init command output
✓ Topics directory created
✓ Memory directory created
✓ Projects directory created

🔸 Testing simple topic creation...
✓ Simple topic creation
✓ Topic set as active
✓ One topic in state
✓ Memory file created

📊 TEST RESULTS
✅ Passed: 45
❌ Failed: 0
📈 Total: 45
⏱️  Time: 3.2s

🎉 ALL TESTS PASSED!
```

### GitHub Actions CI/CD

Every push and pull request automatically runs:

- **Multi-Python Testing**: Python 3.11 and 3.12
- **Code Quality Checks**: Syntax validation, executable permissions
- **Documentation Validation**: Required sections, completeness
- **Integration Testing**: Direct handler.py functionality
- **Performance Validation**: Execution time limits

**CI Status**: See `.github/workflows/test.yml` for the complete pipeline.

### Manual Telegram Testing

```bash
# Test Telegram command relay
./telegram_relay.py "/topic new test-topic"
./telegram_relay.py "/topic list"
```

### Test Requirements

- **Self-contained**: No external dependencies beyond Python 3.11+
- **Fast**: Complete test suite runs in under 5 seconds
- **Isolated**: Uses temporary directories, no interference
- **Comprehensive**: 80%+ coverage of all functionality
- **Clear reporting**: Detailed pass/fail with specific error messages

## Integration

Add to your OpenClaw gateway configuration:

```json
{
  "commands": {
    "topic": {
      "command": ["python3", "skills/topic-manager-v2/handler.py"],
      "description": "Topic management",
      "telegram": true
    }
  }
}
```

## Requirements

- Python 3.6+
- JSON file write permissions
- OpenClaw workspace structure

## Architecture

The system uses a simple JSON file for state management and markdown files for memory. Each topic switch archives the current session and loads the target topic's current status file, ensuring clean context transitions.

The distinction between simple topics (Q&A, discussions) and projects (multi-iteration work) allows for different workflows while maintaining the same interface.